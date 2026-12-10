from unittest.mock import patch

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestSaasPricingCurrency(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.cny = cls.env.ref('base.CNY')
        cls.cny.active = True
        cls.package = cls.env['saas.template'].create({
            'name': 'Currency regression package', 'is_package': True,
            'month_price': 100, 'year_price': 1000,
        })
        cls.operator = cls.env['saas.operator'].create({
            'name': 'Pricing test operator', 'type': 'local',
            'global_url': 'https://pricing.example.invalid',
            'db_url_template': 'https://{db_name}.pricing.example.invalid',
        })
        cls.env['saas.template.operator'].create({
            'template_id': cls.package.id, 'operator_id': cls.operator.id,
            'operator_db_name': 'pricing_template_fixture', 'state': 'done',
        })
        cls.pricelist = cls.env['product.pricelist'].create({
            'name': 'CNY fixed quotation', 'currency_id': cls.cny.id,
            'company_id': cls.env.company.id, 'selectable': True,
        })
        cls.user_month = cls.env.ref('saas_product.product_users_monthly')
        cls.user_year = cls.env.ref('saas_product.product_users_annually')
        cls.env['product.pricelist.item'].create([{
            'pricelist_id': cls.pricelist.id, 'applied_on': '0_product_variant',
            'product_id': product.id, 'compute_price': 'fixed', 'fixed_price': price,
        } for product, price in [
            (cls.package.month_product_id, 600), (cls.user_month, 150),
            (cls.package.year_product_id, 6000), (cls.user_year, 1500),
        ]])

    def _trial(self, period, users):
        build = self.env['saas.db'].create({
            'name': 'pricing_' + period, 'operator_id': self.operator.id,
            'admin_user': self.env.user.id, 'type': 'build', 'state': 'draft',
        })
        # Exercise real contract creation and pricing, without contacting an operator.
        with patch.object(type(self.env['contract.contract']), 'with_delay'):
            return self.env['contract.contract']._create_saas_contract_for_trial(
                build, users, period, saas_template_id=self.package.id,
                pricelist_id=self.pricelist.id,
            )

    def test_cny_trial_and_renewal_keep_currency_and_fixed_quotes(self):
        contract = self._trial('month', 4)
        self.assertEqual(contract.currency_id, self.cny)
        self.assertEqual(contract.pricelist_id, self.pricelist)
        lines = contract.contract_line_ids
        users = lines.filtered(lambda line: line.product_id == self.user_month)
        self.assertEqual(users.quantity, 4)
        self.assertEqual(users.price_unit, 150)
        self.assertEqual(sum(line.quantity * line.price_unit for line in lines), 1200)
        self.assertEqual(contract._prepare_invoice(fields.Date.today())['currency_id'], self.cny.id)
        self.assertTrue(contract.trial_expiration_date)

    def test_annual_cny_uses_annual_fixed_prices(self):
        contract = self._trial('year', 4)
        self.assertEqual(contract.currency_id, self.cny)
        self.assertEqual(sum(line.quantity * line.price_unit for line in contract.contract_line_ids), 12000)
        self.assertEqual(contract.recurring_rule_type, 'yearly')

    def test_unavailable_pricelist_cannot_create_trial(self):
        self.pricelist.active = False
        with self.assertRaises(ValidationError):
            self._trial('month', 1)

    def test_order_cannot_omit_base_or_mix_billing_periods(self):
        order = self.env['sale.order'].create({
            'partner_id': self.env.user.partner_id.id, 'pricelist_id': self.pricelist.id,
            'order_line': [(0, 0, {'product_id': self.user_month.id, 'product_uom_qty': 4})],
        })
        with self.assertRaises(ValidationError):
            order._validate_saas_subscription()
        base = self.env['sale.order.line'].create({
            'order_id': order.id, 'product_id': self.package.year_product_id.id,
            'product_uom_qty': 1,
        })
        with self.assertRaises(ValidationError):
            order._validate_saas_subscription()
        base.product_id = self.package.month_product_id
        order._validate_saas_subscription()
        self.assertEqual(order.currency_id, self.cny)
        self.assertEqual(order.amount_total, 1200)
        order.order_line.filtered(lambda line: line.product_id == self.user_month).unlink()
        with self.assertRaises(ValidationError):
            order._validate_saas_subscription()

    def test_paid_invoice_contract_keeps_cny_and_is_not_duplicated(self):
        journal = self.env['account.journal'].search([
            ('type', '=', 'sale'), ('company_id', '=', self.env.company.id),
        ], limit=1)
        if not journal:
            self.skipTest('A sales journal is required for this accounting integration test.')
        build = self.env['saas.db'].create({
            'name': 'pricing_paid', 'operator_id': self.operator.id,
            'admin_user': self.env.user.id, 'type': 'build', 'state': 'draft',
        })
        order = self.env['sale.order'].create({
            'partner_id': self.env.user.partner_id.id,
            'pricelist_id': self.pricelist.id, 'build_id': build.id,
            'order_line': [(0, 0, {'product_id': product.id, 'product_uom_qty': qty})
                           for product, qty in [(self.user_month, 4), (self.package.month_product_id, 1)]],
        })
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice', 'partner_id': order.partner_id.id,
            'currency_id': self.cny.id, 'journal_id': journal.id,
            'invoice_line_ids': [(0, 0, {
                'name': line.name or line.product_id.display_name,
                'product_id': line.product_id.id, 'quantity': line.product_uom_qty,
                'price_unit': line.price_unit, 'sale_line_ids': [(4, line.id)],
            }) for line in order.order_line],
        })

        def paid_state(records):
            for record in records:
                record.payment_state = 'paid'

        # Simulate the accounting callback in a rolled-back test transaction.
        # No payment is registered and no operator is contacted.
        with patch.object(type(invoice), '_compute_payment_state', paid_state), patch.object(
            type(self.env['contract.contract']), 'with_delay',
        ):
            invoice.invalidate_recordset(['payment_state'])
            invoice._invoice_paid_hook()
            invoice._invoice_paid_hook()
        contracts = self.env['contract.contract'].search([('build_id', '=', build.id)])
        self.assertEqual(len(contracts), 1)
        self.assertEqual(contracts.currency_id, self.cny)
        self.assertEqual(contracts.pricelist_id, self.pricelist)
        self.assertEqual(sum(line.quantity * line.price_unit for line in contracts.contract_line_ids), 1200)

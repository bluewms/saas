"""Run in a disposable, cron-disabled staging clone after publishing the catalog."""

from unittest.mock import patch

from odoo.exceptions import AccessError, ValidationError

assert env.cr.dbname in ('bluecatalog_test_1216', 'bluedts_preview_1216')
app = env['bluewms.trial']
admin = env.ref('base.user_admin')
public = env.ref('base.public_user')
manager = app.with_user(admin)


def counts():
    return [
        env[m].with_context(active_test=False).search_count([])
        for m in ('saas.db', 'contract.contract', 'res.users', 'queue.job', 'saas.domain.name')
    ]


print(
    'CHECK before', counts(), 'admin', admin.has_group('saas.group_manager'), 'trials', app.search_count([])
)
assert not app.with_user(public).has_access('read')
assert not manager.has_access('create') and not manager.has_access('write')
assert admin.has_group('saas.group_manager')
assert manager.has_access('read')
website = env.ref('base.default_website')
pricelist = env.ref('bluewms_sales_settings.pricelist_cny')


def submit():
    return app._submit(
        website,
        public,
        pricelist,
        'year',
        4,
        'bcreview16',
        'Test',
        'Example',
        'bcreview16@example.com',
        '13800000000',
    )


before = counts()
r = submit().with_user(admin)
assert r.state == 'pending' and not r.build_id and not r.user_id and counts() == before
try:
    submit()
    assert False
except ValidationError:
    pass
try:
    r.with_user(public).action_approve()
    assert False
except AccessError:
    pass
print('CHECK pending, duplicate, access OK')
r.action_approve()
assert r.state == 'approved' and r.build_id and r.build_id.state == 'draft' and r.user_id.share
assert r.reviewed_by == admin and r.build_id.admin_user == r.user_id
contract = env['contract.contract'].search([('build_id', '=', r.build_id.id)])
contract.ensure_one()
print(
    'CHECK approval',
    counts(),
    contract.currency_id.name,
    contract.recurring_rule_type,
    contract.contract_line_ids.mapped('price_unit'),
)
assert (
    contract.trial_expiration_date
    and contract.currency_id.name == 'CNY'
    and contract.recurring_rule_type == 'yearly'
)
assert sum(l.price_unit * l.quantity for l in contract.contract_line_ids) == 12000
assert counts() == [n + 1 for n in before]
try:
    r.action_approve()
    assert False
except ValidationError:
    pass
after = counts()
other = app._submit(
    website,
    public,
    pricelist,
    'month',
    1,
    'bcreject16',
    'Test',
    'Example',
    'bcreject16@example.com',
    '13800000000',
)
other.with_user(admin).action_reject()
assert other.state == 'rejected' and not other.user_id and not other.build_id and counts() == after
print('CHECK rejection and replay OK')


def verify_payment(lines, total, build=False):
    order = env['sale.order'].create(
        {
            'partner_id': admin.partner_id.id,
            'pricelist_id': pricelist.id,
            'build_id': build.id if build else False,
            'order_line': [
                (0, 0, {'product_id': product.id, 'product_uom_qty': qty}) for product, qty in lines
            ],
        }
    )
    order._validate_saas_subscription()
    assert order.amount_total == total
    invoice = env['account.move'].create(
        {
            'move_type': 'out_invoice',
            'partner_id': order.partner_id.id,
            'currency_id': pricelist.currency_id.id,
            'invoice_line_ids': [
                (
                    0,
                    0,
                    {
                        'name': line.name,
                        'product_id': line.product_id.id,
                        'quantity': line.product_uom_qty,
                        'price_unit': line.price_unit,
                        'sale_line_ids': [(4, line.id)],
                    },
                )
                for line in order.order_line
            ],
        }
    )

    def simulate_paid(records):
        for record in records:
            record.payment_state = 'paid'

    with patch.object(type(invoice), '_compute_payment_state', simulate_paid):
        invoice.invalidate_recordset(['payment_state'])
        invoice._invoice_paid_hook()
        invoice._invoice_paid_hook()
    return order


pairs = env['sale.order']._dts_products()
monthly, scene = pairs['month']
annual, annual_scene = pairs['year']
assert not (monthly | scene | annual | annual_scene).product_tmpl_id.filtered('is_saas_product')
for base, unit, qty, total in [
    (monthly, scene, 1, 750),
    (monthly, scene, 4, 1200),
    (annual, annual_scene, 1, 7500),
    (annual, annual_scene, 4, 12000),
]:
    order = verify_payment([(base, 1), (unit, qty)], total)
    assert not order.build_id and counts() == after
for invalid in [
    [(scene, 1)],
    [(monthly, 1)],
    [(monthly, 2), (scene, 1)],
    [(monthly, 1), (scene, 1.5)],
    [(annual, 1), (scene, 1)],
    [(monthly, 1), (annual_scene, 1)],
    [(monthly, 1), (env.ref('saas_product.product_users_monthly'), 1)],
]:
    try:
        verify_payment(invalid, 0)
        assert False
    except ValidationError:
        pass
print('CHECK DTS standalone order, no queue, no SaaS contract, no domain')
deployments = env['sale.order']._deployment_products()
license_prices = {'wms-local': 136000, 'dts-local': 136000, 'wcs-local': 68000}
assert deployments.keys() == license_prices.keys()
for code, (software, day) in deployments.items():
    price = license_prices[code]
    assert not (software | day).product_tmpl_id.filtered('is_saas_product')
    assert day.uom_id == env.ref('uom.product_uom_day')
    for items, total in [([(software, 1)], price), ([(software, 2), (day, 3)], 2 * price + 9000)]:
        order = verify_payment(items, total)
        assert not order.build_id and counts() == after
for items in [
    [(day, 1)],
    [(software, 1), (day, 1.5)],
    [(software, 1), (monthly, 1)],
    [(deployments['wcs-local'][0], 1), (deployments['wms-local'][0], 1)],
]:
    try:
        verify_payment(items, 0)
        assert False
    except ValidationError:
        pass
print('CHECK all three licenses, zero days, multiple licenses with optional days, no provisioning')
supply = env.ref('bluewms_sales_settings.supply_chain')
operator = supply.operator_ids.filtered(lambda d: d.state == 'done').operator_id
build = env['saas.db']._create_website_build_draft(admin, operator, 'supplycheck16')
verify_payment(
    [(supply.month_product_id, 1), (env.ref('saas_product.product_users_monthly'), 4)], 1200, build
)
contracts = env['contract.contract'].search([('build_id', '=', build.id)])
contracts.ensure_one()
assert supply.month_product_id in contracts.contract_line_ids.product_id
assert not contracts.trial_expiration_date and contracts.currency_id == pricelist.currency_id
assert counts()[3] == after[3] + 1
print('CHECK Supply Chain paid callback, correct package, one job after replay')
env.cr.rollback()
print('CHECK rolled back', counts())


# The signup callback moves the cart to a partner with a different default currency.
cart = env['sale.order'].create(
    {
        'partner_id': website.partner_id.id,
        'website_id': website.id,
        'pricelist_id': pricelist.id,
        'order_line': [
            (0, 0, {'product_id': product.id, 'product_uom_qty': qty})
            for product, qty in [
                (supply.month_product_id, 1),
                (env.ref('saas_product.product_users_monthly'), 4),
            ]
        ],
    }
)
assert cart.amount_total == 1200
admin.saas_pending_signup = {
    'sale_order_id': cart.id,
    'cart_partner_id': cart.partner_id.id,
    'operator_id': operator.id,
    'database_name': 'supplycallback16',
}
admin._complete_saas_signup()
print('CHECK checkout after signup', cart.pricelist_id.name, cart.currency_id.name, cart.amount_total)
assert cart.partner_id == admin.partner_id and cart.build_id.admin_user == admin
assert cart.pricelist_id == pricelist and cart.amount_total == 1200
env.cr.rollback()

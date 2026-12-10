# Copyright 2020 Eugene Molotov <https://it-projects.info/team/em230418>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):

    _inherit = 'sale.order'

    build_id = fields.Many2one("saas.db", copy=False)

    @api.constrains('build_id', 'partner_id')
    def _check_build_partner(self):
        for order in self:
            if order.build_id and (
                order.build_id.type != 'build'
                or not order.build_id.admin_user
                or order.build_id.admin_user.partner_id.commercial_partner_id != order.partner_id.commercial_partner_id
            ):
                raise ValidationError(self.env._('The selected build does not belong to this customer.'))

    def _validate_saas_subscription(self):
        """Reject incomplete or mixed-period quotations before taking payment."""
        self.ensure_one()
        monthly = self.env.ref('saas_product.product_users_monthly')
        annual = self.env.ref('saas_product.product_users_annually')
        lines = self.order_line.filtered(lambda line: not line.display_type)
        user_lines = lines.filtered(lambda line: line.product_id in (monthly | annual))
        if not user_lines:
            if lines.product_id.product_tmpl_id.filtered('is_saas_product'):
                raise ValidationError(self.env._('Include a user subscription with the SaaS base plan.'))
            return
        if len(user_lines) != 1 or user_lines.product_uom_qty < 1 or user_lines.product_uom_qty != int(user_lines.product_uom_qty):
            raise ValidationError(self.env._('Choose one subscription period and a whole number of users.'))
        period = 'month' if user_lines.product_id == monthly else 'year'
        packages = self.env['saas.template'].search([('is_package', '=', True)])
        package_products = packages.month_product_id | packages.year_product_id
        package_lines = lines.filtered(lambda line: line.product_id in package_products)
        app_products = self.env['saas.app'].search([('allow_to_sell', '=', True)]).mapped(period + '_product_id')
        if package_lines:
            if len(package_lines) != 1 or package_lines.product_uom_qty != 1 or package_lines.product_id not in packages.mapped(period + '_product_id'):
                raise ValidationError(self.env._('Include one base subscription matching the user billing period.'))
        elif not lines.filtered(lambda line: line.product_id in app_products and line.product_uom_qty > 0):
            raise ValidationError(self.env._('Include a base subscription or a valid app selection.'))

    def _is_cart_ready_for_payment(self):
        self.ensure_one()
        try:
            self._validate_saas_subscription()
        except ValidationError as error:
            self._add_blocking_alert(str(error))
            return False
        if self.order_line.product_id.product_tmpl_id.filtered('is_saas_product') and not self.build_id:
            self._add_blocking_alert(self.env._('Choose a SaaS database from checkout before paying.'))
            return False
        return super()._is_cart_ready_for_payment()

from odoo import models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _validate_saas_subscription(self):
        self.ensure_one()
        warehouse = self.env.ref('bluewms_sales_settings.dts_warehouse', raise_if_not_found=False)
        extra = self.env.ref('bluewms_sales_settings.dts_extra', raise_if_not_found=False)
        lines = self.order_line.filtered(lambda line: not line.display_type)
        if warehouse and extra and lines.product_id & (warehouse | extra):
            if (
                warehouse not in lines.product_id or lines.product_id - (warehouse | extra)
                or any(line.product_uom_qty < 1 or line.product_uom_qty != int(line.product_uom_qty) for line in lines)
            ):
                raise ValidationError(self.env._('Choose at least one BlueDTS warehouse in a separate order.'))
            return
        return super()._validate_saas_subscription()

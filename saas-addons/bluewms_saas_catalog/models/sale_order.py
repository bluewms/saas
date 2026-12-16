from odoo import api, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.model
    def _store_product(self, key):
        product = self.env.ref('bluewms_sales_settings.' + key, raise_if_not_found=False)
        return product or self.env['product.product']

    @api.model
    def _dts_products(self):
        """Return ordinary service products, separate from tenant provisioning."""
        return {
            term: (self._store_product('dts_base_' + term), self._store_product('dts_scene_' + term))
            for term in ('month', 'year')
        }

    @api.model
    def _deployment_products(self):
        day = self._store_product('onsite_day')
        return {
            'wms-local': (self._store_product('wms_local'), day),
            'dts-local': (self._store_product('dts_local'), day),
            'wcs-local': (self._store_product('wcs_local'), day),
        }

    def _validate_saas_subscription(self):
        self.ensure_one()
        lines = self.order_line.filtered(lambda line: not line.display_type)
        licenses = self.env['product.product']
        for software, _day in self._deployment_products().values():
            licenses |= software
        service = self._store_product('onsite_day')
        if lines.product_id & (licenses | service):
            if (
                len(lines.product_id & licenses) != 1
                or lines.product_id - (licenses | service)
                or len(lines) != len(lines.product_id)
                or any(line.product_uom_qty < 1 or not line.product_uom_qty.is_integer() for line in lines)
                or lines.product_id.product_tmpl_id.filtered('is_saas_product')
            ):
                raise ValidationError(
                    self.env._(
                        'Select one on-premises product and use whole numbers for licenses and service days.'
                    )
                )
            return
        pairs = self._dts_products()
        for base, scene in pairs.values():
            if not lines.product_id & (base | scene):
                continue
            # Both lines must belong to the same period. Never mix these
            # ordinary products with the SaaS user line that provisions a DB.
            if (
                not base
                or not scene
                or len(lines) != 2
                or lines.product_id != (base | scene)
                or lines.filtered_domain([('product_id', '=', base.id)]).product_uom_qty != 1
                or any(line.product_uom_qty < 1 or not line.product_uom_qty.is_integer() for line in lines)
                or lines.product_id.product_tmpl_id.filtered('is_saas_product')
            ):
                raise ValidationError(
                    self.env._(
                        'Choose one BlueDTS SaaS base and at least one scene for the same billing period.'
                    )
                )
            return
        return super()._validate_saas_subscription()

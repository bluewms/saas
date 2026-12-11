# License MIT (https://opensource.org/licenses/MIT).
from odoo import api, models


class IrUiMenu(models.Model):
    _inherit = 'ir.ui.menu'

    @api.model
    def _visible_menu_ids(self, debug=False):
        # Menu-loading RPCs also take an explicit debug argument.
        return super()._visible_menu_ids(debug=False)

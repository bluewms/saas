# License MIT (https://opensource.org/licenses/MIT).
from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _handle_debug(cls):
        # This addon is installed on tenants. Clear existing debug sessions
        # and ignore activation requests, including the assets and tests modes.
        if request.session.debug:
            request.session.debug = ''

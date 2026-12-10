# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
from odoo import SUPERUSER_ID, api
from odoo.addons.bluewms_saas_website.hooks import _configure_product_catalog


def migrate(cr, version):
    _configure_product_catalog(api.Environment(cr, SUPERUSER_ID, {}))

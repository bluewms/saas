# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo.exceptions import ValidationError
from odoo.http import request


def website_pricelist(pricelist_id=None):
    website = request.env.website
    if not pricelist_id:
        return website.pricelist_id
    try:
        pricelist = request.env['product.pricelist'].browse(int(pricelist_id)).exists()
    except (TypeError, ValueError):
        raise ValidationError(request.env._('Choose an available currency and price list.'))
    if not pricelist or not pricelist.active or not pricelist._is_available_on_website(website):
        raise ValidationError(request.env._('Choose an available currency and price list.'))
    return pricelist

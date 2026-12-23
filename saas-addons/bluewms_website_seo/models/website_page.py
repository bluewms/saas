from odoo import api, models


class WebsitePage(models.Model):
    _inherit = 'website.page'

    @api.model
    def _allow_to_use_cache(self, request):
        # Odoo shares page cache entries across hosts. Keep preview noindex
        # tags and language alternates out of the public site's cache.
        site = request.env.website
        if site._blue_public_site() and request.httprequest.url_root.rstrip('/') != site.domain:
            return False
        return super()._allow_to_use_cache(request)

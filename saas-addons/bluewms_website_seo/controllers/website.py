from urllib.parse import quote

from lxml import etree

from odoo import http
from odoo.addons.website.controllers.main import Website
from odoo.http import request

from ..content import REDIRECTS


class BlueWebsite(Website):
    @http.route([
        prefix + path + suffix
        for prefix in ('', '/en', '/zh_CN')
        for path in REDIRECTS
        for suffix in ('', '/')
    ], type='http', auth='public', website=True, multilang=False, sitemap=False, methods=['GET', 'HEAD'])
    def legacy_product(self, **kwargs):
        path = request.httprequest.path.rstrip('/')
        target = ('/en' if path.startswith('/en/') else '') + REDIRECTS['/' + path.split('/')[-1]]
        query = request.httprequest.query_string.decode('latin1')
        return request.redirect(target + ('?' + query if query else ''), code=301)

    @http.route()
    def sitemap_xml_index(self, **kwargs):
        """Only expose published public content, not cart components or trial handlers."""
        website = request.env.website
        if not website._blue_public_site():
            return super().sitemap_xml_index(**kwargs)
        if not website._is_indexable_url(request.httprequest.url_root):
            return request.redirect(website.get_base_url() + '/sitemap.xml', code=301, local=False)
        root = etree.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for path in sorted(website._blue_public_paths()):
            url = etree.SubElement(root, 'url')
            etree.SubElement(url, 'loc').text = website.get_base_url() + quote(path, safe='/-._~%')
        return request.make_response(
            etree.tostring(root, xml_declaration=True, encoding='UTF-8'),
            headers=[('Content-Type', 'application/xml; charset=utf-8'), ('Cache-Control', 'public, max-age=900')],
        )

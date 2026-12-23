from urllib.parse import unquote

from odoo import fields, models
from odoo.http import request
from odoo.tools.json import scriptsafe as json_safe

from odoo.addons.bluewms_saas_catalog.controllers.catalog import _offers

from ..content import EN, PRODUCTS, ZH


class Website(models.Model):
    _inherit = 'website'

    def _blue_public_site(self):
        return self.domain == 'https://www.bluewms.com'

    def _is_canonical_url(self):
        if super()._is_canonical_url():
            return True
        # Odoo compares the raw (escaped) URI with the localized Chinese slug.
        # Only relax encoding differences on clean, same-origin blog routes.
        http = request.httprequest
        if not self._blue_public_site() or http.query_string or not http.path.startswith('/blog/'):
            return False
        return unquote(http.base_url) == unquote(self._get_canonical_url())

    def _blue_private_page(self):
        path = request.httprequest.path.removeprefix('/en/')
        return self._blue_public_site() and path.strip('/').split('/')[0] in {
            'my', 'web', 'odoo', 'payment', 'shop', 'profile', 'saas_apps_signup', 'saas_operator',
        }

    def _blue_public_paths(self):
        site = self.with_user(self.user_id).with_context(website_id=self.id)
        result = set()
        for lang, prefix in [('zh_CN', ''), ('en_US', '/en')]:
            localized = site.with_context(lang=lang)
            pages = localized._get_website_pages([
                ('website_indexed', '=', True), ('visibility', '=', 'public'),
                ('website_published', '=', True),
            ])
            paths = {'/price', '/blog', '/terms'}
            paths.update(pages.mapped('url'))
            env = localized.env
            slug = env['ir.http']._slug
            blogs = env['blog.blog'].search(localized.website_domain())
            posts = env['blog.post'].search([
                ('blog_id', 'in', blogs.ids), ('website_published', '=', True),
                ('published_date', '<=', fields.Datetime.now()),
            ])
            for post in posts:
                path = '/blog/' + slug(post.blog_id)
                paths.update((path, path + '/' + slug(post)))
            for path in paths:
                if path and path.startswith('/') and not path.startswith('//'):
                    result.add('/en' if prefix and path == '/' else prefix + path)
        return result

    def _prepare_jsonld_vals(self):
        data = super()._prepare_jsonld_vals()
        if self._blue_public_site():
            data.update({
                'legalName': '宁波宝蓝物流科技有限公司',
                'alternateName': 'Ningbo Blue Logistics Technology Co., Ltd.',
                'email': 'lang@bluewms.com', 'telephone': '4008533551',
                'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales',
                                 'url': self.get_base_url() + '/contactus', 'availableLanguage': ['zh', 'en']},
                'address': {'@type': 'PostalAddress', 'addressCountry': 'CN',
                            'addressRegion': '浙江省', 'addressLocality': '宁波市', 'streetAddress': '鄞州区江南路289号'},
            })
        return data

    def _blue_product_offers(self, codes, prefix, en):
        prices = self.pricelist_id
        currency = prices.currency_id
        items = []
        for code in codes:
            terms = _offers(code).get(code, {})
            local = code.endswith('-local')
            term = 'once' if local else 'month'
            if term not in terms:
                continue
            base, unit = terms[term]
            amount = prices._get_product_price(base, 1)
            if not local:
                amount += prices._get_product_price(unit, 1)
            if local:
                label = 'On-premises · 1 license, no on-site service' if en else '本地部署 · 1 套软件，不含现场服务'
            elif code == 'dts':
                label = 'SaaS · 1 scene per month' if en else 'SaaS · 1 个场景，月付'
            else:
                label = 'SaaS · 1 user per month' if en else 'SaaS · 1 个用户，月付'
            items.append({
                '@type': 'Offer', 'name': label, 'priceCurrency': currency.name,
                'price': currency.round(amount),
                'url': self.get_base_url() + prefix + '/price?plan=' + code,
            })
        return items

    def _blue_discovery(self):
        if not self._blue_public_site():
            return {}
        en = request.lang.code == 'en_US'
        prefix = '/en' if en else ''
        path = request.httprequest.path.rstrip('/') or '/'
        if en and (path == '/en' or path.startswith('/en/')):
            path = path[3:] or '/'
        copy = EN if en else ZH
        if path not in copy:
            return {}
        title, summary, *questions = copy[path]
        site = self.get_base_url()
        url = site + prefix + ('' if prefix and path == '/' else path)
        org = self._prepare_jsonld_vals()
        publisher = {'@id': org['@id']}
        root = site + prefix + ('' if prefix else '/')
        lang = 'en-US' if en else 'zh-CN'
        graph = [org, {'@type': 'WebSite', '@id': site + '/#website', 'url': site + '/',
                       'name': 'BlueWMS', 'inLanguage': ['zh-CN', 'en-US'], 'publisher': publisher}]
        page = {
            '@type': {'/contactus': 'ContactPage', '/blog': 'CollectionPage',
                      '/products': 'CollectionPage'}.get(path, 'WebPage'),
            '@id': url + '#webpage', 'url': url, 'name': title, 'description': summary,
            'inLanguage': lang, 'isPartOf': {'@id': site + '/#website'},
        }
        graph.append(page)
        crumbs = [('Home' if en else '首页', root)]
        image = 'first-light'
        data = {'title': title, 'summary': summary, 'url': url, 'en': en, 'path': path,
                'questions': questions, 'offers': []}
        if path in PRODUCTS:
            name, image, codes = PRODUCTS[path]
            offers = self._blue_product_offers(codes, prefix, en)
            data.update(name=name, offers=offers)
            crumbs.extend([('Products' if en else '产品', site + prefix + '/products'), (name, url)])
            product = {
                '@type': ['SoftwareApplication', 'Product'], '@id': site + path + '#software',
                'name': name, 'description': summary, 'url': url, 'brand': publisher,
                'publisher': publisher, 'applicationCategory': 'BusinessApplication',
            }
            if offers:
                product['offers'] = offers
            if path == '/bluedts':
                product['sameAs'] = ['https://bluedts.com/', 'https://dts.bluewms.com/']
            graph.append(product)
            page['mainEntity'] = {'@id': product['@id']}
        elif path != '/':
            crumbs.append((title.split(' | ')[0], url))
        if path in ('/', '/products'):
            graph.append({'@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'name': info[0], 'url': site + prefix + route}
                for i, (route, info) in enumerate(PRODUCTS.items(), 1)
            ]})
        if len(crumbs) > 1:
            graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'name': label, 'item': link}
                for i, (label, link) in enumerate(crumbs, 1)
            ]})
        data['image'] = site + '/bluewms_saas_website/static/img/' + image + '.webp'
        if path in PRODUCTS:
            product['image'] = data['image']
        data['graph'] = json_safe.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
        return data

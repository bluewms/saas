from urllib.parse import parse_qs, urlsplit

from odoo import http
from odoo.addons.saas_apps.controllers.main import SaaSAppsController
from odoo.addons.saas_apps_signup.controllers.main import Main
from odoo.addons.saas_apps_signup.controllers.pricing import website_pricelist
from odoo.addons.website_sale.models.website import PRICELIST_SELECTED_SESSION_CACHE_KEY
from odoo.exceptions import UserError
from odoo.http import request
from werkzeug.exceptions import BadRequest
from werkzeug.urls import url_encode


def _quantity(raw, minimum=1):
    try:
        number = int(raw)
    except (TypeError, ValueError):
        raise BadRequest() from None
    if not minimum <= number <= 2147483647 or str(number) != str(raw):
        raise BadRequest()
    return number


def _published(product):
    return product.active and product.sale_ok and product.product_tmpl_id.website_published


def _available_service(product):
    return product and _published(product) and not product.product_tmpl_id.is_saas_product


def _offers(selected=None):
    env = request.env
    offers = {}
    for code, key in [('wms', 'wms_package'), ('supply', 'supply_chain')]:
        if selected and code != selected:
            continue
        package = env.ref('bluewms_sales_settings.' + key, raise_if_not_found=False)
        if package:
            package = package.sudo()
            if package.is_package and _published(package.month_product_id) and any(
                entry.state == 'done' for entry in package.operator_ids
            ):
                offers[code] = {
                    'month': (package.month_product_id, env.ref('saas_product.product_users_monthly')),
                    'year': (package.year_product_id, env.ref('saas_product.product_users_annually')),
                }
    sale = env['sale.order'].sudo()
    if not selected or selected == 'dts':
        pairs = sale._dts_products()
        if all(_available_service(p) for pair in pairs.values() for p in pair):
            offers['dts'] = pairs
    if not selected or selected in ('wms-local', 'dts-local'):
        for code, pair in sale._deployment_products().items():
            if (not selected or selected == code) and all(_available_service(p) for p in pair):
                offers[code] = {'once': pair}
    return offers


class Catalog(SaaSAppsController):
    @http.route()
    def user_page(self, plan='wms', period='month', users=1, scenes=1, licenses=1, days=0, **kw):
        offers = _offers()
        if not offers:
            return super().user_page(**kw)
        if plan not in offers:
            plan = next(iter(offers))
        if period not in offers[plan]:
            period = next(iter(offers[plan]))
        prices = request.env.website.pricelist_id
        rates = {
            code: {
                term: [prices._get_product_price(product, 1) for product in pair]
                for term, pair in terms.items()
            }
            for code, terms in offers.items()
        }
        return request.render('bluewms_saas_catalog.pricing', {
            'plan': plan, 'period': period, 'users': _quantity(users), 'scenes': _quantity(scenes),
            'licenses': _quantity(licenses), 'days': _quantity(days, 0),
            'plans': list(offers), 'rates': rates, 'pricelist': prices,
            'wms_id': request.env.ref('bluewms_sales_settings.wms_package').id if 'wms' in offers else False,
        })

    @http.route('/price/subscribe', type='http', auth='public', website=True, methods=['POST'])
    def subscribe(self, plan, period, pricelist_id, users=1, scenes=None, licenses=1, days=0, **kw):
        offers = _offers(plan)
        if website_pricelist(pricelist_id) != request.env.website.pricelist_id:
            return request.redirect('/price?' + url_encode({'plan': plan}))
        if plan not in offers or period not in offers[plan]:
            raise BadRequest()
        base, unit = offers[plan][period]
        if period == 'once':
            lines = [(base, _quantity(licenses)), (unit, _quantity(days, 0))]
        elif plan == 'dts':
            if scenes is None:  # An older browser tab still has the warehouse form.
                return request.redirect('/price?plan=dts')
            lines = [(base, 1), (unit, _quantity(scenes))]
        else:
            lines = [(base, 1), (unit, _quantity(users))]
        order = request.cart or request.env.website._create_cart()
        order._check_not_partially_paid()
        if order.state != 'draft':
            raise BadRequest()
        order.website_order_line.unlink()
        if order.build_id:
            order.build_id = False
        for product, quantity in lines:
            if quantity:
                order.with_context(skip_cart_verification=True)._cart_add(product_id=product.id, quantity=quantity)
        order._validate_saas_subscription()
        actual = {line.product_id.id: line.product_uom_qty for line in order.order_line if not line.display_type}
        if order.pricelist_id != request.env.website.pricelist_id or actual != {p.id: q for p, q in lines if q}:
            raise BadRequest()
        # Odoo's currency switcher only remembers an explicit selection if a
        # cart already existed. Keep this validated choice through billing.
        request.session[PRICELIST_SELECTED_SESSION_CACHE_KEY] = order.pricelist_id.id
        return request.redirect('/shop/cart')


class TrialForm(Main):
    @http.route()
    def portal_build_selector(self, database_name=None, redirect=None, operator_id=None, **kw):
        # Bookmarked trial links must never go through the paid checkout draft.
        if not redirect or urlsplit(redirect).path.endswith('/make_database_for_trial'):
            params = parse_qs(urlsplit(redirect or '').query)
            allowed = {k: v[0] for k, v in params.items() if k in ('pricelist_id', 'period', 'max_users_limit', 'saas_template_id')}
            return request.redirect('/saas_apps_signup/make_database_for_trial?' + url_encode(allowed))
        return super().portal_build_selector(database_name=database_name, redirect=redirect, operator_id=operator_id, **kw)

    @http.route()
    def make_database_for_trial(self, period='month', max_users_limit=1, database_name='', installing_modules=None,
                                saas_template_id=None, pricelist_id=None, **kw):
        trial = request.env['bluewms.trial'].sudo()
        template, operator = trial._offer()
        if (saas_template_id and str(saas_template_id) != str(template.id)) or installing_modules or period not in ('month', 'year'):
            raise BadRequest()
        seats = _quantity(max_users_limit)
        price = website_pricelist(pricelist_id)
        user = request.env.user
        partner = user.partner_id if not user._is_public() else None
        values = {
            'template_id': template.id, 'period': period, 'seats': seats, 'pricelist': price,
            'suffix': trial._suffix(operator), 'database_name': database_name, 'error': False,
            'contact': kw.get('contact', partner and partner.name or ''),
            'organization': kw.get('organization', partner and partner.parent_id.name or ''),
            'email': kw.get('email', partner and partner.email or ''),
            'phone': kw.get('phone', partner and partner.phone or ''),
        }
        if request.httprequest.method == 'POST':
            try:
                if kw.get('company_website'):
                    raise BadRequest()
                trial._submit(request.env.website, user, price, period, seats, database_name, values['contact'],
                              values['organization'], values['email'], values['phone'])
                return request.redirect('/trial/submitted')
            except UserError as exc:
                values['error'] = str(exc)
        return request.render('bluewms_saas_catalog.trial_form', values)

    @http.route('/trial/submitted', type='http', auth='public', website=True, methods=['GET'], sitemap=False)
    def submitted(self, **kw):
        return request.render('bluewms_saas_catalog.trial_received')

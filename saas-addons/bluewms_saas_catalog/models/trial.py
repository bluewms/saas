import re
import secrets
from urllib.parse import urlsplit

from odoo import api, fields, models, tools
from odoo.addons.website_sale.models.website import PRICELIST_SELECTED_SESSION_CACHE_KEY
from odoo.exceptions import AccessError, ValidationError
from odoo.http import request
from psycopg2.errors import UniqueViolation


class Trial(models.Model):
    _name = 'bluewms.trial'
    _description = 'BlueWMS Trial Application'
    _rec_name = 'hostname'
    _order = 'create_date desc, id desc'

    company_id = fields.Many2one('res.company', required=True)
    website_id = fields.Many2one('website', required=True)
    template_id = fields.Many2one('saas.template', required=True)
    operator_id = fields.Many2one('saas.operator', required=True)
    pricelist_id = fields.Many2one('product.pricelist', required=True)
    period = fields.Selection([('month', 'Monthly'), ('year', 'Annually')], required=True)
    seats = fields.Integer(required=True)
    hostname = fields.Char(required=True, index=True)
    contact = fields.Char(required=True)
    organization = fields.Char(required=True)
    phone = fields.Char(required=True)
    email = fields.Char(required=True)
    lang = fields.Char(required=True)
    user_id = fields.Many2one('res.users', ondelete='restrict')
    state = fields.Selection([
        ('pending', 'Pending review'), ('approved', 'Approved'), ('rejected', 'Rejected'),
    ], default='pending', required=True, index=True)
    reviewed_by = fields.Many2one('res.users')
    reviewed_at = fields.Datetime()
    build_id = fields.Many2one('saas.db', ondelete='set null')
    _pending_unique = models.UniqueIndex("(lower(email), hostname) WHERE state = 'pending'")

    @api.model
    def _offer(self):
        template = self.env.ref('bluewms_sales_settings.wms_package')
        if not template.is_package or not template.product_tmpl_id.website_published or not template.product_tmpl_id.sale_ok:
            raise ValidationError(self.env._('The trial is unavailable.'))
        deployment = template.operator_ids.filtered(lambda d: d.state == 'done')[:1]
        if not deployment:
            raise ValidationError(self.env._('No ready operator is available.'))
        return template, deployment.operator_id

    @api.model
    def _suffix(self, operator):
        host = urlsplit(operator.db_url_template.format(db_name='sample')).hostname or ''
        if not host.startswith('sample.'):
            raise ValidationError(self.env._('No ready operator is available.'))
        return host[len('sample'):]

    @api.model
    def _submit(self, website, actor, pricelist, period, seats, prefix, contact, organization, email, phone):
        template, operator = self._offer()
        if period not in ('month', 'year') or not 1 <= seats <= 2147483647:
            raise ValidationError(self.env._('Invalid subscription selection.'))
        if not pricelist.active or not pricelist._is_available_on_website(website):
            raise ValidationError(self.env._('Choose an available price list.'))
        prefix = (prefix or '').strip().lower()
        if not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', prefix) or prefix in {
            'www', 'admin', 'mail', 'api', 'odoo', 'saas', 'shop', 'localhost', 'ftp', 'smtp',
        }:
            raise ValidationError(self.env._('Enter only the subdomain prefix using letters, numbers and hyphens.'))
        slot = self.env['saas.db']._get_website_build_slot(operator, prefix)
        email = tools.email_normalize((email or '').strip())
        if not email or len(email) > 254 or not re.fullmatch(r'[+0-9() .-]{6,40}', phone or '') or len(re.sub(r'\D', '', phone)) < 6:
            raise ValidationError(self.env._('Enter a valid email address and phone number.'))
        if any(not value or not value.strip() or len(value) > 160 for value in (contact, organization)):
            raise ValidationError(self.env._('Enter your name and company.'))
        values = {
            'company_id': website.company_id.id, 'website_id': website.id, 'template_id': template.id,
            'operator_id': operator.id, 'pricelist_id': pricelist.id, 'period': period, 'seats': seats,
            'hostname': slot['host'], 'contact': contact.strip(), 'organization': organization.strip(),
            'email': email, 'phone': phone.strip(), 'lang': self.env.lang or 'zh_CN',
            'user_id': actor.id if actor and not actor._is_public() else False,
        }
        try:
            with self.env.cr.savepoint():
                return self.create(values)
        except UniqueViolation as exc:
            if exc.diag.constraint_name != 'bluewms_trial_pending_unique':
                raise
            raise ValidationError(self.env._('This application is already pending review.')) from None

    def _begin_review(self):
        self.ensure_one()
        if not self.env.user.has_group('saas.group_manager'):
            raise AccessError(self.env._('Only SaaS managers can review applications.'))
        self.check_access('read')
        application = self.sudo()
        application.lock_for_update(allow_referencing=True)
        application.invalidate_recordset()
        if application.state != 'pending':
            raise ValidationError(self.env._('This application was already reviewed.'))
        return application.with_company(application.company_id)

    def _owner(self):
        self.ensure_one()
        if self.user_id:
            if not self.user_id.active or self.user_id._is_public():
                raise ValidationError(self.env._('Check the workspace owner before approval.'))
            return self.user_id
        users = self.env['res.users'].with_context(active_test=False)
        existing = users.search([('login', '=ilike', self.email)])
        if existing:
            if (
                len(existing) != 1 or not existing.active or not existing.share or existing._is_public()
                or existing.login.lower() != self.email.lower() or tools.email_normalize(existing.email) != self.email
            ):
                raise ValidationError(self.env._('Check the workspace owner before approval.'))
            return existing
        company = self.env['res.partner'].create({'name': self.organization, 'is_company': True})
        partner = self.env['res.partner'].create({
            'name': self.contact, 'email': self.email, 'phone': self.phone, 'parent_id': company.id,
        })
        return users.with_context(no_reset_password=True, tracking_disable=True)._create_user_from_template({
            'name': self.contact, 'login': self.email, 'email': self.email, 'partner_id': partner.id,
            'lang': self.lang, 'database_lang': self.lang, 'password': secrets.token_urlsafe(36),
        })

    def action_approve(self):
        application = self._begin_review()
        with self.env.cr.savepoint():
            template, operator = application._offer()
            prefix = application.hostname.split('.')[0]
            if (template != application.template_id or operator != application.operator_id
                    or application.hostname != prefix + application._suffix(operator)
                    or not application.pricelist_id._is_available_on_website(application.website_id)):
                raise ValidationError(self.env._('Check the package, price list and domain before approval.'))
            owner = application._owner()
            build = application.env['saas.db']._create_website_build_draft(owner, operator, prefix)
            application.env['contract.contract']._create_saas_contract_for_trial(
                build, application.seats, application.period, saas_template_id=template.id,
                pricelist_id=application.pricelist_id.id,
            )
            application.write({
                'state': 'approved', 'user_id': owner.id, 'build_id': build.id,
                'reviewed_by': self.env.uid, 'reviewed_at': fields.Datetime.now(),
            })
        return True

    def action_reject(self):
        self._begin_review().write({
            'state': 'rejected', 'reviewed_by': self.env.uid, 'reviewed_at': fields.Datetime.now(),
        })
        return True


class Users(models.Model):
    _inherit = 'res.users'

    def _complete_saas_signup(self):
        """Old verification links must not create a trial without review."""
        self.ensure_one()
        options = self.saas_pending_signup or {}
        if cart_id := options.get('sale_order_id'):
            # Partner assignment normally resets the order currency but leaves
            # the quoted line amounts unchanged. Preserve the validated quote.
            cart = self.env['sale.order'].browse(int(cart_id)).exists()
            if cart and cart.website_id and cart.pricelist_id._is_available_on_website(cart.website_id):
                with self.env.protecting([cart._fields['pricelist_id']], cart):
                    result = super()._complete_saas_signup()
                if request and request.env.website == cart.website_id:
                    request.session[PRICELIST_SELECTED_SESSION_CACHE_KEY] = cart.pricelist_id.id
                    request.env.website.sudo().pricelist_id = cart.pricelist_id
                return result
        if options.get('sale_order_id') or not options.get('period'):
            return super()._complete_saas_signup()
        trial = self.env['bluewms.trial'].sudo()
        template, _operator = trial._offer()
        if str(options.get('saas_template_id')) != str(template.id):
            raise ValidationError(self.env._('Please apply for a trial from the pricing page.'))
        website = self.env.ref('base.default_website')
        price = self.env['product.pricelist'].browse(int(options.get('pricelist_id') or 0)).exists()
        trial._submit(
            website, self, price or website.pricelist_id, options['period'], int(options['max_users_limit']),
            options['database_name'], self.name, options.get('company_name'), self.email, self.phone,
        )
        self.saas_pending_signup = False

"""Run once in the explicit master Odoo shell after taking a paired backup.

This is an administrator-authorized quotation change, not an addon install hook.
Existing contracts and invoices retain their agreed prices.
"""
import json

from odoo import fields

website = env['website'].search([('company_id', '=', env.company.id)], order='id', limit=1)
website.ensure_one()
company = website.company_id
assert company.currency_id.name == 'USD', 'Review the company currency before configuring quotations.'
package = env['saas.template'].search([('is_package', '=', True)], limit=2)
package.ensure_one()
assert 'BlueWMS' in package.name
usd = env.ref('base.USD')
cny = env.ref('base.CNY')
cny.active = True
products = {
    'base_month': package.month_product_id,
    'base_year': package.year_product_id,
    'user_month': env.ref('saas_product.product_users_monthly'),
    'user_year': env.ref('saas_product.product_users_annually'),
}
print('PRICING_BEFORE=' + json.dumps({key: {'id': p.id, 'price': p.lst_price} for key, p in products.items()}))
package.write({'month_price': 100, 'year_price': 1000})
for suffix, amount in [('monthly', 25), ('annually', 250)]:
    attribute = env.ref('saas_product.product_users_attribute_subscription_value_' + suffix)
    attribute.price_extra = amount - attribute.product_tmpl_id.list_price
package.product_tmpl_id.with_context(lang='en_US').name = 'BlueWMS SaaS base subscription'
package.product_tmpl_id.with_context(lang='zh_CN').name = 'BlueWMS SaaS 基础订阅'
users = env.ref('saas_product.product_users')
users.with_context(lang='en_US').name = 'User subscriptions'
users.with_context(lang='zh_CN').name = '用户订阅'
for suffix, english, chinese in [('monthly', 'Monthly', '月付'), ('annually', 'Annually', '年付')]:
    value = env.ref('saas_product.product_attribute_value_subscription_' + suffix)
    value.with_context(lang='en_US').name = english
    value.with_context(lang='zh_CN').name = chinese

namespace = 'bluewms_sales_settings'

def identity(name, model, values):
    record = env.ref(namespace + '.' + name, raise_if_not_found=False)
    if record:
        record.write(values)
    else:
        record = env[model].create(values)
        env['ir.model.data'].create({'module': namespace, 'name': name, 'model': model, 'res_id': record.id, 'noupdate': True})
    return record

pricelists = {}
for currency, multiplier, sequence in [(usd, 1, 10), (cny, 6, 20)]:
    pricelist = identity('pricelist_' + currency.name.lower(), 'product.pricelist', {
        'name': 'BlueWMS ' + currency.name,
        'currency_id': currency.id, 'company_id': company.id,
        'website_id': website.id, 'selectable': True, 'active': True, 'sequence': sequence,
    })
    for key, price in [('base_month', 100), ('base_year', 1000), ('user_month', 25), ('user_year', 250)]:
        identity(currency.name.lower() + '_' + key, 'product.pricelist.item', {
            'pricelist_id': pricelist.id, 'applied_on': '0_product_variant',
            'product_id': products[key].id, 'min_quantity': 0,
            'compute_price': 'fixed', 'fixed_price': price * multiplier,
        })
        assert pricelist._get_product_price(products[key], 1) == price * multiplier
    pricelists[currency.name] = pricelist
# Preserve the selected public currency where possible; USD remains the default.
# Existing generic pricelists stay available but are not offered in this selector.
for other in website.pricelist_ids - pricelists['USD'] - pricelists['CNY']:
    if other.currency_id in (usd, cny):
        other.selectable = False
website.partner_id.property_product_pricelist = pricelists['USD']
website.user_id.partner_id.property_product_pricelist = pricelists['USD']
# A dated company rate supports actual CNY invoices at the approved fixed ratio.
# Historical accounting rates and documents are not rewritten.
today = fields.Date.context_today(website)
rate = env['res.currency.rate'].search([('currency_id', '=', cny.id), ('company_id', '=', company.id), ('name', '=', today)], limit=1)
values = {'currency_id': cny.id, 'company_id': company.id, 'name': today, 'company_rate': 6.0}
if rate:
    rate.write(values)
else:
    env['res.currency.rate'].create(values)
assert abs(usd._convert(1, cny, company, today, round=False) - 6) < 0.00001
provider = env['payment.provider'].search([('code', '=', 'custom'), ('custom_mode', '=', 'wire_transfer'), ('company_id', '=', company.id)], limit=1)
provider.ensure_one()
if provider.available_currency_ids:
    provider.available_currency_ids = [(4, usd.id), (4, cny.id)]
provider.with_context(lang='en_US').write({'name': 'Bank transfer', 'pending_msg': '<p>Transfer the exact amount and currency shown on your order. Contact lang@bluewms.com to confirm bank account details. Activation or renewal follows manual receipt verification.</p>'})
provider.with_context(lang='zh_CN').write({'name': '银行转账', 'pending_msg': '<p>请按订单显示的金额和币种付款。请联系 lang@bluewms.com 确认收款账户；到账人工核对后开通或续费。</p>'})
# This dedicated shell transaction is the explicit administrative release step.
env.cr.commit()
print('PRICING_CONFIGURED=' + json.dumps({'database': env.cr.dbname, 'USD': [100, 25], 'CNY': [600, 150], 'annual_USD': [1000, 250], 'annual_CNY': [6000, 1500], 'pricelists': {key: pl.id for key, pl in pricelists.items()}, 'provider': provider.id, 'existing_contracts_unchanged': True}))

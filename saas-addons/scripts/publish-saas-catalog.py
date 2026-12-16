"""Publish the two verified offers on the staging store in one Odoo shell transaction."""
from odoo import Command

assert env.cr.dbname in ('bluecatalog_test_1216', 'saas_master')
assert env.company.currency_id.name == 'USD'
assert 'bluewms.trial' in env
namespace = 'bluewms_sales_settings.'


def bind(name, record):
    env['ir.model.data']._update_xmlids([dict(xml_id=namespace + name, record=record, noupdate=True)])


def configure(name, model, values):
    record = env.ref(namespace + name, raise_if_not_found=False)
    if record:
        assert record._name == model
        record.with_context(lang='en_US').write(values)
    else:
        record = env[model].with_context(lang='en_US').create(values)
        bind(name, record)
    return record


supply = env.ref(namespace + 'supply_chain')
names = set(supply.template_module_ids.mapped('name'))
assert len(names) == 142 and {'sale_management', 'purchase', 'stock', 'account', 'purchase_vendorbill_advance'} <= names
assert not names.intersection({'sale_rent', 'sale_rent_stock', 'om_account_asset'})
ready = supply.operator_ids.filtered(lambda d: d.state == 'done' and d.operator_db_name == 'supply_chain_template_20')
ready.ensure_one()
assert ready.operator_id.db_url_template == 'https://{db_name}.parallelworldsport.com'
wms = env['saas.template'].search([('is_package', '=', True), ('id', '!=', supply.id)])
wms.ensure_one()
assert 'BlueWMS' in wms.name and wms.product_tmpl_id.website_published
assert ready.operator_id in wms.operator_ids.filtered(lambda d: d.state == 'done').operator_id
bind('wms_package', wms)
wms.product_tmpl_id.with_context(lang='en_US').description_sale = (
    '30 BlueWMS and MuK modules for inventory, counting, putaway, mobile barcodes, ERP and WCS '
    'integration, device protocols and AI configuration. External services and equipment require separate setup.'
)
wms.product_tmpl_id.with_context(lang='zh_CN').description_sale = (
    '含 30 个 BlueWMS 与 MuK 模块，覆盖库存、盘点、上架、PDA 条码、ERP 接口、WCS、设备协议和 AI 配置。'
    '外部服务及设备需单独配置。'
)
if not supply.is_package:
    supply.write({'is_package': True})
supply.write({'month_price': 100, 'year_price': 1000})
supply.with_context(lang='zh_CN').name = '供应链'
sale = {
    'sale_ok': True, 'purchase_ok': False, 'type': 'service', 'invoice_policy': 'order',
    'taxes_id': [Command.clear()], 'supplier_taxes_id': [Command.clear()],
}
supply.product_tmpl_id.with_context(lang='en_US').write({
    **sale, 'name': 'Supply Chain subscription', 'website_published': True,
})
supply.product_tmpl_id.with_context(lang='zh_CN').name = '供应链基础订阅'
prices = {'supply_month': (supply.month_product_id, 100), 'supply_year': (supply.year_product_id, 1000)}
for key, en, zh, price in [
    ('dts_warehouse', 'BlueDTS · Warehouse with one user (1 month)', 'BlueDTS · 仓库（含 1 位用户，1 个月）', 125),
    ('dts_extra', 'BlueDTS · Extra user (1 month)', 'BlueDTS · 额外用户（1 个月）', 25),
]:
    service = configure(key, 'product.product', {
        **sale, 'name': en, 'list_price': price, 'is_saas_product': False,
    })
    service.product_tmpl_id.with_context(lang='zh_CN').name = zh
    service.product_tmpl_id.website_published = True
    assert not service.product_tmpl_id.is_saas_product and not service.product_tmpl_id.saas_package_id
    prices[key] = service, price
for currency, scale in [('usd', 1), ('cny', 6)]:
    pl = env.ref(namespace + 'pricelist_' + currency)
    assert pl.active and pl.selectable and pl.currency_id.name.lower() == currency
    for key, (product, amount) in prices.items():
        configure(currency + '_' + key, 'product.pricelist.item', {
            'pricelist_id': pl.id, 'applied_on': '0_product_variant', 'product_id': product.id,
            'min_quantity': 0, 'compute_price': 'fixed', 'fixed_price': amount * scale,
        })
        assert pl._get_product_price(product, 3) == amount * scale
    for product, amount in [(wms.month_product_id, 100), (wms.year_product_id, 1000),
                            (env.ref('saas_product.product_users_monthly'), 25),
                            (env.ref('saas_product.product_users_annually'), 250)]:
        assert pl._get_product_price(product, 1) == amount * scale
# Odoo copies inherited views when the parent is website-specific. Only
# synchronize unmodified copies of our two extensions, never the parent pages.
for key in ('dts_purchase', 'trial_steps'):
    source = env.ref('bluewms_saas_catalog.' + key)
    localized = source.with_context(lang='zh_CN').arch_db
    assert localized != source.with_context(lang='en_US').arch_db
    for view in env['ir.ui.view'].search([('key', '=', source.key), ('website_id', '=', env.ref('base.default_website').id)]):
        if view != source and view.with_context(lang='zh_CN').arch_db == source.with_context(lang='en_US').arch_db:
            view.with_context(lang='zh_CN').arch_db = localized
env.cr.commit()
print('CATALOG_READY', env.cr.dbname, {k: p.id for k, (p, _) in prices.items()})

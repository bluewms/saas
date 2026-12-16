"""Add only WCSLink to the existing staging catalog after upgrading the addon."""

from odoo import Command

assert env.cr.dbname in ('bluedts_preview_1216', 'saas_master')
assert env.company.currency_id.name == 'USD'
namespace = 'bluewms_sales_settings.'
wms = env.ref(namespace + 'wms_package')
assert (
    wms.operator_ids.filtered(lambda d: d.state == 'done').operator_id.db_url_template
    == 'https://{db_name}.parallelworldsport.com'
)
assert '购买本地部署版' in env.ref('bluewms_saas_catalog.wcs_purchase').with_context(lang='zh_CN').arch_db
assert '中国区以外' in env.ref('bluewms_saas_catalog.pricing').with_context(lang='zh_CN').arch_db
day = env.ref(namespace + 'onsite_day')
assert day.website_published and day.uom_id == env.ref('uom.product_uom_day')
key = namespace + 'wcs_local'
product = env.ref(key, raise_if_not_found=False)
en = 'WCSLink On-premises'
zh = 'WCSLink 本地部署'
if not product:
    templates = env['product.template'].with_context(active_test=False)
    for lang, name in [('en_US', en), ('zh_CN', zh)]:
        assert not templates.with_context(lang=lang).search_count([('name', '=', name)])
    product = env['product.product'].with_context(lang='en_US').create(
        {
            'name': en,
            'type': 'service',
            'invoice_policy': 'order',
            'list_price': 14000,
            'uom_id': env.ref('uom.product_uom_unit').id,
            'sale_ok': True,
            'purchase_ok': False,
            'is_saas_product': False,
            'taxes_id': [Command.clear()],
            'supplier_taxes_id': [Command.clear()],
        }
    )
    product.product_tmpl_id.with_context(lang='zh_CN').name = zh
    product.product_tmpl_id.website_published = True
    env['ir.model.data']._update_xmlids([dict(xml_id=key, record=product, noupdate=True)])

assert product.with_context(lang='zh_CN').name == zh and product.with_context(lang='en_US').name == en
assert product.active and product.sale_ok and product.website_published and product.type == 'service'
assert not product.is_saas_product and not product.saas_package_id and not product.saas_app_id
assert env['sale.order']._deployment_products()['wcs-local'] == (product, day)
for currency, amount, daily in [('usd', 14000, 1000), ('cny', 68000, 3000)]:
    pl = env.ref(namespace + 'pricelist_' + currency)
    assert pl.active and pl.selectable and pl.currency_id.name.lower() == currency
    assert pl._get_product_price(day, 1) == pl._get_product_price(day, 3) == daily
    item = pl.item_ids.filtered(lambda row: row.product_id == product)
    if not item:
        item = env['product.pricelist.item'].create(
            {
                'pricelist_id': pl.id,
                'applied_on': '0_product_variant',
                'product_id': product.id,
                'min_quantity': 0,
                'compute_price': 'fixed',
                'fixed_price': amount,
            }
        )
    item.ensure_one()
    assert item.compute_price == 'fixed' and item.fixed_price == amount
    assert pl._get_product_price(product, 1) == pl._get_product_price(product, 2) == amount
env.cr.commit()
print('WCS_READY', env.cr.dbname, product.id)

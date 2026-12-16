"""Publish BlueDTS SaaS by scene and the two on-premises offers on staging."""

from odoo import Command

assert env.cr.dbname in ('bluedts_preview_1216', 'saas_master')
assert env.company.currency_id.name == 'USD'
namespace = 'bluewms_sales_settings.'
wms = env.ref(namespace + 'wms_package')
assert (
    wms.operator_ids.filtered(lambda d: d.state == 'done').operator_id.db_url_template
    == 'https://{db_name}.parallelworldsport.com'
)
assert env['ir.ui.view'].search_count([('key', '=', 'bluewms_saas_catalog.pricing')])


def bind(key, record):
    record.ensure_one()
    name = namespace + key
    previous = env.ref(name, raise_if_not_found=False)
    if previous:
        assert previous == record, name
    else:
        env['ir.model.data']._update_xmlids([dict(xml_id=name, record=record, noupdate=True)])


# Reuse the merchant's copy and both of its existing priced variants.
# The former warehouse SKU has been repurposed for on-site implementation.
# It remains separate from the subscription variants.
base = (
    env['product.template']
    .with_context(lang='zh_CN')
    .search(
        [
            ('name', '=', 'BlueDTS SaaS 基础订阅'),
        ]
    )
)
base.ensure_one()
assert base != wms.product_tmpl_id and (not base.saas_package_id or base.saas_package_id == wms)
assert not env['saas.template'].search_count([('product_tmpl_id', '=', base.id)])
assert len(base.product_variant_ids) == 2
products = {}
for period, label in [('month', 'monthly'), ('year', 'annually')]:
    option = env.ref('saas_product.product_attribute_value_subscription_' + label)
    product = base.product_variant_ids.filtered(
        lambda variant: option in variant.product_template_attribute_value_ids.product_attribute_value_id
    )
    bind('dts_base_' + period, product)
    products['base_' + period] = product
service = {
    'type': 'service',
    'invoice_policy': 'order',
    'sale_ok': True,
    'purchase_ok': False,
    'is_saas_product': False,
    'saas_package_id': False,
    'saas_app_id': False,
    'taxes_id': [Command.clear()],
    'supplier_taxes_id': [Command.clear()],
}
base.with_context(lang='en_US').write(
    {
        **service,
        'name': 'BlueDTS SaaS base subscription',
        'website_published': True,
        'description_sale': '3D logistics simulation and digital twins. Scene subscriptions are listed separately.',
    }
)
base.with_context(lang='zh_CN').write(
    {'name': 'BlueDTS SaaS 基础订阅', 'description_sale': '三维物流仿真与数字孪生，场景订阅按数量另列。'}
)

# These are ordinary service lines, never the WMS user product.
for term, amount, en, zh in [
    ('month', 25, 'BlueDTS SaaS scene (Monthly)', 'BlueDTS SaaS 场景订阅（月付）'),
    ('year', 250, 'BlueDTS SaaS scene (Annually)', 'BlueDTS SaaS 场景订阅（年付）'),
]:
    key = 'scene_' + term
    product = env.ref(namespace + 'dts_' + key, raise_if_not_found=False)
    if not product and term == 'month':
        product = env.ref(namespace + 'dts_extra', raise_if_not_found=False)
        if product:
            assert product.with_context(lang='zh_CN').name.startswith('BlueDTS · 额外')
    vals = {**service, 'name': en, 'list_price': amount}
    if product:
        assert product.product_tmpl_id.product_variant_count == 1
        product.product_tmpl_id.with_context(lang='en_US').write(vals)
    else:
        product = env['product.product'].with_context(lang='en_US').create(vals)
    product.product_tmpl_id.with_context(lang='zh_CN').name = zh
    product.product_tmpl_id.website_published = True
    bind('dts_' + key, product)
    products[key] = product

for currency, scale in [('usd', 1), ('cny', 6)]:
    pl = env.ref(namespace + 'pricelist_' + currency)
    assert pl.active and pl.selectable and pl.currency_id.name.lower() == currency
    for key, amount in [('base_month', 100), ('base_year', 1000), ('scene_month', 25), ('scene_year', 250)]:
        product = products[key]
        assert not product.is_saas_product and not product.saas_package_id
        item = pl.item_ids.filtered(lambda i: i.product_id == product and not i.min_quantity)
        if not item:
            item = env['product.pricelist.item'].create(
                {
                    'pricelist_id': pl.id,
                    'applied_on': '0_product_variant',
                    'product_id': product.id,
                    'min_quantity': 0,
                    'compute_price': 'fixed',
                    'fixed_price': amount * scale,
                }
            )
        item.ensure_one()
        assert item.compute_price == 'fixed' and item.fixed_price == amount * scale
        assert pl._get_product_price(product, 1) == pl._get_product_price(product, 4) == amount * scale

# Each currency has an independent commercial price, not an FX conversion.
local_products = [
    ('dts_local', 'BlueDTS+ On-premises', 'BlueDTS+ 本地部署', 28000, 136000),
    ('wms_local', 'BlueWMS+ On-premises', 'BlueWMS+ 本地部署', 28000, 136000),
    ('onsite_day', 'On-site service (day)', '现场服务（天）', 1000, 3000),
]
for key, en, zh, usd, cny in local_products:
    product = env.ref(namespace + key, raise_if_not_found=False)
    if not product and key == 'dts_local':
        product = env.ref(namespace + 'dts_warehouse')
        assert '本地部署' in product.with_context(lang='zh_CN').name
    if not product:
        product = env['product.product'].with_context(lang='zh_CN').search([('name', '=', zh)])
    is_day = key == 'onsite_day'
    unit = env.ref('uom.product_uom_day' if is_day else 'uom.product_uom_unit')
    vals = {**service, 'name': en, 'list_price': usd, 'uom_id': unit.id}
    if product:
        product.ensure_one()
        assert product.product_tmpl_id.product_variant_count == 1 and not product.is_saas_product
        product.product_tmpl_id.with_context(lang='en_US').write(vals)
    else:
        product = env['product.product'].with_context(lang='en_US').create(vals)
    template = product.product_tmpl_id
    template.with_context(lang='zh_CN').name = zh
    template.website_published = True
    bind(key, product)
    products[key] = product
    for currency, amount in [('usd', usd), ('cny', cny)]:
        pl = env.ref(namespace + 'pricelist_' + currency)
        item = pl.item_ids.filtered(lambda i: i.product_id == product and not i.min_quantity)
        if item:
            item.ensure_one()
            assert item.compute_price == 'fixed'
            item.fixed_price = amount
        else:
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
        assert pl._get_product_price(product, 1) == pl._get_product_price(product, 4) == amount

# Update the store's copied purchase links, leaving the main pages intact.
for key in ('dts_purchase', 'wms_purchase'):
    view = env.ref('bluewms_saas_catalog.' + key)
    assert '购买本地部署版' in view.with_context(lang='zh_CN').arch_db
    for copy in env['ir.ui.view'].search(
        [('key', '=', view.key), ('website_id', '=', env.ref('base.default_website').id)]
    ):
        if copy != view:
            for lang in ('en_US', 'zh_CN'):
                localized = view.with_context(lang=lang).arch_db
                if copy.with_context(lang=lang).arch_db != localized:
                    copy.with_context(lang=lang).arch_db = localized
env.cr.commit()
print('CATALOG_READY', env.cr.dbname, {k: p.id for k, p in products.items()})

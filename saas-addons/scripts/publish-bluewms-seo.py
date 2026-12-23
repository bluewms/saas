"""Odoo shell, master only. Deploy after installing bluewms_website_seo with HTTP stopped."""
import json
import re

from odoo.addons.bluewms_website_seo.content import EN, PRODUCTS, REDIRECTS, ZH

assert env.cr.dbname in ('saas_master', 'bw_seo_preview_1223')
site = env.ref('base.default_website')
target = 'https://www.bluewms.com'
previous = 'https://parallelworldsport.com'
params = env['ir.config_parameter']
assert site.domain in (previous, target) and params.get_str('web.base.url') in (previous, target)
assert site.default_lang_id.code == 'zh_CN' and 'en_US' in site.language_ids.mapped('code')
assert env['ir.module.module'].search_count([('name', '=', 'bluewms_website_seo'), ('state', '=', 'installed')])
assert not env['ir.module.module'].search_count([('state', 'in', ['to install', 'to remove', 'to upgrade'])])

lines = ['# BlueWMS', '', '> 宁波宝蓝物流科技有限公司 · Warehouse software, equipment integration and factory simulation.']
for label, data, prefix in [('中文', ZH, ''), ('English', EN, '/en')]:
    lines += ['', '## ' + label, '']
    for path, (title, summary, *_) in data.items():
        slug = prefix if prefix and path == '/' else prefix + path
        lines.append(f'- [{title}]({target}{slug}) — {summary}')
lines += ['', '## BlueDTS', '', '- [BlueDTS](https://bluedts.com/)',
          '- [国内加速入口 · Mainland China access](https://dts.bluewms.com/)', '']
llms = '\n'.join(lines)
robots = '\n'.join('Disallow: ' + prefix + path for path in [
    '/odoo', '/web/database', '/web/session/', '/my$', '/payment/',
    '/shop/address', '/saas_apps_signup/', '/saas_operator/',
    '/profile/', '/price/subscribe',
] for prefix in ('', '/*'))
assert not site.llms_txt or site.llms_txt == llms
assert not site.robots_txt or site.robots_txt == robots or env.cr.dbname == 'bw_seo_preview_1223'
site.write({'domain': target, 'robots_txt': robots, 'llms_txt': llms})
params.set_str('web.base.url', target)
params.set_bool('web.base.url.freeze', True)

pages = env['website.page'].with_context(website_id=site.id, lang='en_US')
for old, new in REDIRECTS.items():
    page = pages.search([('website_id', '=', site.id), ('url', 'in', [old, new])])
    page.ensure_one()
    if page.url == old:
        page.write({'url': new})
    assert page.url == new and page.with_context(lang='zh_CN').url == new
    menu = env['website.menu'].search([('website_id', '=', site.id), ('page_id', '=', page.id)])
    menu.ensure_one()
    for lang in ('en_US', 'zh_CN'):
        if menu.with_context(lang=lang).name != PRODUCTS[new][0]:
            menu.with_context(lang=lang).write({'name': PRODUCTS[new][0]})

# Only touch complete quoted paths. Never rewrite /saas_* controllers, asset
# names, adjacent slugs or arbitrary occurrences in an archived article.
routes = re.compile(r"""(?P<q>['"])(?P<prefix>/en)?(?P<slug>/software|/saas|/wcs-link|/blue-dts)(?=['"?#])""")
def updated(value):
    return routes.sub(lambda m: m['q'] + (m['prefix'] or '') + REDIRECTS[m['slug']], value)

# Preserve all language variants, custom page copies, and blog timestamps.
env.flush_all()
env.cr.execute("SELECT id,arch_db FROM ir_ui_view WHERE key LIKE 'bluewms_saas_%%' AND (website_id IS NULL OR website_id=%s) FOR UPDATE", (site.id,))
changed = []
for rec_id, variants in env.cr.fetchall():
    mapped = {lang: updated(arch).replace('Blue DTS', 'BlueDTS').replace('WCS Link', 'WCSLink') for lang, arch in variants.items()}
    if mapped != variants:
        env.cr.execute('UPDATE ir_ui_view SET arch_db=%s::jsonb WHERE id=%s', (json.dumps(mapped), rec_id))
        changed.append(rec_id)
env.cr.execute('SELECT p.id,p.content FROM blog_post p JOIN blog_blog b ON b.id=p.blog_id WHERE b.website_id=%s AND p.content IS NOT NULL FOR UPDATE OF p', (site.id,))
for rec_id, variants in env.cr.fetchall():
    mapped = {lang: updated(body) for lang, body in variants.items()}
    if mapped != variants:
        env.cr.execute('UPDATE blog_post SET content=%s::jsonb WHERE id=%s', (json.dumps(mapped), rec_id))
env.invalidate_all()
env.transaction.invalidate_ormcache('templates')
for lang in ('en_US', 'zh_CN'):
    for view in env['ir.ui.view'].with_context(website_id=site.id, lang=lang).browse(changed):
        view._check_xml()
assert site._blue_public_site()
env.cr.commit()
print('SEO_READY', env.cr.dbname, len(changed), len(PRODUCTS))

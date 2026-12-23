# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).


def _configure_product_catalog(env):
    """Bind product pages and reuse the site's existing navigation records."""
    website = env["website"].search(
        [("company_id", "=", env.company.id)], order="id", limit=1,
    )
    website.ensure_one()
    pages = [
        ("/", "首页", "homepage", "BlueWMS | AI 让仓储软件适应你的业务", "面向合作伙伴的 BlueWMS+ 定制开发、可定制的 BlueWMS SaaS、WCSLink 与 BlueDTS 仓库仿真。"),
        ("/products", "产品", "products", "BlueWMS 产品 | 定制开发、AI SaaS、WCS 与仓库仿真", "了解 BlueWMS+、BlueWMS SaaS、WCSLink 与 BlueDTS，连接业务、设备与数字仓库。"),
        ("/bluewms-plus", "BlueWMS+", "software", "BlueWMS+ | 面向合作伙伴的定制开发与现场部署支持", "为自动化集成商、设备供应商及解决方案伙伴提供仓储软件定制开发、系统对接与现场部署支持，结合五类 AI 自然语言定制能力。"),
        ("/bluewms-saas", "BlueWMS SaaS", "saas", "BlueWMS SaaS | AI 驱动的可定制仓储 SaaS", "标准化仓储底座，五类 AI 自然语言定制入口。按用户订阅，首月免费，让云端软件适应真实业务。"),
        ("/wcslink", "WCSLink", "wcs_link", "WCSLink | 连接仓储业务与自动化设备", "以任务编排、设备连接与执行反馈衔接 WMS、AGV 和现场物流设备，支持项目化集成。"),
        ("/bluedts", "BlueDTS", "blue_dts", "BlueDTS | 仓库三维仿真与数字孪生", "BlueDTS 仓库三维仿真与数字孪生，联动 WCS 模拟 AGV 运行与整仓作业流程，支持自动化项目方案验证。"),
        ("/contactus", "联系我们", "contact", "关于宝蓝与联系我们 | BlueWMS 软件与 AI", "宁波宝蓝物流科技有限公司专注仓储与自动化物流软件，以模块化架构和自研 AI 定制能力连接合作伙伴、业务与现场。"),
    ]
    for url, name, template, title, description in pages:
        view = env.ref("bluewms_saas_website." + template)
        view.website_id = website
        page = env["website.page"].search([
            ("url", "=", url), ("website_id", "=", website.id),
        ], limit=1)
        if not page:
            page = env["website.page"].search([
                ("url", "=", url), ("website_id", "=", False),
            ], limit=1)
        values = {
            "name": name, "url": url, "view_id": view.id,
            "website_id": website.id, "is_published": True,
            "website_indexed": True, "website_meta_title": title,
            "website_meta_description": description,
        }
        if page:
            page.write(values)
        else:
            env["website.page"].create(values)

    def menu(name, url, parent, sequence):
        record = env["website.menu"].search([
            ("website_id", "=", website.id), ("url", "=", url),
        ], order="id", limit=1)
        values = {
            "name": name, "url": url, "parent_id": parent.id,
            "website_id": website.id, "sequence": sequence,
        }
        if record:
            record.write(values)
        else:
            record = env["website.menu"].create(values)
        return record

    root = website.menu_id
    menu("首页", "/", root, 10)
    products = menu("产品", "/products", root, 20)
    for sequence, (name, url) in enumerate([
        ("BlueWMS+", "/bluewms-plus"), ("BlueWMS SaaS", "/bluewms-saas"),
        ("WCSLink", "/wcslink"), ("BlueDTS", "/bluedts"),
    ], start=1):
        menu(name, url, products, sequence * 10)
    for sequence, (name, url) in enumerate([
        ("价格", "/price"), ("博客", "/blog"), ("联系我们", "/contactus"),
    ], start=3):
        menu(name, url, root, sequence * 10)
    _configure_bilingual_content(env, website)


def post_init_hook(env):
    website = env["website"].search(
        [("company_id", "=", env.company.id)], order="id", limit=1,
    )
    website.ensure_one()
    chinese = env["res.lang"].search([
        ("code", "=", "zh_CN"), ("active", "=", True),
    ], limit=1)
    values = {"name": "BlueWMS 软件与 SaaS", "homepage_url": False}
    if chinese:
        values.update(default_lang_id=chinese.id, language_ids=[(6, 0, [chinese.id])])
    website.write(values)
    website.company_id.write({
        "name": "宁波宝蓝物流科技有限公司", "email": "lang@bluewms.com",
        "phone": "4008533551", "website": "https://www.bluewms.com",
    })
    env.ref("bluewms_saas_website.website_layout").website_id = website
    env.ref("saas_apps.price").write({
        "website_meta_title": "BlueWMS SaaS 套餐与价格 | 首月免费",
        "website_meta_description": "月付基础费 USD 100＋每用户 USD 25，人民币基础费 600 元＋每用户 150 元。首月免费。",
    })
    _configure_product_catalog(env)


def _configure_bilingual_content(env, website):
    english = env['res.lang'].search([('code', '=', 'en_US')], limit=1)
    chinese = env['res.lang'].search([('code', '=', 'zh_CN')], limit=1)
    website.write({'name': 'BlueWMS', 'language_ids': [(6, 0, [chinese.id, english.id])], 'default_lang_id': chinese.id})
    english_names = {
        '/': ('Home', 'BlueWMS | Warehouse software that adapts to your business'),
        '/products': ('Products', 'BlueWMS products | Partner solutions, AI SaaS, WCS and simulation'),
        '/bluewms-plus': ('BlueWMS+', 'BlueWMS+ | Partner development and deployment support'),
        '/bluewms-saas': ('BlueWMS SaaS', 'BlueWMS SaaS | AI-powered customizable warehouse software'),
        '/wcslink': ('WCSLink', 'WCSLink | Connect operations to automation execution'),
        '/bluedts': ('BlueDTS', 'BlueDTS | Warehouse simulation and digital twins'),
        '/contactus': ('Contact', 'About BlueWMS and contact us'),
    }
    for url, (name, title) in english_names.items():
        page = env['website.page'].search([('website_id', '=', website.id), ('url', '=', url)], limit=1)
        original = {key: page.with_context(lang='zh_CN')[key] for key in ['name', 'website_meta_title', 'website_meta_description']}
        description = {
            '/': 'Four connected products for warehouse operations. Partner delivery, customizable SaaS, WCS execution and digital twins, supported by five AI customization domains.',
            '/products': 'Explore BlueWMS+, BlueWMS SaaS, WCSLink and BlueDTS for connected warehouse operations.',
            '/bluewms-plus': 'Custom warehouse software, integration and on-site deployment support for automation integrators, equipment suppliers and solution partners.',
            '/bluewms-saas': 'Standard warehouse software with five AI natural-language customization domains. Base subscription plus user licenses. First month free.',
            '/wcslink': 'Connect WMS tasks to equipment workflows through orchestration, communication and execution feedback.',
            '/bluedts': '3D warehouse simulation and digital twins connecting layouts, AGVs and WCS tasks. Visit bluedts.com.',
            '/contactus': 'Meet the team behind BlueWMS. Warehouse management and automation software, modular architecture and our own AI customization.',
        }[url]
        page.with_context(lang='en_US').write({'name': name, 'website_meta_title': title, 'website_meta_description': description})
        page.with_context(lang='zh_CN').write(original)
    for url, english_name in [('/', 'Home'), ('/products', 'Products'), ('/price', 'Pricing'), ('/blog', 'Blog'), ('/contactus', 'Contact')]:
        record = env['website.menu'].search([('website_id', '=', website.id), ('url', '=', url)], limit=1)
        chinese_name = record.with_context(lang='zh_CN').name
        record.with_context(lang='en_US').name = english_name
        record.with_context(lang='zh_CN').name = chinese_name
    pricing = env.ref('saas_apps.price')
    pricing.with_context(lang='en_US').write({'website_meta_title': 'BlueWMS SaaS pricing | Base fee plus users', 'website_meta_description': 'USD 100 base + USD 25 per user each month, or CNY 600 + CNY 150 per user. First month free.'})
    pricing.with_context(lang='zh_CN').write({'website_meta_title': 'BlueWMS SaaS 价格 | 基础费＋用户订阅', 'website_meta_description': '月付基础费 USD 100＋每用户 USD 25，人民币基础费 600 元＋每用户 150 元。首月免费。'})

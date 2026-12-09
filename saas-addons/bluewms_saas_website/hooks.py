# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).


def post_init_hook(env):
    website = env["website"].search([("company_id", "=", env.company.id)], order="id", limit=1)
    website.ensure_one()
    chinese = env["res.lang"].search([("code", "=", "zh_CN"), ("active", "=", True)], limit=1)
    values = {"name": "BlueWMS 软件与 SaaS", "homepage_url": False}
    if chinese:
        values.update(default_lang_id=chinese.id, language_ids=[(6, 0, [chinese.id])])
    website.write(values)
    website.company_id.write({
        "name": "宁波宝蓝物流科技有限公司",
        "email": "lang@bluewms.com",
        "phone": "4008533551",
        "website": "https://www.bluewms.com",
    })
    env.ref("bluewms_saas_website.website_layout").website_id = website
    pages = [
        ("/", "首页", "homepage", "BlueWMS | 让仓储作业，更有序", "连接库存、条码、ERP 与自动化设备的模块化仓储软件。BlueWMS SaaS 按用户订阅，首月免费。"),
        ("/software", "产品能力", "software", "BlueWMS 软件能力 | 库存、条码、ERP 与 WCS", "从库存与盘库到条码作业、ERP 接口、WCS 和 AI 配置，了解 BlueWMS 的模块化能力。"),
        ("/saas", "SaaS", "saas", "BlueWMS SaaS | 从一个云端仓库开始", "独立租户数据库、按用户订阅和模块化仓储应用，让软件开通与维护更简单。"),
        ("/contactus", "联系我们", "contact", "联系 BlueWMS | 预约软件演示与项目沟通", "与宁波宝蓝物流科技有限公司联系，了解 BlueWMS 仓储软件与 SaaS 套餐。"),
    ]
    for url, name, template, title, description in pages:
        view = env.ref("bluewms_saas_website." + template)
        view.website_id = website
        page = env["website.page"].search([("url", "=", url), ("website_id", "=", website.id)], limit=1)
        if not page:
            page = env["website.page"].search([("url", "=", url), ("website_id", "=", False)], limit=1)
        page_values = {
            "name": name,
            "url": url,
            "view_id": view.id,
            "website_id": website.id,
            "is_published": True,
            "website_indexed": True,
            "website_meta_title": title,
            "website_meta_description": description,
        }
        if page:
            page.write(page_values)
        else:
            env["website.page"].create(page_values)
    env.ref("saas_apps.price").write({
        "website_meta_title": "BlueWMS SaaS 套餐与价格 | 首月免费",
        "website_meta_description": "30 个 BlueWMS / MuK 模块，月付每用户 USD 100，年付每用户 USD 1,000。首月免费，按用户订阅。",
    })
    root_menu = website.menu_id
    root_menu.child_id.unlink()
    for sequence, (name, url) in enumerate([
        ("首页", "/"), ("产品能力", "/software"), ("SaaS", "/saas"),
        ("价格", "/price"), ("博客", "/blog"), ("联系我们", "/contactus"),
    ], start=1):
        env["website.menu"].create({
            "name": name, "url": url, "parent_id": root_menu.id,
            "website_id": website.id, "sequence": sequence * 10,
        })

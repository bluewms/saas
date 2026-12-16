{
    "name": "BlueWMS SaaS Website",
    "summary": "Product website, SaaS plans and editorial pages for BlueWMS",
    "version": "20.0.1.2.0",
    "license": "LGPL-3",
    "author": "BlueWMS",
    "depends": ["website_blog", "saas_apps_signup"],
    "data": [
        "views/layout_templates.xml",
        "views/pages_templates.xml",
        "views/products_templates.xml",
        "views/pricing_templates.xml",
        "views/blog_templates.xml",
    ],
    "assets": {
        "web.assets_frontend_minimal": [
            "bluewms_saas_website/static/src/navigation.js",
        ],
        "web.assets_frontend_lazy": [
            ("remove", "bluewms_saas_website/static/src/navigation.js"),
        ],
        "web.assets_frontend": [
            "bluewms_saas_website/static/src/website.scss",
            "bluewms_saas_website/static/src/website.js",
        ],
    },
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}

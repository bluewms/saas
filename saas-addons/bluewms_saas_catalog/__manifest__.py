{
    "name": "BlueWMS SaaS Catalog and Trial Review",
    "version": "20.0.1.1.0",
    "author": "BlueWMS",
    "license": "AGPL-3",
    "depends": ["bluewms_saas_website"],
    "data": [
        "security/ir.access.csv",
        "views/trial_views.xml",
        "views/catalog_templates.xml",
        "views/trial_templates.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "bluewms_saas_catalog/static/src/catalog.scss",
        ],
        "web.assets_frontend_minimal": [
            "bluewms_saas_catalog/static/src/catalog.js",
        ],
        "web.assets_frontend_lazy": [
            ("remove", "bluewms_saas_catalog/static/src/catalog.js"),
        ],
    },
    "installable": True,
}

{
    "name": "SaaS MuK Web Responsive Compatibility",
    "summary": "Use the MuK app menu when both backend themes are installed",
    "version": "20.0.1.0.0",
    "license": "LGPL-3",
    "author": "BlueWMS",
    "depends": ["web_responsive", "muk_web_theme"],
    "assets": {
        "web.assets_backend": [
            (
                "remove",
                "web_responsive/static/src/components/apps_menu/*",
            ),
        ],
        "web.assets_web_dark": [
            (
                "remove",
                "web_responsive/static/src/components/apps_menu/apps_menu.dark.scss",
            ),
        ],
    },
    "auto_install": True,
    "installable": True,
    "application": False,
}

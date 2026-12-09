SaaS MuK Web Responsive Compatibility
=====================================

The SaaS expiration extension requires ``web_responsive``. BlueWMS can also
install ``muk_web_theme``. Both addons replace the same apps-menu Dropdown in
``web.NavBar.AppsMenu``; loading both replacements prevents the web client from
starting, even though installation and asset bundling succeed.

This link addon installs automatically when both themes are installed. Its asset
directives remove only the OCA apps-menu component, its preferences and its styles.
The MuK app menu and apps bar handle navigation. Other Web Responsive features
remain available. Databases without MuK keep the OCA apps menu.

Install this addon in existing combined-theme tenants and their template database.
New tenants cloned from the upgraded template inherit it. It adds no business
models and does not change subscriptions or payment configuration.

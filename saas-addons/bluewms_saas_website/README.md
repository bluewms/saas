# BlueWMS SaaS Website

Native Odoo 20 website for BlueWMS software and SaaS subscriptions. Install on the
SaaS master database only; it depends on the existing pricing/signup flow and the
native blog application.

The install hook binds the first company website's home/contact pages, adds the
software/SaaS pages, sets Chinese as the default language, updates official company
contact details, and replaces its navigation with six product-focused links.
Existing website pages remain available in the database. The existing uploaded
logo, subscriptions, products, payment providers and tenant databases are reused.

The layout inherits `website.layout`, after theme customizations, and retains the
native body classes and frontend navigation hooks. The pricing layout keeps the
SaaS calculator's IDs, data attributes and checkout/signup handlers. Its small JS
extension controls the mobile menu and defaults to the sole package/monthly plan.
The warehouse and AI visuals are explicitly labeled illustrations, not live data.

Historical articles are migrated separately with `scripts/import-legacy-blogs.py`;
content and exports are not shipped inside this addon or committed to Git.
See `docs/bluewms-website.md` for migration, verification and rollback instructions.

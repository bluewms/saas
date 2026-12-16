# BlueWMS SaaS Website

Native Odoo 20 product and SaaS website, installed on the SaaS master only.
The product family comprises BlueWMS+ partner development/deployment support,
BlueWMS SaaS, WCS Link and Blue DTS. Five AI natural-language customization domains
are explained on both the partner and SaaS pages. A company introduction appears
on the contact page.

English source templates and native Chinese translations support both languages.
A keyboard/touch-accessible product submenu and language switch work on desktop
and mobile. Product/menu/page updates are applied by the versioned migration.
The layout retains native Odoo frontend hooks and the existing uploaded logo.

Pricing reuses native SaaS calculators, pricelists, checkout and signup handlers.
USD/CNY quotations are configured explicitly by the administrator script, not by
installing this marketing addon. Historical English blog overviews are a separate
migration; article exports, credentials and private content are not in Git.

See `docs/bluewms-catalog-pricing.md` for billing, migration, testing and rollback,
and `docs/bluewms-website.md` for the first website release and archive import.

## Partner website and BlueDTS release

Version 20.0.1.2.0 keeps the database menu hierarchy, uploaded logo and pricing
handlers. The product dropdown links directly to /products because Odoo resolves
the submenu parent itself to a fragment. The four hero slides change on request
using the number buttons, arrows or keyboard. The generated warehouse scenes
are illustrations. The three equipment images are renders of BlueDTS runtime
models (see static/img/BlueDTS-LICENSE.txt).

After a paired master database and filestore backup, upgrade only
bluewms_saas_website on the master with --i18n-overwrite. Run
scripts/publish-bluedts.py in the same database's Odoo shell to create the
English and Chinese versions of a single native article in the migrated
Products blog. It requires bluewms_legacy_blog.blog_32 and both languages.
The article is referenced by bluewms_editorial.bluedts_launch, independently
of the database ID and the localized slug. It is published without a mailing.
A retry checks the article and does not replace its content or date.

Check the four slide links and the product submenu on desktop and mobile.
Check the release from the home page, the product page and the journal in
both languages. Verify the legacy article timestamps and publication states,
menu records and price rules against the pre-release snapshot. Roll back code,
database and filestore together if required. Tenant databases are out of scope.

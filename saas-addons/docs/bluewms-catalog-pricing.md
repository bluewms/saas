# Product catalog, bilingual website and fixed USD/CNY quotations

## Website content

The product menu has four children: BlueWMS+ (`/software`), BlueWMS SaaS (`/saas`),
WCS Link (`/wcs-link`) and Blue DTS (`/blue-dts`). `/products` is their overview.
BlueWMS+ targets automation integrators, equipment suppliers and solution partners,
with custom development, systems integration and on-site deployment support.
BlueWMS+ and SaaS both explain five AI rule domains: putaway, WCS tasks, ERP mapping,
device protocols and barcodes. This is configurable industrial SaaS, with human
validation/publication and professional development for extensions outside those
rule domains.

Blue DTS is presented as a product in testing, with a link to
`https://www.bluedts.com/`. Do not load-test that rate-limited test website.
Company information appears beneath contact details at `/contactus#about`.

Templates use English source terms and native `i18n/zh_CN.po` translations.
Chinese is the default; English uses `/en`. The header exposes both languages,
independently of the order currency. Native menus/page SEO have both translations.
Version `20.0.1.1.0` has a post-migration script to bind new pages and reparent the
existing product menus, without deleting other content or business records.

`localize-bluewms-archive.py` adds accurate English titles, teasers and **labelled
English overviews** for nine public historical Chinese articles, linking back to
the complete Chinese originals. These are overviews, not full translations of the
technical archives. Original Chinese bodies, publication states and timestamps
are preserved; 17 drafts stay unpublished. Because the overview and original have
different HTML structures, this administrator-only migration writes the two
language JSON bodies with parameterized SQL to avoid ORM HTML term realignment.
The ordinary product/marketing pages use normal Odoo translations.

## Approved quotation model

| Billing | USD base | USD per user | CNY base | CNY per user |
|---|---:|---:|---:|---:|
| Monthly | 100 | 25 | 600 | 150 |
| Annual | 1,000 | 250 | 6,000 | 1,500 |

One user costs USD 125 or CNY 750 monthly. Four users cost USD 200 or CNY 1,200
monthly; their annual total is USD 2,000 or CNY 12,000. Annual pricing retains the
previous ten-month equivalent. The first-month trial remains unchanged.

The existing package sale product is the base subscription (quantity one), and
the user product carries the chosen user quantity. `configure-bluewms-pricing.py`
explicitly changes these quotations in the master database after a backup. It
creates selectable USD/CNY website pricelists and fixed variant rules at 1:6.
It adds a dated company CNY rate of six per USD for actual CNY accounting, without
rewriting historical rates. Existing contracts/invoices retain their agreed
prices; this changes new quotations and subscriptions only.

The price page reads native pricelist prices, not a visual-only multiplier.
Currency switching uses Odoo's pricelist route and preserves the user count and
billing period in the page URL. Checkout therefore uses the same saved currency
and amounts. The signup flow validates the selected website pricelist and stores
it with the pending signup; a later email/token callback keeps that selection.
Trial contracts use that pricelist and currency. Paid-invoice contracts explicitly
retain the invoice currency and originating order pricelist, preventing CNY
amounts being interpreted as USD. Incomplete base/user combinations and mixed
billing periods are rejected before payment and provisioning.

The bank-transfer provider supports both currencies, with manual receipt
verification. Its instructions request confirmation of the actual bank account
with sales. No receiving account is invented, and no real payment is simulated.

## Release and rollback

Take a fresh paired `saas_master` database/filestore backup and record the active
Git revision. Test the release in the isolated preview with cron/queue processing
disabled. Preview addon overrides must precede `/mnt/extra-addons`, since the
production checkout already contains the website and signup modules.

Commit/push code and use the existing `sync-cloud-code.sh` release path. On the
master only, upgrade `saas_apps_signup,bluewms_saas_website`, then execute the two
administrator scripts in its explicit Odoo shell:

- `scripts/configure-bluewms-pricing.py`
- `scripts/localize-bluewms-archive.py`

Restart the master to clear language/template/asset caches, and run public QA.
Do not install these marketing changes in tenant/template databases. Restoring
just code will not undo new quotations or content translations: a full rollback
uses the recorded code plus the paired database/filestore backup.

Verification covers both languages and desktop/mobile navigation, complete
marketing translations, all four products, company introduction, USD/CNY monthly
and annual calculations, cart currency/amounts and signup pricelist persistence.
`TestSaasPricingCurrency` exercises actual CNY trial contracts, renewal invoice
currency, annual rules, unavailable pricelists, mandatory base/matching periods,
and paid-invoice contract currency/idempotence with simulated callbacks only in
rolled-back tests. No release check sends signup mail or a real payment.

## Production verification: 2026-12-10

Runtime source: `9ac613a1e646b14d3d3525f764f1d0e245448da4`; previous runtime:
`e531f8d111e28095098b2962e58abd24aa988581`. A verified paired database/filestore
backup is retained in `/srv/bluewms-saas/product-catalog-20261210/production-release/`.
Chinese and English product sites are live at the root and `/en` respectively.

All 36 public desktop/mobile/language page checks passed. Both languages passed
USD/CNY monthly/annual calculations, CNY cart totals, signup pricelist persistence,
and language switching without resetting currency/user count. Saved CNY draft
orders show a total of 1,200 for four users. Native payment-provider discovery
returns bank provider 23 and an available payment method in both USD and CNY;
no transaction was created for that availability check. The five billing
regression tests passed with zero failures/errors in the isolated preview.

Master admin login and existing portal SSO/inventory passed. All five production
containers remain healthy; client/template installed-module counts stay 93/86.
All nine public articles work in Chinese and English with working old links;
all 17 drafts remain private in both languages. Original dates for all 26 posts
and all 41 attachment hashes still match. Receiving bank account details still
need to be supplied; transfers are manually confirmed, not automatically settled.

Evidence is stored in the dated `bluewms-product-catalog` operational directory
and the server release directory, outside Git. The private preview is stopped.

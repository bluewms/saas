# Product catalog, bilingual website and fixed USD/CNY quotations

## Staging catalog from 2026-12-16

The store at `parallelworldsport.com/price` uses `bluewms_saas_catalog`.
The product navigation stays in place. The pricing page groups its six products
under two tabs. SaaS displays three subscriptions and On-premises displays
three licenses. Switching tabs restores the previous selection in each group.

| Selection | Contents | Checkout |
|---|---|---|
| `?plan=wms` | BlueWMS SaaS, 30 modules | Paid subscription or application for a free first month |
| `?plan=supply` | Supply Chain, including sales, purchases, stock, accounting and vendor advances | Paid subscription |
| `?plan=dts` | BlueDTS SaaS, priced by scene | Monthly or annual service order with a trial link to `https://bluedts.com/` |
| `?plan=wms-local` | BlueWMS+ On-premises | Software licenses and optional on-site days |
| `?plan=dts-local` | BlueDTS+ On-premises | Software licenses and optional on-site days |
| `?plan=wcs-local` | WCSLink On-premises | Software licenses and optional on-site days |

BlueWMS and Supply Chain use the base fee plus the number of users. BlueDTS SaaS
uses the same base fee plus the number of simulation scenes, with a minimum of
one. Four scenes cost CNY 1,200 or USD 200 monthly, CNY 12,000 or USD 2,000
annually. BlueDTS trial requests open the external website in a new tab.
Cloudflare redirects the legacy www address to the apex, preserving paths and query strings.

| On-premises item | CNY | USD |
|---|---:|---:|
| BlueWMS+ software per license | 136,000 | 28,000 |
| BlueDTS+ software per license | 136,000 | 28,000 |
| WCSLink software per license | 68,000 | 14,000 |
| On-site service per day | 3,000 | 1,000 |

The two currencies have independent fixed prices for on-premises orders.
The software price includes zero on-site days. Days apply to the whole order,
so two BlueWMS+ or BlueDTS+ licenses plus three days cost CNY 281,000 or
USD 59,000. One WCSLink license plus three days costs CNY 77,000 or
USD 17,000. Service appears on a separate order line only when days are
greater than zero.
BlueDTS and on-premises sales use ordinary service products. They require
no tenant, domain or approval. Fulfil these orders manually. A new selection
replaces the current unpaid cart.

The last note below the purchase button tells customers in China they can
order in CNY and directs customers outside China to order in USD. Currency
selection stays manual. The catalog does not restrict it by IP or address.

### Verify currency retention

On the isolated clone, start a new browser session without a cart. Select CNY
before adding the first product. Buy one BlueDTS SaaS scene for one month.
Fill a test billing address and stop at the wire transfer screen. The cart and
payment screen must both show CNY 750. Repeat with USD 125 in a fresh session.
Check a BlueDTS+ license with three days for CNY 145,000 or USD 31,000.
Repeat with WCSLink for CNY 77,000 or USD 17,000. At zero days the cart
must contain only the selected license.
No domain prompt should appear. For BlueWMS and Supply Chain, registration
must preserve the quoted pricelist when moving the cart from the public partner
to the new account. The verification script covers this callback.

### Review a BlueWMS trial

The public application is at `/saas_apps_signup/make_database_for_trial`.
Only a pending request is recorded on submission. The prefix is entered by
the applicant and the suffix is derived from the ready operator's URL template.
Pending requests do not reserve domains. Under SaaS → Free month applications
(`/odoo/bluewms-trials`), a SaaS manager checks the applicant, contact details,
workspace owner and domain. Approval rechecks availability, links the owner,
creates the draft and the one-month trial contract, then queues provisioning.
The billing period and pricelist apply after that month. Rejection leaves
the domain free. Review actions are single-use.

Contact the applicant manually. For a new portal account, direct the owner
to the password reset link on the login page after approval. No temporary
password is shared. Existing accounts keep their credentials.

### Prepare and verify the staging deployment

1. Take a paired backup. Use the 13 MuK addons from the existing BlueWMS
   mount. From `bluewms/bluesaas` revision `7e8c6f9`, mount just the exported
   `purchase_vendorbill_advance` folder under a read-only client addons root
   `/mnt/bluesaas-addons`. Append the root to the client addons path and
   recreate the client service. Do not mount a second copy of MuK.
2. In the staging master shell with the scripts directory as working directory,
   run `prepare-supply-chain.py` once. It queues creation of the clean template
   `supply_chain_template_20`. Wait for the deployment to finish. Compare the
   installed module names to `scripts/supply-chain-modules.txt`. The list covers
   142 modules including 128 standard Odoo modules. The initial deployment
   installed 23 additional dependencies. Exclude `sale_rent`, `sale_rent_stock`
   and `om_account_asset`. No reference database business data is needed.
3. On a disposable staging clone with cron, outgoing mail and queue runners
   disabled, install or update `bluewms_saas_catalog` on the master.
   For the original setup, `scripts/publish-saas-catalog.py` binds the WMS
   offer and publishes Supply Chain. The original five-product
   release used `scripts/publish-software-products.py` after the addon update.
   It reuses the merchant's `BlueDTS SaaS 基础订阅` copy, its
   billing variants, and the two earlier service products that were renamed
   by the merchant. It removes the copied WMS tenant link, sets the local
   price rules, and verifies the quotations before committing. These guards
   are specific to the staging data. For the upgrade from that release, run
   only `scripts/publish-wcs-link.py` in the master Odoo shell after the addon
   update. It adds the single license and two fixed prices, reusing the
   existing service product. Run `scripts/verify-saas-catalog.py` only on
   the clone. It simulates invoice callbacks locally, validates the review
   flow and rolls back all fixtures. Check both languages and currencies.
4. Stage the tested commit using `scripts/sync-cloud-code.sh saas HEAD`.
   With the master paused and backed up, switch to the staged revision,
   update the catalog addon on the master and execute the same publication
   script there. Restart the master and verify all six selections. Preserve
   the previous revision and paired backup for rollback. For a later domain
   change, review outstanding applications and update the operator and
   deployment checks before moving the store.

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
`https://bluedts.com/`. Do not load-test that rate-limited test website.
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

## SaaS quotation model

| Billing | USD base | USD per user or scene | CNY base | CNY per user or scene |
|---|---:|---:|---:|---:|
| Monthly | 100 | 25 | 600 | 150 |
| Annual | 1,000 | 250 | 6,000 | 1,500 |

One user costs USD 125 or CNY 750 monthly. Four users cost USD 200 or CNY 1,200
monthly; their annual total is USD 2,000 or CNY 12,000. Annual pricing retains the
previous ten-month equivalent. Only BlueWMS offers a free first month, subject to approval.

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
and amounts. The trial form validates the selected website pricelist and stores it with
the pending application. Approval keeps that selection.
Trial contracts use that pricelist and currency. Paid-invoice contracts explicitly
retain the invoice currency and originating order pricelist, preventing CNY
amounts being interpreted as USD. Incomplete base/user combinations and mixed
billing periods are rejected before payment and provisioning.

The bank-transfer provider supports both currencies, with manual receipt
verification. Its instructions request confirmation of the actual bank account
with sales. No receiving account is invented, and no real payment is simulated.

## Original single-package rollout

The instructions below document the original website setup. The single-package
pricing script is for initial setup only. Use the staging catalog procedure
above once Supply Chain is available.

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

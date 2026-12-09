# BlueWMS software and SaaS website

## Scope

`bluewms_saas_website` installs on the Odoo 20 SaaS **master only**. It supplies a
Chinese product homepage, software capabilities, SaaS introduction, pricing,
contact page, shared header/footer, and native blog styling. Navigation is home,
software, SaaS, pricing, blog and contact. Rental, repair, service, forum and course
menus are excluded. Blog content remains the original historical archive.

The SaaS products remain USD 100/user/month or USD 1,000/user/year, with zero module
surcharge and the existing first-month trial. Pricing reuses `saas_apps` and
`saas_apps_signup` business handlers. Bank transfer remains manually confirmed;
no bank account is invented and no payment or automatic debit is simulated.

## Deployment

1. Back up `saas_master` with `pg_dump -Fc` and its corresponding filestore while
   the master is stopped. Check the dump with `pg_restore -l`. Retain both files.
2. Restore into an isolated preview database and a matching filestore. Disable
   cron/queue processing there (`--load=web --max-cron-threads=0`, queue channels
   `root:0`) and expose preview only on loopback through an SSH tunnel.
3. Install the addon and import the legacy archive in preview. Validate desktop
   and mobile layouts, article/media URLs, draft privacy, dates, calculator and
   checkout/signup entry points.
4. Commit and push code, then use `scripts/sync-cloud-code.sh saas HEAD --activate`
   with the existing pinned SSH config. See `cloud-code-sync.md` for source binds.
5. Stop the production master, install the addon using the existing master
   compose configuration and `--database=saas_master --init=bluewms_saas_website
   --without-demo --no-http --stop-after-init --max-cron-threads=0 --load=web`.
   Do not install this marketing addon into tenant/template databases.
6. Import the same validated legacy archive with the one-off master Odoo shell,
   then restart the master to clear website/template/asset caches. Run public QA.

The install hook deliberately binds existing home/contact page records, replacing
those pages' view pointers. It does not delete their old views or other pages.
Uninstall alone is not a full rollback: restore the paired database and filestore
backup plus the recorded pre-release code revision, then restart master. Website
company/menu/page settings are database state and must be restored together.

## Legacy blog migration contract

Source is the existing Odoo 16 `www.bluewms.com` database, read via PostgreSQL with
`PGOPTIONS=-c default_transaction_read_only=on`. Files are copied from the source
filestore; the old website is not modified. Do not initialize its Odoo registry
just to export: custom modules can start background hooks.

Keep exports and draft content outside Git in a private operational directory.
The importer consumes a **trusted administrator-produced** read-only mount at
`/mnt/legacy-blogs`:

- `data.json`: `blogs`, `posts`, `tags`, `relations`, `attachments`. Translated
  text may be a JSON dictionary (`zh_CN`, `en_US`); dates are UTC ISO strings.
  Post fields include original `id`, `blog_id`, `author_id`, `author_name`,
  `is_published`, `active`, `create_date`, `write_date`, `published_date`,
  `post_date`, content, cover properties and SEO fields. Preserve all drafts.
- Attachment entries include original ID, name, type, mimetype, source relation,
  public flag, checksum (SHA-1), exported relative file path and SHA-256. Files
  under `files/` must match these checksums. Do not export access tokens.
- `source-urls.json`: `blogs` and `posts` mappings from string source IDs to their
  original relative paths. Generate these with the old deployment's `slugify`
  implementation and original SEO/name values before changing IDs.
- `static-assets/static-files.json`: list of original relative static image URLs,
  exported filenames, MIME types and SHA-256. Include old `website_blog` default
  covers/content images: these paths no longer exist in Odoo 20. Files sit beside
  this manifest.

After mounting that directory read-only into a one-off master container, run
`scripts/import-legacy-blogs.py` via `odoo shell` on the explicit target database.
It upserts records through the `bluewms_legacy_blog` XML-ID namespace. Re-running
updates that archive; it is intended for migration retries, not ongoing two-way
synchronization with edits on both sites. It does not send mail.

The script remaps attachments in article HTML and cover JSON, imports legacy
static covers as attachments, and registers website-scoped 301 rewrite rules.
It preserves attachment bytes (`BinaryBytes`, `image_no_postprocess=True`),
checks hashes, and preserves the original publication state. After flushing ORM
writes, it restores and verifies **create_date, write_date and published_date**
using parameterized SQL. Odoo 20 has no stored `post_date`; the original published
and created timestamps preserve its displayed article date. Source `post_date`
is retained in the import evidence. This SQL is intentional migration-only work.

2026-12-09 archive: **26 posts = 9 published + 17 drafts**, 4 populated categories,
8 tags, 33 original attachments (7,698,032 bytes), and 8 legacy static images.
All original blog timestamps were retained. Empty-title and sample drafts remain
unpublished. The source site and its other applications are retained independently.

## Verification and evidence

Check all six public pages at desktop 1440px and mobile 390px, including mobile
navigation, no horizontal overflow, working images and no first-party JS errors.
Visually inspect package layout: the legacy calculator's `.package` CSS uses flex
and max-height 70px, so this addon explicitly resets those properties.

Check totals for 1/2 users and month/year: USD 100/200 and USD 1,000/2,000. Verify
Buy Now leads to the existing cart and free trial to the existing email validation
flow, without making a payment or sending test mail. Open all nine public posts,
check their old-path redirects, and require anonymous HTTP 404 for all 17 drafts.
Validate attachment hashes and database timestamps, plus existing client/template
module counts, before declaring the release complete.

Operational backups, exports, screenshots and machine-readable evidence are kept
outside Git under the dated `website-redesign` directory on the operator machine
and `/srv/bluewms-saas/website-redesign-20261209` on the SaaS host. No credentials or
customer article exports belong in this repository.

## Production release: 2026-12-09

Published at `https://parallelworldsport.com/` with runtime source revision
`e531f8d111e28095098b2962e58abd24aa988581` (previous runtime
`0d4e1b42808b62d8963c55f0f7373699872485bb`). A fresh paired backup is retained in
`/srv/bluewms-saas/website-redesign-20261209/production-release/` before installation.
Its PostgreSQL archive list was verified. Preview is stopped and stays private.

Public browser checks passed on all six pages at desktop/mobile widths, including
calculator totals, cart entry and free-trial signup entry. All nine published
articles and their original-path 301 redirects passed; all 17 drafts returned
anonymous 404. All 26 original created/published timestamps still matched after
public access, and all 41 original/static attachment checksums matched. Root now
returns the homepage directly; `/zh_CN/contactus` redirects to the working contact
page. Master admin login, existing portal SSO and tenant inventory also passed.
The client retains 93 installed modules and the package template retains 86.
All five production containers are healthy. No payment or signup email was sent
by these release checks. Bank transfer provider 23 remains live/published, with
manual receipt verification and the formal bank account still to be supplied.

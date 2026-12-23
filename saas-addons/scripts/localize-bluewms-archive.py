"""Add clearly labelled English overviews to the migrated Chinese archive.

Original Chinese bodies, publication state and all dates are preserved. This
administrator migration updates translations only; it does not publish drafts.
"""
from html import escape
import json

articles = {
    622: ('Modula: a storage solution for small items', 'BlueWMS+ and Modula vertical storage combine warehouse software with automated small-parts storage.', [
        ('A connected small-parts warehouse', 'The original article introduces a solution combining BlueWMS+ warehouse management with Modula vertical storage. The software connects documents, inventory, receiving and shipping with automated storage and retrieval.'),
        ('Benefits discussed in the article', 'The solution aims to reduce manual storage and retrieval work, use vertical space more effectively, improve visibility into inventory and operations, and adapt to different warehouse requirements. The software and cabinet integration are configured for the project.'),
    ]),
    624: ('WCS Link: warehouse automation execution and connectivity', 'A graphical integration platform connecting warehouse automation, business systems and APIs.', [
        ('Graphical workflows', 'WCS Link uses Node-RED to organize automation workflows through connected nodes. The article describes an event-driven approach to linking hardware, systems, services and APIs, with data processing and transformation along the way.'),
        ('Industrial and business connections', 'The original product introduction discusses Modbus, OPC and MQTT connectivity alongside HTTP and other interfaces for ERP and automation integrations. Protocol support and equipment compatibility are confirmed for each project.'),
        ('Deployment, data and monitoring', 'The article describes local or remote deployment, plugin extension, centralized MySQL data, and tools for monitoring flows, node status and important events. These support integration troubleshooting and warehouse execution visibility.'),
    ]),
    626: ('Pallet AGVs for a multi-floor warehouse', 'A manufacturing project connecting raw-material storage, production and finished goods across three floors.', [
        ('Project context', 'The archived project describes a Ningbo manufacturer with approximately 15,000 square metres across three floors: raw materials on the first floor, production on the second and finished goods on the third. The planned layout covered about 5,000 floor storage positions.'),
        ('Connected material handling', 'BlueWMS+ was used to connect material planning, barcode operations, inventory and warehouse control. Six pallet AGVs worked with two lifts and two empty-pallet recovery units to move materials between floors and connect with production lines.'),
        ('Software and equipment together', 'The project illustrates how warehouse documents and inventory information can coordinate with physical transport. The article discusses the benefits of connecting receiving, material supply, transfers and finished-goods handling through an integrated project solution.'),
    ]),
    627: ('Introducing BlueWMS+', 'Warehouse software that connects equipment suppliers, integration partners and industry-specific requirements.', [
        ('The meaning of the plus', 'This historical article introduced the BlueWMS+ name with the BlueWMS 19.0 generation. The plus represented enhanced software capabilities and a partnership approach to automated logistics.'),
        ('Software capabilities and an ecosystem', 'The original introduction discussed warehouse management, barcode and RFID scenarios, material planning, putaway and WCS integration, with room for related business modules. It also emphasized developing scenario-specific warehouse software for equipment suppliers and integration partners.'),
        ('Today: development and delivery with partners', 'The current BlueWMS+ product builds on that partnership direction: custom warehouse software, systems integration and on-site deployment support for automation integrators, equipment suppliers and solution partners. Five AI customization domains help turn business expertise into reusable rules. See the current product page for the present scope.'),
    ]),
    630: ('The 2023 Open Source Conference and OCC community', 'An archived account of Odoo and the Odoo China Community at the China Open Source Conference.', [
        ('Community participation', 'This archived article records Odoo and OCC, the Odoo China Community, participating in the 2023 China Open Source Conference. It reflects the exchange of ideas around open-source enterprise software and its application in business.'),
        ('An open approach to enterprise software', 'The article connects community collaboration with practical software adoption. The original Chinese text and event images remain available in the historical article.'),
    ]),
    633: ('An AS/RS solution for long and heavy materials', 'Connecting warehouse software and automated storage equipment for long-material handling.', [
        ('The storage challenge', 'The original case discusses the handling of long, heavy materials such as steel bars in the new-energy manufacturing supply chain. Manual handling and floor storage can consume space and increase the physical effort required on site.'),
        ('Software and automated storage', 'The project combined WMS+/WCS integration with two double-mast stacker cranes developed for bar-material storage and retrieval. The archived article reports a storage capacity approaching 4,000 tonnes and describes moving materials between storage racks, aisle conveyors and adjacent equipment.'),
        ('A project-specific solution', 'The case illustrates how software, storage equipment and process design work together. Its layout, capacity and equipment configuration describe that historical project and are not a default specification of every BlueWMS installation.'),
    ]),
    635: ('BlueWMS integration API guide', 'An archived guide to authenticating and exchanging records through Odoo external APIs.', [
        ('About this technical archive', 'The original article documents the Odoo-style external API used by the BlueWMS version of its time. It covers connecting to a database, authenticating, inspecting models and exchanging business records.'),
        ('Operations covered', 'Topics include calling the common and object endpoints, searching and counting records, reading field metadata, reading records, creating and updating records, and deleting records where permissions allow. Examples use model names, domains, fields and record identifiers.'),
        ('Using the guide today', 'API endpoints, models, fields, permissions and authentication vary by deployed version. Use the complete original Chinese guide for its historical examples, and confirm the interface contract for your current project before implementation. Current BlueWMS also provides dedicated ERP mapping and event integration modules.'),
    ]),
    636: ('MES, ERP, SCM, WMS and other enterprise systems explained', 'How ten major enterprise systems contribute to connected manufacturing and logistics.', [
        ('Planning, execution and warehouse operations', 'ERP coordinates enterprise resources and business information. MES manages production execution and shop-floor information. SCM coordinates the wider supply chain. WMS manages warehouse stock and workflows. APS supports advanced production planning and scheduling.'),
        ('Equipment, products and quality', 'SCADA collects and supervises equipment and process data. PLM manages product information across its lifecycle. QMS supports quality processes and records. CRM organizes customer relationships and interactions. EAM manages physical enterprise assets and maintenance information.'),
        ('How the systems connect', 'ERP provides a business backbone; MES links planning with production; WMS connects inventory and logistics; SCM coordinates supply-chain activity. APS depends on resource and execution information. SCADA provides process data, while PLM, QMS, CRM and EAM contribute product, quality, customer and asset context.'),
        ('Choosing integration boundaries', 'These systems complement rather than simply replace each other. Clear ownership of orders, inventory, equipment states, product definitions and quality records helps projects establish useful interfaces and avoid conflicting sources of information. The complete original article provides the detailed Chinese explanations.'),
    ]),
    638: ('Modula vertical storage for dense small-parts storage', 'An electronics-manufacturing case combining WMS integration with Modula storage cabinets.', [
        ('Customer and challenge', 'The archived case describes Ningbo SUPU Electronics and its need to store and manage small parts more efficiently while reducing the warehouse footprint.'),
        ('Project configuration', 'The project used WMS integration with two externally installed Modula MX50D storage cabinets. The original article reports cabinets approximately 17.1 metres high with 155 levels and describes managing storage positions through the WMS connection.'),
        ('Reported outcomes', 'The article discusses more effective vertical-space use, faster storage and retrieval, and improved inventory tracking. These are statements about the historical case; equipment dimensions, capacity and integration are project-specific.'),
    ]),
}
checks = []
for source_id, (title, teaser, sections) in articles.items():
    post = env.ref('bluewms_legacy_blog.post_' + str(source_id), raise_if_not_found=False)
    if not post:
        continue
    original = {field: post.with_context(lang='zh_CN')[field] for field in ['name', 'subtitle', 'content', 'teaser_manual']}
    env.cr.execute('SELECT create_date,write_date,published_date,is_published FROM blog_post WHERE id=%s', (post.id,))
    dates = env.cr.fetchone()
    canonical = '/zh_CN' + post.with_context(lang='zh_CN').website_url
    body = '<div class="o_blue_site_archive_overview"><p><em>English overview of the original archived Chinese article. The original publication date is retained.</em></p>'
    for heading, paragraph in sections:
        body += '<h2>' + escape(heading) + '</h2><p>' + escape(paragraph) + '</p>'
    body += '<p><a href="' + escape(canonical, quote=True) + '">Read the complete original Chinese article and view its images and attachments →</a></p>'
    if source_id == 627:
        body += '<p><a href="/en/bluewms-plus">Explore the current BlueWMS+ partner product →</a></p>'
    body += '</div>'
    post.with_context(lang='en_US').write({'name': title, 'subtitle': teaser, 'teaser_manual': teaser, 'website_meta_title': title, 'website_meta_description': teaser})
    post.with_context(lang='zh_CN').write({key: value for key, value in original.items() if key != 'content'})
    env.flush_all()
    # These deliberately separate archive bodies do not share an HTML structure.
    # Parameterized migration SQL preserves the complete Chinese document while
    # storing a clearly labelled English overview, without ORM term realignment.
    env.cr.execute("UPDATE blog_post SET content=jsonb_set(jsonb_set(COALESCE(content, '{}'::jsonb), '{en_US}', %s::jsonb), '{zh_CN}', %s::jsonb) WHERE id=%s", (json.dumps(body), json.dumps(str(original['content'])), post.id))
    post.invalidate_recordset(['content'], flush=False)
    env.cr.execute('UPDATE blog_post SET create_date=%s,write_date=%s,published_date=%s WHERE id=%s', (*dates[:3], post.id))
    post.invalidate_recordset(['create_date', 'write_date', 'published_date'], flush=False)
    assert post.with_context(lang='zh_CN').content == original['content']
    assert 'English overview' in post.with_context(lang='en_US').content
    assert post.is_published == dates[3]
    checks.append(source_id)
for source_id, english in [(32, 'Products'), (33, 'Project cases'), (34, 'Technical guides'), (35, 'Events')]:
    blog = env.ref('bluewms_legacy_blog.blog_' + str(source_id), raise_if_not_found=False)
    if blog:
        chinese = blog.with_context(lang='zh_CN').name
        blog.with_context(lang='en_US').name = english
        blog.with_context(lang='zh_CN').name = chinese
# Dedicated administrator migration; commit only after all archive checks pass.
env.cr.commit()
print('ARCHIVE_LOCALIZED=' + json.dumps({'articles': checks, 'english_overviews': True, 'chinese_originals_preserved': True, 'dates_preserved': True}))

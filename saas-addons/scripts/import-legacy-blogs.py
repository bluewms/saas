# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
"""Run in the target Odoo shell with /mnt/legacy-blogs mounted read-only."""
import hashlib
import html
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from odoo.tools.binary import BinaryBytes

root=Path('/mnt/legacy-blogs')
data=json.loads((root/'data.json').read_text())
website=env['website'].search([('company_id','=',env.company.id)],order='id',limit=1)
website.ensure_one()
namespace='bluewms_legacy_blog'
translations=['en_US','zh_CN']

def text(value):
    if isinstance(value,dict):return value.get('zh_CN') or value.get('en_US') or next(iter(value.values()),'')
    return value or ''

def upsert(model,kind,source_id,values):
    name=f'{kind}_{source_id}'
    record=env.ref(namespace+'.'+name,raise_if_not_found=False)
    if record:
        assert record._name==model
        record.with_context(image_no_postprocess=True).write(values)
    else:
        record=env[model].with_context(image_no_postprocess=True).create(values)
        env['ir.model.data'].create({'module':namespace,'name':name,'model':model,'res_id':record.id,'noupdate':True})
    return record

def translate(record,source,fields):
    for language in translations:
        values={field:source[field][language] for field in fields if isinstance(source.get(field),dict) and source[field].get(language)}
        if values:record.with_context(lang=language).write(values)

blogs={}
for source in data['blogs']:
    values={key:text(source.get(key)) for key in ['name','subtitle','content','website_meta_title','website_meta_description','website_meta_keywords'] if key in env['blog.blog']._fields}
    values.update(website_id=website.id,active=source.get('active',True))
    blog=upsert('blog.blog','blog',source['id'],values)
    translate(blog,source,['name','subtitle','content','website_meta_title','website_meta_description','website_meta_keywords'])
    blogs[source['id']]=blog

tags={}
for source in data['tags']:
    tag=upsert('blog.tag','tag',source['id'],{'name':text(source['name'])})
    translate(tag,source,['name'])
    tags[source['id']]=tag

posts={}
for source in data['posts']:
    author=None
    if source.get('author_id'):
        author=upsert('res.partner','author',source['author_id'],{'name':source.get('author_name') or 'BlueWMS','type':'contact'})
    values={key:text(source.get(key)) for key in ['name','subtitle','content','teaser_manual','website_meta_title','website_meta_description','website_meta_keywords'] if key in env['blog.post']._fields}
    values.update(blog_id=blogs[source['blog_id']].id,is_published=False,active=source.get('active',True))
    if author:values['author_id']=author.id
    post=upsert('blog.post','post',source['id'],values)
    translate(post,source,['name','subtitle','content','website_meta_title','website_meta_description','website_meta_keywords'])
    posts[source['id']]=post

referenced_public=set()
for source in data['posts']:
    if source['is_published']:
        body=json.dumps([source.get('content'),source.get('cover_properties')],ensure_ascii=False)
        referenced_public.update(int(i) for i in re.findall(r'/web/(?:image|content)/(?:ir\.attachment/)?(\d+)',body))
attachments={}
for source in data['attachments']:
    res_model=source['res_model']
    target=posts.get(source['res_id']) if res_model=='blog.post' else blogs.get(source['res_id']) if res_model=='blog.blog' else None
    values={'name':source['name'],'mimetype':source['mimetype'],'type':source['type'],'public':bool(source['public'] or source['id'] in referenced_public)}
    if target:values.update(res_model=target._name,res_id=target.id)
    if source.get('export_file'):
        payload=(root/source['export_file']).read_bytes()
        assert hashlib.sha256(payload).hexdigest()==source['sha256']
        values['raw']=BinaryBytes(payload,filename=source['name'])
    elif source['type']=='url':values['url']=source['url']
    else:raise ValueError('Attachment has no exported content: '+str(source['id']))
    attachment=upsert('ir.attachment','attachment',source['id'],values)
    # Binary input is preserved exactly, including historical cover and PDF files.
    if source.get('export_file'):assert attachment.checksum==source['checksum'],source['id']
    attachments[source['id']]=attachment

static_assets={}
for source in json.loads((root/'static-assets/static-files.json').read_text()):
    payload=(root/'static-assets'/source['file']).read_bytes()
    assert hashlib.sha256(payload).hexdigest()==source['sha256']
    key=hashlib.sha1(source['url'].encode()).hexdigest()
    attachment=upsert('ir.attachment','static',key,{
        'name':Path(source['url']).name,'mimetype':source['mimetype'],
        'type':'binary','public':True,'raw':BinaryBytes(payload,filename=Path(source['url']).name),
    })
    assert attachment.checksum==hashlib.sha1(payload).hexdigest()
    static_assets[source['url']]='/web/image/'+str(attachment.id)

pattern=re.compile(r'(?:https?://www\.bluewms\.com)?(/web/(?:image|content)/(?:ir\.attachment/)?)(\d+)')
def rewrite(value):
    def replace(match):
        old=int(match.group(2))
        return match.group(1)+str(attachments[old].id) if old in attachments else match.group(0)
    value=pattern.sub(replace,value or '')
    for old,new in static_assets.items():
        value=value.replace('https://www.bluewms.com'+old,new).replace('http://www.bluewms.com'+old,new).replace(old,new)
    return value

for source in data['blogs']:
    if source.get('cover_properties'):
        blogs[source['id']].cover_properties=rewrite(source['cover_properties'])
for source in data['posts']:
    post=posts[source['id']]
    for language in translations:
        value=source.get('content')
        if isinstance(value,dict) and value.get(language):post.with_context(lang=language).content=rewrite(value[language])
    if source.get('cover_properties'):post.cover_properties=rewrite(source['cover_properties'])
    post.tag_ids=[(6,0,[tags[link['blog_tag_id']].id for link in data['relations'].get('blog_post_blog_tag_rel',[]) if link['blog_post_id']==source['id']])]
    post.write({'is_published':source['is_published'],'published_date':datetime.fromisoformat(source['published_date']) if source.get('published_date') else False})

for blog in env['blog.blog'].search([('website_id','in',[False,website.id])]):
    if not env['blog.post'].with_context(active_test=False).search_count([('blog_id','=',blog.id)]):blog.active=False

source_urls=json.loads((root/'source-urls.json').read_text())
redirect_count=0
for kind,records in [('blogs',blogs),('posts',posts)]:
    for source_id,record in records.items():
        old=source_urls[kind][str(source_id)]
        new=record.with_context(lang='zh_CN').website_url
        if old==new:continue
        rule=env['website.rewrite'].search([('website_id','=',website.id),('url_from','=',old)],limit=1)
        values={'name':'Legacy BlueWMS blog '+str(source_id),'url_from':old,'url_to':new,'redirect_type':'301','website_id':website.id,'active':True}
        if rule:rule.write(values)
        else:env['website.rewrite'].create(values)
        redirect_count+=1

env.flush_all()
# Restore original audit/display dates only after all content and publication writes.
for source in data['posts']:
    post=posts[source['id']]
    env.cr.execute('UPDATE blog_post SET create_date=%s,write_date=%s,published_date=%s WHERE id=%s',(source['create_date'],source['write_date'],source.get('published_date'),post.id))
    post.invalidate_recordset(['create_date','write_date','published_date'], flush=False)
for source in data['blogs']:
    env.cr.execute('UPDATE blog_blog SET create_date=%s,write_date=%s WHERE id=%s',(source['create_date'],source['write_date'],blogs[source['id']].id))

checks=[]
for source in data['posts']:
    post=posts[source['id']]
    env.cr.execute('SELECT create_date,write_date,published_date,is_published FROM blog_post WHERE id=%s',(post.id,))
    row=env.cr.fetchone()
    original=[datetime.fromisoformat(source[k]) if source.get(k) else None for k in ['create_date','write_date','published_date']]
    assert list(row[:3])==original,(source['id'],row,original)
    assert row[3]==source['is_published']
    checks.append({'source_id':source['id'],'target_id':post.id,'title':text(source['name']),'url':post.with_context(lang='zh_CN').website_url,'published':source['is_published'],'published_date':source.get('published_date'),'post_date':source['post_date']})
env.cr.commit()
print('BLOGS_IMPORTED='+json.dumps({'database':env.cr.dbname,'posts':len(posts),'published':sum(p['is_published'] for p in data['posts']),'drafts':sum(not p['is_published'] for p in data['posts']),'blogs':len(blogs),'attachments':len(attachments),'legacy_static_assets':len(static_assets),'timestamps_preserved':True,'redirects':redirect_count,'records':checks},ensure_ascii=False))

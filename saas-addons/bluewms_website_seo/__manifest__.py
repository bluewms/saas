{
    'name': 'BlueWMS public website discovery',
    'version': '20.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'BlueWMS',
    'depends': ['bluewms_saas_catalog', 'website_blog'],
    'data': ['views/seo_templates.xml'],
    'assets': {'web.assets_frontend': ['bluewms_website_seo/static/src/answers.scss']},
    'installable': True,
}

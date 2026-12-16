"""Run once in the master Odoo shell, from a directory containing the verified list."""
from pathlib import Path

names = Path('supply-chain-modules.txt').read_text().splitlines()
assert len(names) == len(set(names)) == 142
assert not {'sale_rent', 'sale_rent_stock', 'om_account_asset'}.intersection(names)
assert 'purchase_vendorbill_advance' in names and len([x for x in names if x.startswith('muk_')]) == 13
operator = env['saas.operator'].search([('type', '=', 'remote'), ('name', '=', 'saas-staging Remote Client')])
operator.ensure_one()
key = 'bluewms_sales_settings.supply_chain'
db = 'supply_chain_template_20'
assert not env.ref(key, raise_if_not_found=False)
assert not env['saas.template.operator'].search_count([('operator_db_name', '=', db)])
assert not env['saas.db'].with_context(active_test=False).search_count([('name', '=', db)])
modules = env['saas.module'].search([('name', 'in', names)])
missing = sorted(set(names) - set(modules.mapped('name')))
if missing:
    modules |= env['saas.module'].create([{'name': name} for name in missing])
template = env['saas.template'].create({
    'name': 'Supply Chain', 'template_demo': False, 'is_package': False,
    'template_module_ids': [(6, 0, modules.ids)],
})
env['ir.model.data']._update_xmlids([dict(xml_id=key, record=template, noupdate=True)])
deployment = env['saas.template.operator'].create({
    'operator_id': operator.id, 'operator_db_name': db, 'template_id': template.id,
})
assert not deployment.operator_db_id
deployment._prepare_template()
env.cr.commit()
print('QUEUED', template.id, deployment.id, db, len(modules))

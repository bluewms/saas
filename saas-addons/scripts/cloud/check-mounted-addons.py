#!/usr/bin/env python3
"""Read-only addon discovery inside the tenant container; no registry or DB writes."""
import importlib.util
import json
from pathlib import Path

import odoo.init  # noqa: F401 - initialize the same runtime as the Odoo CLI
from odoo.modules import module
from odoo.tools import config


config.parse_config([], setup_logging=False)
module.initialize_sys_path()
root = Path('/mnt/bluewms-addons')
addons = sorted(path.parent.name for path in root.glob('*/__manifest__.py'))
assert addons, 'No BlueWMS addons found'
visited = set()
missing = []
external_missing = []


def visit(name):
    if name in visited:
        return
    visited.add(name)
    manifest = module.Manifest.for_addon(name)
    if manifest is None:
        missing.append(name)
        return
    for dependency in manifest.get('depends', []):
        visit(dependency)
    for package in manifest.get('external_dependencies', {}).get('python', []):
        try:
            found = importlib.util.find_spec(package)
        except (ImportError, ModuleNotFoundError):
            found = None
        if found is None:
            external_missing.append({'addon': name, 'python': package})


for addon in addons:
    resolved = module.get_module_path(addon)
    assert resolved and Path(resolved) == root / addon, (addon, resolved)
    visit(addon)

result = {
    'addon_count': len(addons),
    'addons': addons,
    'dependency_closure_count': len(visited),
    'missing_addons': missing,
    'missing_python_dependencies': external_missing,
    'database_installation_tested': False,
}
print(json.dumps(result, indent=2))
assert not missing and not external_missing, 'Dependencies are incomplete'

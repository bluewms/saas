# License MIT (https://opensource.org/licenses/MIT).
from unittest.mock import patch

from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase


class TestTenantLanguages(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tenant_admin = cls.env['res.users'].create({
            'name': 'Language administrator',
            'login': 'access_apps_language_admin',
            'group_ids': [Command.set(cls.env.ref('base.group_system').ids)],
        })
        cls.chinese = cls.env['res.lang'].with_context(active_test=False).search([('code', '=', 'zh_CN')])

    def test_language_loading_does_not_grant_app_management(self):
        wizard = self.env['base.language.install'].with_user(self.tenant_admin).create({
            'lang_ids': [Command.set(self.chinese.ids)],
        })
        module_class = type(self.env['ir.module.module'])
        calls = []

        def update_translations(modules, languages, overwrite):
            calls.append((modules.env.su, languages))

        with patch.object(module_class, '_update_translations', update_translations), \
                patch.object(module_class, '_load_non_installed_modules_manifest_terms'):
            action = wizard.lang_install()
        self.assertEqual(calls, [(True, ['zh_CN'])])
        self.assertEqual(action['res_id'], wizard.id)
        self.assertFalse(self.tenant_admin.has_group('access_apps.group_allow_apps'))
        with self.assertRaises(AccessError):
            self.env.ref('base.module_base').with_user(self.tenant_admin).button_install()
        wizard.switch_lang()
        self.assertEqual(self.tenant_admin.lang, 'zh_CN')

    def test_other_languages_require_platform_admin(self):
        french = self.env['res.lang'].with_context(active_test=False).search([('code', '=', 'fr_FR')])
        wizard = self.env['base.language.install'].with_user(self.tenant_admin).create({
            'lang_ids': [Command.set(french.ids)],
        })
        with self.assertRaises(AccessError):
            wizard.lang_install()

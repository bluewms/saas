# License MIT (https://opensource.org/licenses/MIT).
from odoo import models
from odoo.exceptions import AccessError


class BaseLanguageInstall(models.TransientModel):
    _inherit = 'base.language.install'

    def lang_install(self):
        self.ensure_one()
        if self.env.su or self.env.user.has_group('access_apps.group_allow_apps'):
            return super().lang_install()

        self.check_access('write')
        if not self.env.user.has_group('base.group_system'):
            raise AccessError(self.env._('Only administrators can load interface languages.'))
        if not self.lang_ids or set(self.lang_ids.mapped('code')) - {'en_US', 'zh_CN'}:
            raise AccessError(self.env._('Contact the platform administrator to load another language.'))

        # Loading shipped translations writes module metadata. Elevate only this
        # validated wizard, without granting the tenant permission to manage apps.
        return super(BaseLanguageInstall, self.sudo()).lang_install()

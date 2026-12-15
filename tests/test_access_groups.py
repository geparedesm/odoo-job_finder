"""The app is granted per user: being an internal user is not enough."""

import unittest

try:
    from odoo.exceptions import AccessError
    from odoo.tests import TransactionCase, new_test_user, tagged
except ImportError:
    raise unittest.SkipTest("needs a running Odoo (--test-enable)") from None

GROUP = "job_finder.group_job_finder_user"
MODELS = ["job.profile", "job_finder.application", "job_finder.technology", "job_finder.project"]


@tagged("post_install", "-at_install")
class TestAccessGroups(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.internal = new_test_user(cls.env, login="jf_internal_only", groups="base.group_user")
        cls.member = new_test_user(cls.env, login="jf_member", groups=GROUP)
        cls.settings_admin = new_test_user(cls.env, login="jf_settings_admin", groups="base.group_system")
        cls.root_menu = cls.env.ref("job_finder.menu_root")

    def _visible(self, user):
        return self.root_menu.id in self.env["ir.ui.menu"].with_user(user)._visible_menu_ids()

    def test_internal_user_without_group_has_no_access(self):
        for model in MODELS:
            with self.subTest(model=model), self.assertRaises(AccessError):
                self.env[model].with_user(self.internal).check_access("read")
        self.assertFalse(self._visible(self.internal))

    def test_member_has_access(self):
        for model in MODELS:
            with self.subTest(model=model):
                self.env[model].with_user(self.member).check_access("read")
        self.assertTrue(self._visible(self.member))

    def test_settings_administrators_and_admin_keep_access(self):
        self.assertTrue(self.settings_admin.has_group(GROUP))
        self.assertTrue(self.env.ref("base.user_admin").has_group(GROUP))
        self.assertTrue(self._visible(self.settings_admin))

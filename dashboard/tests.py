"""Smoke tests for the owner dashboard pages (rendering + access control).

Creates a staff user and verifies every dashboard page renders with the
clean professional theme; also verifies anonymous visitors are sent to
the Django admin login.
"""
from unittest import mock

from django.contrib.auth.models import User
from test_common import SmokeTestCase


class DashboardAccessTests(SmokeTestCase):
    def test_anonymous_is_sent_to_admin_login(self):
        resp = self.client.get("/dashboard/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/admin/", resp["Location"])


class DashboardPageTests(SmokeTestCase):
    @classmethod
    def setUpTestData(cls):
        # NOTE: the ensure_superuser post_migrate signal already created a
        # "fuad" superuser in the test database, so use a dedicated name.
        cls.staff = User.objects.create_user(
            username="dashboard-tester", password="test-pass-123",
            is_staff=True, is_superuser=True,
        )

    def setUp(self):
        super().setUp()
        self.client.force_login(self.staff)

    def test_overview_renders(self):
        resp = self.client.get("/dashboard/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Owner Dashboard")
        self.assertContains(resp, "Quick actions")
        self.assertContains(resp, "Recent messages")
        self.assertNotContains(resp, "\U0001f525")  # no emoji chrome

    def test_profile_form_renders(self):
        resp = self.client.get("/dashboard/profile/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "My Profile")

    def test_github_projects_renders(self):
        with mock.patch("dashboard.views.get_github_repos", return_value=[]):
            resp = self.client.get("/dashboard/github/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Sync now")

    def test_section_list_and_form_render(self):
        resp = self.client.get("/dashboard/c/education/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Add new")

        resp = self.client.get("/dashboard/c/education/add/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Save")

    def test_messages_renders(self):
        resp = self.client.get("/dashboard/messages/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Contact messages")

    def test_svg_icons_render(self):
        resp = self.client.get("/dashboard/")
        # The coherent SVG icon set replaces the old emoji icons.
        self.assertContains(resp, "<svg")
        self.assertContains(resp, "viewBox=\"0 0 24 24\"")


class DatabaseUpdateTests(SmokeTestCase):
    """The manual database update page (/dashboard/database/)."""

    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="db-tester", password="test-pass-123",
            is_staff=True, is_superuser=True,
        )

    def setUp(self):
        super().setUp()
        self.client.force_login(self.staff)

    def test_page_renders_with_sidebar_link(self):
        resp = self.client.get("/dashboard/database/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Run update now")
        self.assertContains(resp, "Update history")

        # The sidebar advertises the page from the Overview screen too.
        resp = self.client.get("/dashboard/")
        self.assertContains(resp, "/dashboard/database/")

    def test_run_records_history_and_flash(self):
        resp = self.client.post(
            "/dashboard/database/", {"action": "run"}, follow=True
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "already up to date")  # test DB fully migrated

        from dashboard.models import DBUpdateLog
        log = DBUpdateLog.objects.get()
        self.assertTrue(log.success)
        self.assertEqual(log.applied_count, 0)

    def test_non_staff_cannot_reach_page(self):
        self.client.logout()
        resp = self.client.get("/dashboard/database/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/admin/", resp["Location"])

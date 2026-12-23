"""Smoke tests for the public pages, CV generation/caching and stats API.

These are intentionally light-weight: no network calls (every external
API is patched), no Cloudinary, plain SQLite. They exist so refactors
and performance work can be verified to preserve 100% of the features.
"""
from unittest import mock

from test_common import SmokeTestCase


class HomeViewTests(SmokeTestCase):
    def test_home_renders(self):
        with mock.patch("home.views.get_github_user", return_value=None):
            resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "fuadFolio")

    def test_home_uses_github_avatar_when_no_profile(self):
        with mock.patch(
            "home.views.get_github_user",
            return_value={"avatar_url": "https://example.com/a.png"},
        ):
            resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "https://example.com/a.png")

    def test_home_page_cache_marks_hit(self):
        with mock.patch("home.views.get_github_user", return_value=None):
            first = self.client.get("/")
            self.assertEqual(first.get("X-Page-Cache"), "MISS")
            second = self.client.get("/")
            self.assertEqual(second.get("X-Page-Cache"), "HIT")
            self.assertEqual(first.content, second.content)


class CVDownloadTests(SmokeTestCase):
    def test_cv_downloads_as_pdf(self):
        resp = self.client.get("/cv/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "application/pdf")
        self.assertTrue(resp.content.startswith(b"%PDF"))
        self.assertIn("attachment", resp["Content-Disposition"])

    def test_cv_is_cached_and_invalidated(self):
        import io

        from home.signals import bump_cv_cache

        first = self.client.get("/cv/")
        self.assertEqual(first.status_code, 200)

        with mock.patch("home.views.build_cv_pdf") as patched:
            patched.return_value = (io.BytesIO(b"%PDF-mock-render"), "Mock-CV.pdf")
            # Same cache version -> served from cache, no re-render.
            second = self.client.get("/cv/")
            self.assertEqual(second.content, first.content)
            patched.assert_not_called()

            # Content change (signal bumps version) -> re-render happens.
            bump_cv_cache()
            third = self.client.get("/cv/")
            patched.assert_called_once()
            self.assertEqual(third.content, b"%PDF-mock-render")


class GithubStatsTests(SmokeTestCase):
    def test_stats_shape(self):
        with mock.patch(
            "home.views.get_github_user",
            return_value={"followers": 10, "following": 5, "avatar_url": "u"},
        ), mock.patch(
            "home.views.get_github_repos",
            return_value=[
                {"stars": 3, "forks": 1},
                {"stars": 2, "forks": 0},
            ],
        ):
            resp = self.client.get("/github-stats/")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["public_repos"], 2)
        self.assertEqual(data["stars"], 5)
        self.assertEqual(data["forks"], 1)
        self.assertEqual(data["followers"], 10)
        self.assertTrue(data["ok"])
        self.assertEqual(resp["Cache-Control"], "public, max-age=300")

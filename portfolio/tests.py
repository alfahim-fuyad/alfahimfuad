from unittest import mock

from test_common import SmokeTestCase


class PortfolioPageTests(SmokeTestCase):
    def test_portfolio_renders_without_github(self):
        with mock.patch("portfolio.views.get_github_repos", return_value=[]):
            resp = self.client.get("/portfolio/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "projectGrid")

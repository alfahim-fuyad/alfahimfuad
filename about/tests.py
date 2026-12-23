from test_common import SmokeTestCase


class AboutPageTests(SmokeTestCase):
    def test_about_renders_with_education_cards(self):
        resp = self.client.get("/about/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Education Journey")
        self.assertContains(resp, "East West University")

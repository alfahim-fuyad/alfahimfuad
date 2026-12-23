from test_common import SmokeTestCase

from .models import ContactMessage


class ContactPageTests(SmokeTestCase):
    def test_contact_renders_form(self):
        resp = self.client.get("/contact/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "<form")

    def test_valid_post_saves_message_and_redirects(self):
        resp = self.client.post("/contact/", {
            "name": "Test Person",
            "email": "test@example.com",
            "message": "Hello from the test suite.",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_post_rerenders_with_errors(self):
        resp = self.client.post("/contact/", {"name": "", "email": "bad", "message": ""})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

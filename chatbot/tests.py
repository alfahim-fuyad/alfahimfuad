"""Smoke tests for the chatbot API endpoint.

No external LLM is called: the no-key path returns the friendly
"not configured" reply, which is exactly what a fresh deploy sees.
The provider failover logic itself is covered by
scripts/test_chatbot_failover.py (mocked HTTP, run outside Django).
"""
import json

from test_common import SmokeTestCase


class ChatbotApiTests(SmokeTestCase):
    def _post(self, payload=None, raw=None):
        body = raw if raw is not None else json.dumps(payload or {})
        return self.client.post(
            "/chatbot/chat/", data=body, content_type="application/json"
        )

    def test_requires_post(self):
        resp = self.client.get("/chatbot/chat/")
        self.assertEqual(resp.status_code, 405)

    def test_invalid_json_is_400(self):
        resp = self._post(raw="{not-json")
        self.assertEqual(resp.status_code, 400)

    def test_empty_message_is_400(self):
        resp = self._post({"message": "   "})
        self.assertEqual(resp.status_code, 400)

    def test_too_long_message_is_400(self):
        resp = self._post({"message": "x" * 2001})
        self.assertEqual(resp.status_code, 400)

    def test_no_keys_returns_friendly_reply(self):
        resp = self._post({"message": "hi", "history": []})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["provider"], "none-configured")
        self.assertIn("fuadBot", data["reply"])
        self.assertEqual(data["failed"], [])

    def test_history_is_normalised(self):
        payload = {
            "message": "hi",
            "history": [
                {"role": "user", "content": "earlier question"},
                {"role": "bogus", "content": "dropped"},
                "not-a-dict",
                {"role": "assistant", "content": "earlier answer"},
            ],
        }
        resp = self._post(payload)
        self.assertEqual(resp.status_code, 200)

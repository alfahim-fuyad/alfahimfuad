"""Shared helpers for the smoke test suites.

Tests run with DEBUG=False, which turns on two production behaviours
that make plain HTTP test-client requests fail:

* SECURE_SSL_REDIRECT — every request 301-redirects to https://
* CompressedManifestStaticFilesStorage — {% static %} needs a
  collectstatic manifest that tests never build

SmokeTestCase overrides both for the duration of the tests and clears
the LocMem page cache between tests, so test DB changes are always
visible to the next request.
"""
from django.test import Client, TestCase, override_settings

SMOKE_SETTINGS = {
    "SECURE_SSL_REDIRECT": False,
    "STORAGES": {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    },
}


@override_settings(**SMOKE_SETTINGS)
class SmokeTestCase(TestCase):
    """Base class for all smoke tests (no SSL redirect, plain static)."""

    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.client = Client()

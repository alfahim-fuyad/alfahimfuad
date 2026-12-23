"""
Smart page caching for the public site (performance middleware).

Goal: the public pages (home, about, portfolio, others, myworld) feel
instant for visitors without making the site feel stale for the owner.

How it works
------------
* Only GET requests from ANONYMOUS visitors are cached — the moment you
  log in (admin / dashboard) you always see fresh pages.
* Only a small allow-list of public pages is cached. Pages with forms
  (/contact/), the admin, the dashboard and the chatbot API are never
  touched.
* Responses that set cookies (sessions, CSRF, messages) are never
  cached, so nothing breaks.
* The cache key contains a VERSION number. Any save / delete inside the
  dashboard calls ``bump_page_cache()`` which changes the version and
  therefore invalidates every cached page INSTANTLY — you edit, save,
  refresh the site, and your change is already live.
* Works with Django's default LocMemCache (no Redis needed) and with
  any other cache backend.

Tune it with two settings:

* ``SITE_PAGE_CACHE_SECONDS`` — how long a page stays cached (default 120).
  Set to 0 to disable page caching completely.
* ``SITE_PAGE_CACHE_PREFIXES`` — extra URL prefixes to cache.
"""

from urllib.parse import urlencode

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse

# The exact home page (" /") and the public page prefixes.
HOME_PATH = "/"
DEFAULT_PREFIXES = ("/about", "/portfolio", "/others", "/myworld")

VERSION_KEY = "site_page_cache_version"
DEFAULT_TTL = 120

# Query-string parameters that never influence page content — stripped
# from the cache key so campaign-tagged URLs share one cache entry.
TRACKING_PARAMS = {"fbclid", "gclid", "msclkid", "dclid", "ref", "referrer"}


def bump_page_cache():
    """
    Invalidate every cached public page immediately.

    Called by the dashboard views after every successful
    save / delete, so the live site always reflects the dashboard.
    """
    try:
        cache.set(VERSION_KEY, cache.get(VERSION_KEY, 0) + 1, 60 * 60 * 24)
    except Exception:
        # Caching must never break a save action.
        pass


class SmartPageCacheMiddleware:
    """Cache public pages for anonymous visitors with instant invalidation."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.ttl = int(
            getattr(settings, "SITE_PAGE_CACHE_SECONDS", DEFAULT_TTL)
        )
        self.prefixes = tuple(
            getattr(settings, "SITE_PAGE_CACHE_PREFIXES", DEFAULT_PREFIXES)
        )

    # ------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------

    def _is_cacheable_path(self, path):
        if path == HOME_PATH:
            return True
        return any(
            path == p or path.startswith(p + "/") or path.startswith(p)
            for p in self.prefixes
        )

    def _cache_key(self, request):
        version = cache.get(VERSION_KEY, 0)
        # Include the query string so different URLs never collide —
        # but strip pure analytics/tracking params first. Crawlers and
        # campaign links append utm_*/fbclid-style params that never
        # change the page content; keeping them in the key would store
        # one identical full page per parameter combination and churn
        # through the cache (memory) for nothing.
        qs = request.GET
        meaningful = [
            (k, v)
            for k, vs in qs.lists()
            for v in vs
            if k.lower() not in TRACKING_PARAMS
            and not k.lower().startswith("utm_")
        ]
        path = request.path
        if meaningful:
            path = f"{path}?{urlencode(meaningful)}"
        return f"pagecache:v{version}:{path}"

    def _cacheable_request(self, request):
        if self.ttl <= 0:
            return False
        if request.method != "GET":
            return False
        # never cache authenticated visitors (the owner) or the
        # admin/ dashboard/ chatbot/ contact/ surfaces
        if request.path_info.startswith(("/admin", "/dashboard", "/chatbot", "/contact")):
            return False
        if not self._is_cacheable_path(request.path_info):
            return False
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            return False
        return True

    # ------------------------------------------------------------
    # Request / response
    # ------------------------------------------------------------

    def __call__(self, request):
        cacheable = self._cacheable_request(request)

        if cacheable:
            cached = cache.get(self._cache_key(request))
            if cached is not None:
                content, status, headers = cached
                response = HttpResponse(content, status=status)
                for name, value in headers.items():
                    response[name] = value
                response["X-Page-Cache"] = "HIT"
                return response

        response = self.get_response(request)

        if (
            cacheable
            and response.status_code == 200
            and not response.streaming
            and not response.has_header("Set-Cookie")
        ):
            try:
                cache.set(
                    self._cache_key(request),
                    (
                        response.content,
                        response.status_code,
                        {
                            name: response[name]
                            for name in response.headers
                            if name.lower() in ("content-type", "etag")
                        },
                    ),
                    self.ttl,
                )
                response["X-Page-Cache"] = "MISS"
            except Exception:
                # caching must never break a page render
                pass

        return response

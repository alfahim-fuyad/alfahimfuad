"""
Pre-warm the caches so the very first visitors get fast pages.

    python manage.py warm_cache

Fetches the GitHub profile + repositories through the existing
home.github_api helpers and stores them in Django's cache (30 min TTL
on success, 10 min on failure — same behaviour as the site itself).

Run it once at deploy time (Render/Railway/Koyeb release command or a
startup step) so the portfolio/home pages never hit the GitHub API on
their first request. Harmless to run any time: the site refetches on
its own schedule and the dashboard "Sync now" button does the same
thing interactively.
"""

from django.core.cache import cache
from django.core.management.base import BaseCommand

from django.conf import settings

from home.github_api import get_github_repos, get_github_user


class Command(BaseCommand):
    help = (
        "Pre-warm the GitHub API cache (profile + repositories) so the "
        "public pages are fast for the first visitors after a deploy."
    )

    def handle(self, *args, **options):
        username = settings.SITE_GITHUB_USERNAME

        self.stdout.write(f"Warming GitHub cache for @{username} ...")

        user = get_github_user(username)
        self.stdout.write(f"  profile: {'ok' if user and user.get('avatar_url') else 'unavailable'}")

        repos = get_github_repos(username)
        if repos:
            self.stdout.write(f"  repositories: {len(repos)} cached")
        else:
            self.stdout.write(self.style.WARNING(
                "  repositories: none fetched (offline or rate limited — "
                "the site will retry automatically in a few minutes)"
            ))

        self.stdout.write(self.style.SUCCESS("Done."))

"""
App configuration for the "dashboard" app.

This app ADDS a friendly control panel at /dashboard/ on top of the
existing site. It does not modify any other app — it only reads the
existing models (home.Profile, portfolio.Project, about.Education,
professional.*, others.*, contact.ContactMessage).

One small hook lives here: after the owner logs in at /admin/, Django
should open the dashboard instead of the plain admin index. That is
done by pointing the admin site at a custom login template
(templates/dashboard/admin_login.html) which keeps the exact admin
login page but redirects successful logins to /dashboard/.
"""

from django.apps import AppConfig


class DashboardConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dashboard"
    verbose_name = "Dashboard"

    def ready(self):
        # Route the admin login page through our template override.
        # The override renders the stock admin login form unchanged —
        # it only points the hidden "next" field at /dashboard/ so a
        # successful login opens the dashboard. Deep links (?next=...)
        # are still honoured, so bookmarked admin pages keep working.
        from django.contrib import admin

        admin.site.login_template = "dashboard/admin_login.html"

"""
URL routes for the dashboard, all under /dashboard/.
"""

from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),

    # My profile (single row)
    path("profile/", views.profile_edit, name="profile"),

    # GitHub projects manager (auto-shown projects + their images)
    path("github/", views.github_projects, name="github"),
    path("github/<str:repo>/", views.github_repo_form, name="github_repo"),

    # Contact message inbox
    # Manual database updates (migrations run ONLY from here —
    # regular deployments skip manage.py migrate to save Neon quota)
    path("database/", views.database_status, name="database"),

    path("messages/", views.messages_list, name="messages"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),

    # Generic CRUD sections (education, experience, certifications,
    # achievements, projects, games, videos)
    path("c/<str:section>/", views.section_list, name="section"),
    path("c/<str:section>/add/", views.section_create, name="create"),
    path("c/<str:section>/edit/<int:pk>/", views.section_update, name="update"),
    path("c/<str:section>/delete/<int:pk>/", views.section_delete, name="delete"),
    path("c/<str:section>/image/<int:pk>/remove/", views.section_remove_image, name="remove_image"),
]

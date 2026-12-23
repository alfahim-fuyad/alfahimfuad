"""
Dashboard views — the owner's control panel at /dashboard/.

Every view here requires a logged-in staff user (the superuser created
by the existing home app signal). Unauthenticated visitors are sent to
the normal /admin/ login page and returned here afterwards.

The views only reuse the EXISTING models — they never change any other
app's behaviour. The live site pages (home, about, portfolio, contact,
others, professional) read the same data, so anything saved here shows
up on the site immediately.
"""

from io import StringIO

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.db.migrations.recorder import MigrationRecorder
from django.core.cache import cache
from django.db import models
from django.shortcuts import get_object_or_404, redirect, render
from django.conf import settings
from django.views.decorators.http import require_POST

from home.models import Profile
from home.github_api import get_github_repos
from contact.models import ContactMessage
from portfolio.models import Project

from .models import DBUpdateLog
from .registry import SECTIONS, get_section
from .performance import bump_page_cache
from .forms import (
    build_section_form,
    build_profile_form,
    build_github_repo_form,
)


# ============================================================
# Shared helpers
# ============================================================

def _sidebar_context(active_key):
    """Build the sidebar navigation context used by every page."""
    links = [{"key": "home", "url": "/dashboard/", "title": "Overview", "icon": "🏠"}]
    links.append({"key": "github", "url": "/dashboard/github/", "title": "GitHub Projects", "icon": "🐙"})
    links.append({"key": "profile", "url": "/dashboard/profile/", "title": "My Profile", "icon": "🧑"})
    links.extend(
        [
            {
                "key": s["key"],
                "url": f"/dashboard/c/{s['key']}/",
                "title": s["title"],
                "icon": s["icon"],
            }
            for s in SECTIONS
            if s["key"] != "projects"
        ]
    )
    links.append({"key": "messages", "url": "/dashboard/messages/", "title": "Messages", "icon": "✉️"})
    links.append({"key": "database", "url": "/dashboard/database/", "title": "Database", "icon": "🗄️"})
    return {"sidebar_links": links, "active_section": active_key}


def _delete_stored_file(fieldfile):
    """Best-effort deletion of an uploaded file from storage.

    Works with the local /media/ folder and with Cloudinary (when the
    project is configured to use it). Any storage error is ignored so
    the record itself can still be removed.
    """
    if not fieldfile:
        return
    try:
        fieldfile.delete(save=False)
    except Exception:
        pass


def _clear_object_image(obj, image_field):
    """Remove the image stored in ``image_field`` of ``obj``."""
    if not image_field:
        return
    _delete_stored_file(getattr(obj, image_field))
    setattr(obj, image_field, None)
    obj.save()


def _build_list_rows(section, objects):
    """
    Turn raw model objects into template-friendly rows for the list
    pages: {"pk", "obj", "cells": [{type, value, url}, ...]}.

    Cell types: "image" (thumbnail), "bool" (badge), "text".
    """
    model = section["model_cls"]
    rows = []
    for obj in objects:
        cells = []
        for name in section["list_fields"]:
            field = model._meta.get_field(name)

            if section["image_field"] == name:
                image = getattr(obj, name)
                cells.append({
                    "type": "image",
                    "url": image.url if image else None,
                })
            elif getattr(field, "choices"):
                cells.append({"type": "text", "value": getattr(obj, f"get_{name}_display")()})
            elif isinstance(field, models.BooleanField):
                cells.append({"type": "bool", "value": bool(getattr(obj, name))})
            else:
                value = getattr(obj, name)
                if isinstance(value, str):
                    value = (value[:70] + "…") if len(value) > 70 else value
                cells.append({"type": "text", "value": value or "—"})

        row = {"pk": obj.pk, "obj": obj, "cells": cells}

        if section["image_field"]:
            image = getattr(obj, section["image_field"])
            row["has_image"] = bool(image)
            row["image_url"] = image.url if image else None

        rows.append(row)
    return rows


def _match_project_for_repo(repos):
    """
    Merge live GitHub repos with the portfolio.Project records.

    The Projects page matches a Project record to a repo by comparing
    the record title with the repo name (case-insensitive). The same
    rule is used here so the dashboard always shows exactly what the
    site will show.
    """
    admin_projects = {p.title.strip().lower(): p for p in Project.objects.all()}
    rows = []
    for repo in repos:
        name = (repo.get("name") or "").strip()
        project = admin_projects.get(name.lower())
        rows.append(
            {
                "name": name,
                "description": repo.get("description"),
                "language": repo.get("language"),
                "stars": repo.get("stars"),
                "url": repo.get("url"),
                "topics": repo.get("topics") or [],
                "project": project,
                "has_image": bool(project and project.image),
            }
        )
    return rows


# ============================================================
# Overview
# ============================================================

@staff_member_required
def home(request):
    """Dashboard landing page with counts and quick actions."""
    counts = {s["key"]: s["model_cls"].objects.count() for s in SECTIONS}
    profile = Profile.objects.first()

    context = {
        "counts": counts,
        "profile": profile,
        "message_count": ContactMessage.objects.count(),
        "recent_messages": ContactMessage.objects.order_by("-sent_at")[:5],
        "sections": SECTIONS,
    }
    context.update(_sidebar_context("home"))
    return render(request, "dashboard/overview.html", context)


# ============================================================
# Generic section CRUD (Education, Experience, Certifications, ...)
# ============================================================

@staff_member_required
def section_list(request, section):
    """List every object of a section with edit / delete actions."""
    s = get_section(section)
    objects = s["model_cls"].objects.all()

    context = {
        "section": s,
        "rows": _build_list_rows(s, objects),
        "list_fields": s["list_fields"],
        "image_field": s["image_field"],
    }
    context.update(_sidebar_context(s["key"]))
    return render(request, "dashboard/object_list.html", context)


@staff_member_required
def section_create(request, section):
    s = get_section(section)
    form = build_section_form(s, data=request.POST or None, files=request.FILES or None)

    if request.method == "POST" and form.is_valid():
        obj = form.save()
        bump_page_cache()
        messages.success(request, f"{s['title']} entry “{obj}” added.")
        return redirect("dashboard:section", section=s["key"])

    context = {
        "section": s,
        "form": form,
        "is_create": True,
    }
    context.update(_sidebar_context(s["key"]))
    return render(request, "dashboard/object_form.html", context)


@staff_member_required
def section_update(request, section, pk):
    s = get_section(section)
    obj = get_object_or_404(s["model_cls"], pk=pk)
    form = build_section_form(s, data=request.POST or None, files=request.FILES or None, instance=obj)

    if request.method == "POST" and form.is_valid():
        obj = form.save()
        bump_page_cache()
        messages.success(request, f"{s['title']} entry “{obj}” saved.")
        return redirect("dashboard:section", section=s["key"])

    context = {
        "section": s,
        "form": form,
        "object": obj,
        "is_create": False,
    }
    context.update(_sidebar_context(s["key"]))
    return render(request, "dashboard/object_form.html", context)


@staff_member_required
def section_delete(request, section, pk):
    """Show a confirmation on GET, delete on POST."""
    s = get_section(section)
    obj = get_object_or_404(s["model_cls"], pk=pk)

    if request.method == "POST":
        # Remove the uploaded image file with the record, so storage
        # does not fill up with orphan files.
        if s["image_field"]:
            _delete_stored_file(getattr(obj, s["image_field"]))
        label = str(obj)
        obj.delete()
        bump_page_cache()
        messages.success(request, f"{s['title']} entry “{label}” deleted.")
        return redirect("dashboard:section", section=s["key"])

    context = {
        "section": s,
        "object": obj,
    }
    context.update(_sidebar_context(s["key"]))
    return render(request, "dashboard/confirm_delete.html", context)


@staff_member_required
@require_POST
def section_remove_image(request, section, pk):
    """Quick action: clear only the image of a record."""
    s = get_section(section)
    obj = get_object_or_404(s["model_cls"], pk=pk)
    if s["image_field"]:
        _clear_object_image(obj, s["image_field"])
        bump_page_cache()
        messages.success(request, f"Image removed from “{obj}”.")
    return redirect("dashboard:section", section=s["key"])


# ============================================================
# My Profile (single row)
# ============================================================

@staff_member_required
def profile_edit(request):
    """Edit the single home.Profile row (photo, identity, CV content).

    The row is created on first save if it does not exist yet.
    """
    profile = Profile.objects.first()

    if request.method == "POST":
        form = build_profile_form(
            data=request.POST, files=request.FILES, instance=profile
        )
        if form.is_valid():
            form.save()
            bump_page_cache()
            messages.success(request, "Profile saved — the site and the auto-generated CV now use it.")
            return redirect("dashboard:profile")
    else:
        form = build_profile_form(instance=profile)

    # Group the fields so the long form reads like the site sections.
    groups = [
        ("Photo", ["photo"]),
        ("Identity", ["full_name", "title", "location", "phone", "website"]),
        (
            "CV content (used by the auto-generated CV)",
            [
                "summary", "skills", "core_competencies", "experience",
                "certifications", "achievements", "languages",
                "interests", "quote",
            ],
        ),
    ]

    context = {
        "form": form,
        "groups": groups,
        "profile": profile,
    }
    context.update(_sidebar_context("profile"))
    return render(request, "dashboard/profile_form.html", context)


# ============================================================
# GitHub projects manager
# ============================================================

def _github_repos_state():
    """
    Fetch repos and report whether GitHub answered at all.

    home.github_api.get_github_repos() returns [] both when the user
    genuinely has no (non-fork) repos and when GitHub is unreachable
    (offline / rate limited). To tell those cases apart for the
    dashboard banner, a cheap probe request is made — reusing the
    existing headers/timeout constants — and cached for 10 minutes so
    browsing the dashboard does not burn API quota.
    """
    import requests

    from home.github_api import API_BASE, REQUEST_TIMEOUT, github_headers

    repos = get_github_repos()
    if repos:
        return repos, False

    cache_key = f"dashboard_github_ok:{settings.SITE_GITHUB_USERNAME}"
    ok = cache.get(cache_key)
    if ok is None:
        try:
            response = requests.get(
                f"{API_BASE}/users/{settings.SITE_GITHUB_USERNAME}",
                headers=github_headers(),
                timeout=REQUEST_TIMEOUT,
            )
            ok = response.status_code == 200
        except requests.RequestException:
            ok = False
        cache.set(cache_key, ok, 60 * 10)

    return [], not ok


@staff_member_required
def github_projects(request):
    """
    Manage the images of the projects that the Projects page shows
    automatically from GitHub.

    * Every repo row can get its own image via a portfolio.Project
      record (matched by title).
    * “Sync now” clears the 30-minute GitHub API cache so new repos
      appear immediately.
    * Standalone records (no matching repo, or extra showcase
      projects) are listed at the bottom with full CRUD.
    """
    repos, github_error = _github_repos_state()
    rows = _match_project_for_repo(repos)

    # Standalone records = records whose title does NOT match any repo.
    repo_names = {r["name"].lower() for r in rows}
    standalone = [p for p in Project.objects.all() if (p.title or "").strip().lower() not in repo_names]

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "sync":
            username = settings.SITE_GITHUB_USERNAME
            cache.delete(f"github_repos:{username}")
            cache.delete(f"github_user:{username}")
            cache.delete(f"dashboard_github_ok:{username}")
            bump_page_cache()
            messages.success(request, "GitHub cache cleared — the list below is freshly fetched.")
            return redirect("dashboard:github")

        if action == "remove_image":
            project = get_object_or_404(Project, pk=request.POST.get("project_id"))
            _clear_object_image(project, "image")
            bump_page_cache()
            messages.success(request, f"Image removed from “{project.title}”.")
            return redirect("dashboard:github")

        if action == "delete_project":
            project = get_object_or_404(Project, pk=request.POST.get("project_id"))
            _delete_stored_file(project.image)
            label = project.title
            project.delete()
            bump_page_cache()
            messages.success(request, f"Project record “{label}” deleted.")
            return redirect("dashboard:github")

    context = {
        "rows": rows,
        "standalone": standalone,
        "github_error": github_error,
    }
    context.update(_sidebar_context("github"))
    return render(request, "dashboard/github_projects.html", context)


@staff_member_required
def github_repo_form(request, repo):
    """Add / edit the image (and optional overrides) of one GitHub repo."""
    repo_name = repo.strip()
    repos, github_error = _github_repos_state()
    repo_info = next(
        (r for r in repos if (r.get("name") or "").strip().lower() == repo_name.lower()),
        None,
    )

    project = Project.objects.filter(title__iexact=repo_name).first()

    if request.method == "POST":
        form = build_github_repo_form(
            data=request.POST, files=request.FILES, instance=project
        )
        if form.is_valid():
            obj = form.save(commit=False)
            # The title must equal the repo name — that is the link
            # between this record and the auto-shown GitHub project.
            obj.title = repo_name
            obj.save()
            bump_page_cache()
            messages.success(request, f"Image saved for GitHub project “{repo_name}”.")
            return redirect("dashboard:github")
    else:
        form = build_github_repo_form(instance=project)

    context = {
        "repo_name": repo_name,
        "repo_info": repo_info,
        "repo_url": (repo_info or {}).get("url") or f"https://github.com/{settings.SITE_GITHUB_USERNAME}/{repo_name}",
        "project": project,
        "form": form,
        "github_error": github_error,
    }
    context.update(_sidebar_context("github"))
    return render(request, "dashboard/github_repo_form.html", context)


# ============================================================
# Contact messages inbox
# ============================================================

@staff_member_required
def messages_list(request):
    msgs = ContactMessage.objects.order_by("-sent_at")
    context = {"msgs": msgs}
    context.update(_sidebar_context("messages"))
    return render(request, "dashboard/messages.html", context)


@staff_member_required
def message_delete(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)

    if request.method == "POST":
        label = f"{msg.name} ({msg.email})"
        msg.delete()
        messages.success(request, f"Message from {label} deleted.")
        return redirect("dashboard:messages")

    context = {"msg": msg}
    context.update(_sidebar_context("messages"))
    return render(request, "dashboard/confirm_delete.html", context)


def _pending_migrations():
    """Return unapplied migration names (``app.0001_x``) for the default DB."""
    recorder = MigrationRecorder(connection)
    if not recorder.has_table():
        # A fresh database that was never migrated: everything on disk
        # is pending. Check the filesystem only — avoids creating the
        # django_migrations table just to show a status page.
        loader = MigrationLoader(None, ignore_no_migrations=True)
        return sorted(f"{app}.{name}" for app, name in loader.disk_migrations)
    executor = MigrationExecutor(connection)
    targets = executor.loader.graph.leaf_nodes()
    plan = executor.migration_plan(targets)
    return sorted(f"{m.app_label}.{m.name}" for m, backwards in plan if not backwards)


@staff_member_required
def database_status(request):
    """Manual database update page — migrations run only from here.

    Regular deployments no longer execute ``manage.py migrate``; this
    view runs it on demand so the Neon quota is not consumed by every
    release.
    """
    if request.method == "POST" and request.POST.get("action") == "run":
        out = StringIO()
        try:
            call_command("migrate", interactive=False, verbosity=1, stdout=out)
            output = out.getvalue()
            applied = sum(1 for line in output.splitlines() if "Applying" in line)
            DBUpdateLog.objects.create(applied_count=applied, success=True, output=output)
            if applied:
                bump_page_cache()
                messages.success(request, f"Database updated — {applied} migration(s) applied.")
            else:
                messages.success(request, "Nothing to update — the database is already up to date.")
        except Exception as exc:  # surfaced in the UI and logged for history
            DBUpdateLog.objects.create(applied_count=0, success=False, output=f"{type(exc).__name__}: {exc}")
            messages.error(request, f"Database update failed: {exc}")
        return redirect("dashboard:database")

    db_error = None
    try:
        pending = _pending_migrations()
    except Exception as exc:
        pending = []
        db_error = str(exc)

    engine = settings.DATABASES["default"]["ENGINE"]
    engine_label = {
        "django.db.backends.postgresql": "PostgreSQL",
        "django.db.backends.sqlite3": "SQLite",
        "django.db.backends.mysql": "MySQL",
    }.get(engine, engine)

    context = {
        "pending": pending,
        "db_error": db_error,
        "engine_label": engine_label,
        "logs": DBUpdateLog.objects.all()[:8],
    }
    context.update(_sidebar_context("database"))
    return render(request, "dashboard/database.html", context)

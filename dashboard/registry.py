"""
Dashboard section registry.

Every model the owner can manage from /dashboard/ is declared here once.
The generic list / create / update / delete views in dashboard.views read
this registry, so adding a new manageable model later only means adding
one dictionary here.

The registry does NOT change the models — it only describes how they are
shown inside the dashboard:

* ``model``        dotted model path (resolved lazily with apps.get_model)
* ``title``        human readable section title
* ``icon``         emoji shown in the sidebar / page header
* ``form_fields``  field order used by the add / edit forms
* ``list_fields``  columns shown on the section list page
* ``image_field``  name of the ImageField (for thumbnails + "remove
                   image" buttons), or None when the model has no image
"""

from django.apps import apps


SECTIONS = [
    {
        "key": "education",
        "model": "about.Education",
        "title": "Education",
        "icon": "🎓",
        "form_fields": [
            "level", "institution", "degree", "period",
            "location", "description", "image", "order",
        ],
        "list_fields": ["image", "level", "institution", "degree", "period"],
        "image_field": "image",
    },
    {
        "key": "experience",
        "model": "professional.Experience",
        "title": "Experience",
        "icon": "💼",
        "form_fields": [
            "role", "organization", "period", "location",
            "url", "description", "current", "order",
        ],
        "list_fields": ["role", "organization", "period", "current"],
        "image_field": None,
    },
    {
        "key": "certifications",
        "model": "professional.Certification",
        "title": "Certifications",
        "icon": "📜",
        "form_fields": [
            "title", "issuer", "date", "credential_id",
            "url", "image", "featured", "order",
        ],
        "list_fields": ["image", "title", "issuer", "date", "featured"],
        "image_field": "image",
    },
    {
        "key": "achievements",
        "model": "professional.Achievement",
        "title": "Achievements",
        "icon": "🏆",
        "form_fields": ["title", "description", "date", "url", "icon", "order"],
        "list_fields": ["icon", "title", "date"],
        "image_field": None,
    },
    {
        "key": "projects",
        "model": "portfolio.Project",
        "title": "Projects",
        "icon": "🧩",
        "form_fields": ["title", "image", "description", "project_url"],
        "list_fields": ["image", "title", "description", "project_url"],
        "image_field": "image",
    },
    {
        "key": "games",
        "model": "others.Game",
        "title": "Games",
        "icon": "🎮",
        "form_fields": [
            "title", "slug", "description", "embed_url",
            "play_label", "image", "featured", "order",
        ],
        "list_fields": ["image", "title", "embed_url", "featured"],
        "image_field": "image",
    },
    {
        "key": "videos",
        "model": "others.VideoLink",
        "title": "Videos",
        "icon": "🎬",
        "form_fields": [
            "title", "slug", "description", "video_url",
            "duration", "thumbnail", "featured", "order",
        ],
        "list_fields": ["thumbnail", "title", "video_url", "duration", "featured"],
        "image_field": "thumbnail",
    },
]

# Resolve the dotted model paths into real model classes once, so the
# views never have to import each app module directly.
for _section in SECTIONS:
    _section["model_cls"] = apps.get_model(_section["model"])


def get_section(key):
    """Return the section config dict for ``key`` or raise LookupError."""
    for section in SECTIONS:
        if section["key"] == key:
            return section
    raise LookupError(f"Unknown dashboard section: {key}")

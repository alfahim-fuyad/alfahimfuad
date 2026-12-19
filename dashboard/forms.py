"""
ModelForm builders for the dashboard.

Forms are generated from the section registry, so every add / edit form
always matches the real model fields — including the help texts that
explain how each field feeds the live site.
"""

from django import forms
from django.forms import modelform_factory

from .registry import get_section


def _polish_form(form):
    """Add dashboard styling classes to every widget of a form."""
    for field in form.fields.values():
        widget = field.widget

        if isinstance(widget, forms.CheckboxInput):
            widget.attrs.setdefault("class", "db-check")
        elif isinstance(widget, (forms.FileInput, forms.ClearableFileInput)):
            widget.attrs.setdefault("class", "db-file")
        elif isinstance(widget, forms.Textarea):
            widget.attrs.setdefault("rows", 4)
            widget.attrs.setdefault("class", "db-input db-area")
        else:
            widget.attrs.setdefault("class", "db-input")

    return form


def build_section_form(section, data=None, files=None, instance=None):
    """Return a bound/unbound ModelForm for a registry section."""
    Form = modelform_factory(section["model_cls"], fields=section["form_fields"])
    form = Form(data=data, files=files, instance=instance)

    # Mark the section so the template can show the right title/icons.
    form.section = section
    return _polish_form(form)


def build_profile_form(data=None, files=None, instance=None):
    """Return the ModelForm for the single home.Profile row."""
    from home.models import Profile

    class ProfileForm(forms.ModelForm):
        class Meta:
            model = Profile
            fields = [
                "photo",
                "full_name", "title", "location", "phone", "website",
                "summary", "skills", "core_competencies", "experience",
                "certifications", "achievements", "languages",
                "interests", "quote",
            ]

    form = ProfileForm(data=data, files=files, instance=instance)
    return _polish_form(form)


def build_github_repo_form(data=None, files=None, instance=None):
    """
    Form used to attach an image (and optional description / link
    overrides) to a GitHub repository via a portfolio.Project record.

    The record's title MUST stay equal to the GitHub repo name — that is
    how the Projects page matches the record to the repo — so the title
    is not part of this form; the view sets it automatically.
    """
    from portfolio.models import Project

    class GitHubRepoForm(forms.ModelForm):
        class Meta:
            model = Project
            fields = ["image", "description", "project_url"]

    form = GitHubRepoForm(data=data, files=files, instance=instance)
    return _polish_form(form)

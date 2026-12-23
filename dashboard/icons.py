"""
Consistent stroke-icon set for the dashboard (Feather/Lucide style).

Replaces the previous emoji icons with one coherent, professional icon
system. Every icon is a 24x24 SVG drawn with `stroke: currentColor`, so
it inherits its colour from the surrounding text and stays crisp at any
size. Rendered by the `icon` filter in dashboard/templatetags/db_icons.py.
"""

ICONS = {
    # --- Sections / navigation ---
    "home": (
        '<rect x="3" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1.5"/>'
    ),
    "github": (
        '<line x1="6" y1="3" x2="6" y2="15"/>'
        '<circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/>'
        '<path d="M18 9a9 9 0 0 1-9 9"/>'
    ),
    "profile": (
        '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/>'
    ),
    "projects": (
        '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/>'
        '<path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>'
    ),
    "education": (
        '<path d="M22 10 12 5 2 10l10 5 10-5z"/>'
        '<path d="M6 12.5V17c0 1.66 2.69 3 6 3s6-1.34 6-3v-4.5"/>'
    ),
    "experience": (
        '<rect x="2" y="7" width="20" height="14" rx="2"/>'
        '<path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>'
    ),
    "certifications": (
        '<circle cx="12" cy="9" r="6"/>'
        '<path d="M8.5 14.5 7 22l5-3 5 3-1.5-7.5"/>'
    ),
    "achievements": (
        '<path d="M6 3h12v4a6 6 0 0 1-12 0V3z"/>'
        '<path d="M6 4H3v1a4 4 0 0 0 4 4"/>'
        '<path d="M18 4h3v1a4 4 0 0 1-4 4"/>'
        '<path d="M12 13v5"/><path d="M9 18h6"/><path d="M8 21h8"/>'
    ),
    "games": (
        '<line x1="6" y1="12" x2="10" y2="12"/>'
        '<line x1="8" y1="10" x2="8" y2="14"/>'
        '<line x1="15" y1="13" x2="15.01" y2="13"/>'
        '<line x1="18" y1="10" x2="18.01" y2="10"/>'
        '<path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.41.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.55-.6-6.58-.68-7.26A4 4 0 0 0 17.32 5z"/>'
    ),
    "videos": (
        '<path d="m22 8-6 4 6 4V8z"/>'
        '<rect x="2" y="6" width="14" height="12" rx="2"/>'
    ),
    "messages": (
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
        '<path d="m22 7-10 6L2 7"/>'
    ),

    # --- Actions / chrome ---
    "plus": '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
    "edit": '<path d="M17 3a2.85 2.85 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>',
    "trash": (
        '<polyline points="3 6 5 6 21 6"/>'
        '<path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'
        '<line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/>'
    ),
    "image": (
        '<rect x="3" y="3" width="18" height="18" rx="2"/>'
        '<circle cx="8.5" cy="8.5" r="1.5"/>'
        '<path d="m21 15-5-5L5 21"/>'
    ),
    "sync": (
        '<polyline points="23 4 23 10 17 10"/>'
        '<polyline points="1 20 1 14 7 14"/>'
        '<path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>'
    ),
    "save": (
        '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>'
        '<polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>'
    ),
    "reply": (
        '<polyline points="9 17 4 12 9 7"/>'
        '<path d="M20 18v-2a4 4 0 0 0-4-4H4"/>'
    ),
    "back": '<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
    "warning": (
        '<path d="m10.29 3.86 1.71 3.04 1.71-3.04a2 2 0 0 1 3.42 0l5.66 10a2 2 0 0 1-1.71 3H3.63a2 2 0 0 1-1.71-3l5.66-10a2 2 0 0 1 3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
    "check": (
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<polyline points="22 4 12 14.01 9 11.01"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M2 12h20"/>'
        '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'
    ),
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "logout": (
        '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>'
        '<polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>'
    ),
    "external": (
        '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'
        '<polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>'
    ),
    "inbox": (
        '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/>'
        '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "dot": '<circle cx="12" cy="12" r="3"/>',
}


def svg(name, css_class="ico"):
    """Return a full inline <svg> for `name` (falls back to a dot)."""
    body = ICONS.get(name, ICONS["dot"])
    return (
        f'<svg class="{css_class}" viewBox="0 0 24 24" fill="none"'
        ' stroke="currentColor" stroke-width="2" stroke-linecap="round"'
        f' stroke-linejoin="round" aria-hidden="true">{body}</svg>'
    )

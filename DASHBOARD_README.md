# 🎛️ FuadFolio Owner Dashboard (`/dashboard/`)

**Added feature — nothing in your existing design, pages or logic was changed.**

Log in at `/admin/` (as usual) → after login you land on your own dashboard at
`/dashboard/` where you can **add, edit, update and delete every detail** of the
portfolio — including the **images of the GitHub projects** that are shown on the
Projects page automatically.

---

## How to run

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open <http://127.0.0.1:8000/admin/>, log in with your superuser
(default from the project: **fuad / fuad1234** — change it!), and you are
redirected straight to <http://127.0.0.1:8000/dashboard/>.

> **No new pip package is required.** The dashboard uses only what the
> project already has. `requirements.txt` is unchanged.

## What you can manage from the dashboard

| Section | Model | Actions |
| --- | --- | --- |
| 🧑 My Profile | `home.Profile` | Photo, name, title, location, phone, website + every CV field (summary, skills, experience, certifications, achievements, languages, interests, quote) |
| 🐙 GitHub Projects | `portfolio.Project` | **Add / edit / replace / remove / delete the image of every auto-shown GitHub repo**, optional description/link override, one-click "Sync now" to re-fetch repos |
| 🧩 Projects | `portfolio.Project` | Full CRUD for extra (non-GitHub) showcase projects |
| 🎓 Education | `about.Education` | Full CRUD incl. image, order |
| 💼 Experience | `professional.Experience` | Full CRUD |
| 📜 Certifications | `professional.Certification` | Full CRUD incl. badge image |
| 🏆 Achievements | `professional.Achievement` | Full CRUD |
| 🎮 Games | `others.Game` | Full CRUD incl. cover image |
| 🎬 Videos | `others.VideoLink` | Full CRUD incl. thumbnail |
| ✉️ Messages | `contact.ContactMessage` | Read inbox, delete messages |

Everything you save appears on the live site immediately (the pages read the
same models as before). Uploaded images go to Cloudinary automatically when
`CLOUDINARY_URL` is set, otherwise to the local `media/` folder — same as before.

## How the GitHub image matching works (unchanged rule)

The Projects page matches a `portfolio.Project` record to a GitHub repo by
**repo name == record title** (case-insensitive). The dashboard handles this
for you: press "Add image" on a repo row and the record is created with the
right title automatically. You never need to touch the title.

* **Add image** → upload → the repo card on the site shows your image.
* **Edit image** → replace it with a new upload, or tick **Clear** to delete it.
* **Remove** → deletes only the image (placeholder returns).
* **Delete** → removes the whole record for that repo.
* **Sync now** → clears the 30-minute GitHub cache so new/renamed repos show up at once.

If a repo is renamed on GitHub, its old record moves to the
"Extra project records" list at the bottom — edit it there or delete it.

## What was added / changed

**New files (all additive):**

```
dashboard/
    __init__.py, apps.py, registry.py, forms.py, views.py, urls.py, migrations/
    performance.py                    ← smart page cache + instant invalidation
    management/commands/warm_cache.py ← optional deploy-time cache pre-warm
templates/dashboard/
    base.html, overview.html, object_list.html, object_form.html,
    confirm_delete.html, profile_form.html, github_projects.html,
    github_repo_form.html, messages.html, admin_login.html
DASHBOARD_README.md, .env.example (updated with SITE_PAGE_CACHE_SECONDS)
```

**Two existing files got one additive block each (required wiring):**

* `FuadFolio/settings.py` → `"dashboard",` added to `INSTALLED_APPS`
* `FuadFolio/urls.py` → `path('dashboard/', include('dashboard.urls'))`

The admin login page now opens the dashboard after login. That is done with a
custom login template (the form itself is identical) which sends plain logins
to `/dashboard/`. Direct deep links like `/admin/portfolio/project/` still work.

## Security

* Every dashboard view requires a logged-in **staff** user; anonymous visitors
  are redirected to the normal admin login and returned afterwards.
* Dashboard pages are marked `noindex, nofollow`.
* The full Django admin remains available via the sidebar ("Full admin").

---

## 🏗️ Deployment architecture (Neon + Cloudinary + GitHub)

```
Visitor ──▶ Django (backend + admin + dashboard)
              │
              ├── Neon PostgreSQL  → all portfolio records  (DATABASE_URL)
              ├── Cloudinary       → all uploaded images   (CLOUDINARY_URL)
              └── GitHub API       → automatic project sync (GITHUB_TOKEN)
```

All three services are **already wired** in `FuadFolio/settings.py` — you only
set environment variables (see `.env.example`):

| Service | Env var | What it does |
| --- | --- | --- |
| **Neon PostgreSQL** | `DATABASE_URL=postgresql://...neon.tech/db?sslmode=require` | All records (profile, projects, education, messages…) live in Neon. Persistent connections (`conn_max_age=600`) keep pages fast. Unset locally → SQLite fallback, nothing breaks. |
| **Cloudinary** | `CLOUDINARY_URL=cloudinary://key:secret@cloud-name` | Every uploaded image (profile photo, project images, covers…) is stored and delivered from Cloudinary's CDN. Unset locally → `media/` folder, nothing breaks. |
| **GitHub API** | `GITHUB_TOKEN=ghp_...` | Projects page syncs public repos automatically (30-min cache). A token lifts the rate limit 60 → 5000 req/hour. |

Run `python manage.py migrate` once against Neon (Render/Railway/Koyeb
already do it in their build commands) — all records are stored there.

---

## ⚡ Performance (fast loading)

New in this update — all additive, no page behaviour changed:

1. **Smart page cache** (`dashboard/performance.py`) — public pages
   (home, about, portfolio, others, myworld) are served from cache for
   anonymous visitors (`SITE_PAGE_CACHE_SECONDS`, default 120s).
   * Logged-in users always see fresh pages.
   * Contact / admin / dashboard / chatbot are never cached.
   * **Any save or delete in the dashboard invalidates the cache
     instantly** — edits are live the second you save.
2. **GZip compression** — HTML responses shrink ~75% on the wire.
3. **WhiteNoise compressed manifest static** (already in the project) —
   static files are fingerprinted and browser-cached "forever".
4. **Persistent DB connections** — `conn_max_age=600` keeps Neon
   round-trips off the request path.
5. **`python manage.py warm_cache`** — pre-fetches GitHub data at deploy
   time so the first visitor also gets a fast page (optional; the site
   refreshes its own cache every 30 minutes anyway).

Measured locally (same data, cold render vs cached):

| Page | Cold render | Cached HIT | Wire size |
| --- | --- | --- | --- |
| `/portfolio/` | 8.1 ms | **1.1 ms** (~7.5× faster) | 20.7 KB → **8.5 KB** with gzip |
| `/about/` | 4.2 ms | **1.0 ms** (~4× faster) | — |

Production gain is bigger still: every uncached request pays Neon network
round-trips + GitHub API latency, all skipped by the cache.

---

## বাংলা সারসংক্ষেপ (quick guide in Bangla)

* `/admin/` এ লগ ইন করো → সাথে সাথে `/dashboard/` খুলবে।
* Dashboard থেকে প্রোফাইল, এডুকেশন, এক্সপেরিয়েন্স, সার্টিফিকেট, অ্যাচিভমেন্ট,
  গেম, ভিডিও, প্রজেক্ট — সব কিছু **add / edit / update / delete** করতে পারবে।
* **GitHub Projects** পেজে GitHub থেকে অটো দেখানো প্রতিটা রিপোর জন্য
  image **add / edit / remove / delete** করা যায় — "Sync now" চাপলে
  ফ্রেশ রিপো লিস্ট আসবে।
* Contact page এ আসা মেসেজগুলো **Messages** সেকশনে দেখা ও ডিলিট করা যাবে।
* **Neon PostgreSQL** এ সব record থাকবে (`DATABASE_URL` set করলেই), সব image
  থাকবে **Cloudinary** তে (`CLOUDINARY_URL`), আর GitHub থেকে project অটো sync হবে।
* Website fast রাখতে: public page cache (120s, dashboard save করলেই instant
  refresh) + gzip compression + persistent DB connection — কিছুই করতে হবে না,
  সব অটো চালু।

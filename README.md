# WorldLink Hotspot Cloud — Website | Phase 1

Standalone Django marketing website. This is not the operational hotspot platform and never accesses its database, device controller, payments or credentials. It uses a fresh local SQLite database. All registration and login links are configurable; their default destination is `https://wifi.worldlinksecurity.co.tz/`, not an assumed registration subpath.

## Windows / VS Code (recommended)

Extract the ZIP into `C:\Users\user\worldlink-projects\worldlink-hotspot-website` (choose a different folder if you already have a project with that name). Open that folder in VS Code. In the PowerShell terminal:

```powershell
.\setup.bat
.\start-website.bat
```

Open http://127.0.0.1:8000/. Python 3.10–3.13 and internet access to PyPI are needed for installation. Node/npm are not required for the default website. To access administration, in a second PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Open http://127.0.0.1:8000/admin/. No default passwords are included. To stop the dev server, press Ctrl+C. If port 8000 is occupied, run ` .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001`.

### Manual commands

```powershell
py -3 -m venv .venv
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver
```

## Design

One stylesheet: `static/css/app.css`. Palette: WorldLink Blue #124A91, Deep Navy #081C35, Cloud White #F6F8FC, Pure White #FFFFFF, Teal #0D9488 (success accents use #0D8278 for contrast), Slate #64748B (body text uses a darker shade for contrast). Uses native font stack with optional Inter/Manrope if available; no external fonts are downloaded. Authentic World Link assets supplied in the conversation are included. The header uses a crop of the original globe emblem plus a product wordmark; the footer uses the full original logo. Responsive layouts, glass navigation, restrained surface depth, skeleton loading on demo tabs, reduced-motion support, theme preference, and EN/SW language session preference.

## Frontend architecture

Django HTML renders content; local Vue 3.5.13 powers reactive dashboard tabs and calculator, with native JavaScript fallback. The Vue distribution and MIT license are bundled. No CDN dependency. CSS animations and custom CSS are used instead of GSAP and Tailwind to keep one stylesheet and avoid mandatory npm builds. Optional Vite entry in `frontend/` is for later iteration. To try it, `cd frontend`, `npm install`, `npm run build`. It produces `static/dist/worldlink.bundle.js`; replace the two deferred Vue/app script tags in `templates/base.html` with a single deferred `dist/worldlink.bundle.js` static tag to adopt it. The default setup does not need or use this optional build. It has not been built in this environment.

## CMS and content

After migration, FAQ entries, one original starter article and the tested Omada EAP225-Outdoor entry are seeded. Pricing is intentionally unpublished until you add verified plans. Admin models: site settings, FAQ, plans, articles, hardware, inquiries. Set actual registration/login endpoints, verified contact email/WhatsApp and hero/announcement content under Site settings or environment variables. The contact form saves inquiries to this site's database; it does not send emails or SMS. Review inquiries in admin. The homepage/demo data is clearly labeled illustrative; replace the preview with real sanitized screenshots later. Payment methods, payout arrangements and hardware compatibility must be verified before advertising them. Privacy and terms pages are starter informational copy, not legal-reviewed policies.

## Production checklist (before public launch)

- Configure `.env` with `DJANGO_DEBUG=0`, a random strong secret, allowed hosts, HTTPS origins, public `SITE_URL`, and exact portal endpoints. Never commit `.env`.
- Use separate database credentials (PostgreSQL supported) and backups; install `requirements-production.txt` on Linux.
- Run `python manage.py migrate`, `python manage.py collectstatic --noinput`, `python manage.py check --deploy`, and `python manage.py test`.
- Run Gunicorn behind Nginx with TLS, set `DJANGO_BEHIND_HTTPS_PROXY=1` only if the trusted reverse proxy sets and overwrites X-Forwarded-Proto. Configure shared rate limiting for public inquiries, monitoring, and retention policy.
- Confirm legal copy, current pricing, verified support contacts and actual registration/login URLs. Add real product screenshots if desired. Review frontend accessibility and localization on target devices.

## Validation status

Python source compilation, JS parsing and static browser preview checks are possible in the generation environment. Django installation and optional Vite npm install are blocked by unavailable package repository access here; run the included Django tests locally after setup. This is the Phase 1 foundation, not a production-tested release.

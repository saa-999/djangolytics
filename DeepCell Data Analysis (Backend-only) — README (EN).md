A lightweight, backend-only Django project for quick CSV/Excel/JSON data analysis.
No frontend framework included — just server-rendered HTML templates.
Open-source and easy to run locally.

Features

Upload and analyze CSV, Excel, and JSON files

Quick profiling: preview, summary, categoricals, correlations, outliers, time series

Optional plots: heatmap, histogram, box, scatter, line (with aggregation), bar (with aggregation)

Multi-language pages: English / العربية / Español

Basic rate-limiting + security headers (CSP, XFO, etc.)

Tech & Requirements

Python ≥ 3.10

Django 5.x

External Python packages you need to install:

numpy

pandas

matplotlib

Django (if not already)

(optional, for Excel if needed) openpyxl

Built-in/stdlib (don’t install): uuid, io, re, os, base64




Django>=5.0,<6
numpy>=1.24
pandas>=2.0
matplotlib>=3.8
openpyxl>=3.1  # optional for Excel

Project Structure (key parts)
WEB/
  manage.py
  WEB/                 # project settings/urls
  Home/                # landing pages (en/ar/es)
  CSV/                 # CSV analysis app
  Excel/               # Excel analysis app
  Json/                # JSON analysis app
  templates/           # HTML templates
  static/              # CSS/JS/images (served by Django in dev)
  staticfiles/         # collectstatic (for prod)

Django Configuration (already included)

TEMPLATES['DIRS'] = [BASE_DIR / 'templates']

STATIC_URL = '/static/'

STATICFILES_DIRS = [BASE_DIR / 'static']

STATIC_ROOT = BASE_DIR / 'staticfiles'

What you still need to do (common gotchas)

Create template files used by views:

templates/Home/home_en.html, home_ar.html, home_es.html

templates/CSV/CSV_en.html, CSV_ar.html, CSV_es.html

templates/Excel/Excel_en.html, Excel_ar.html, Excel_es.html

templates/JSON/JSON_en.html, JSON_ar.html, JSON_es.html

Static assets: make sure your CSS/JS/images live in static/... and you load with {% load static %} and {% static 'path' %}.

Migrations & DB (SQLite by default):

python manage.py makemigrations
python manage.py migrate


Create admin user (optional):

python manage.py createsuperuser


Security keys & hosts (for production):

Move SECRET_KEY to env var

Set DEBUG=False

Fill ALLOWED_HOSTS with your domain/IP

Optionally set CSRF_TRUSTED_ORIGINS

Collect static (for production):

python manage.py collectstatic

Run the server (development)
python manage.py runserver
# Dev server at http://127.0.0.1:8000/

Routes
Home

/ → English home

/home/en/, /home/ar/, /home/es/

CSV

Pages: /csv/en/, /csv/ar/, /csv/es/

Upload endpoint (same view, switches by ?lang=): /csv/upload/?lang=en|ar|es

Excel

Pages: /excel/en/, /excel/ar/, /excel/es/

Upload: /excel/upload/?lang=en|ar|es

JSON

Pages: /json/en/, /json/ar/, /json/es/

Upload: /json/upload/?lang=en|ar|es

Security Notes

Views set strict CSP, X-Frame-Options=DENY, X-Content-Type-Options=nosniff, Referrer-Policy=same-origin.

Home pages use a CSP nonce for any inline script/style. If you add inline code in templates, bind it to the provided csp_nonce.

Excel Reader note

If you choose to parse .xlsx with pandas/openpyxl in your reader, you’ll need openpyxl installed.

Troubleshooting

Static not loading in prod: run collectstatic, serve from staticfiles/ via your web server, ensure STATIC_URL is correct.

CSRF errors on reverse proxies: set CSRF_TRUSTED_ORIGINS and update ALLOWED_HOSTS.

Large files: consider raising upload limits (e.g. DATA_UPLOAD_MAX_MEMORY_SIZE) and adding size checks in validators.

License


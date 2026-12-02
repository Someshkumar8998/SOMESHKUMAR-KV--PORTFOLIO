# Someshkumar KV — Portfolio (Plain Python Edition)

This is a **framework-free** conversion of the original Django portfolio project.
No Django, no Flask — just the Python standard library, plus Jinja2 used purely
as a template renderer (not a web framework).

## What changed vs. the Django version

| Django piece                     | Plain Python replacement                          |
|-----------------------------------|-----------------------------------------------------|
| `django` (URLs, views, ORM, admin)| `app.py` — a small WSGI app with manual routing      |
| Django ORM / `models.py`          | `db.py` — raw `sqlite3` (standard library)           |
| Django Forms / `forms.py`         | Manual validation in `app.py`                        |
| Django template engine            | Jinja2 (templating library only, not a framework)    |
| Django messages framework         | Signed one-time "flash" cookie                       |
| Django CSRF middleware             | Stateless double-submit-cookie CSRF token             |
| Django settings.py                | `config.py` — reads `.env` with no dependencies       |
| Django email backend               | `mailer.py` — Resend API, with local Gmail SMTP fallback |
| `runserver`                        | `run.py` — `wsgiref.simple_server` (stdlib)           |
| Gunicorn + Django WSGI             | Gunicorn + `wsgi.py` (still works the same way)        |

Django's **admin panel** has no equivalent here — content can instead be edited
directly in `data.py` (defaults) or via `db.py`/a SQLite browser (for content
stored in `db.sqlite3`).

## Project layout

```
plain_python_portfolio/
├── app.py            # WSGI app: routing, request/response, views
├── run.py            # Dev server (python run.py)
├── wsgi.py           # Production entry point (gunicorn wsgi:application)
├── config.py         # Settings loaded from .env
├── data.py            # Profile info + default fallback content
├── db.py               # sqlite3 data layer (skills, projects, contact messages...)
├── mailer.py            # smtplib email sending for the contact form
├── templates/            # Jinja2 templates (converted from Django templates)
├── static/                # CSS, JS, images, videos, resume.pdf
├── requirements.txt
├── .env.example
└── db.sqlite3           # created automatically on first run
```

## Setup

```bash
cd plain_python_portfolio
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: set SECRET_KEY, RESEND_API_KEY, CONTACT_RECEIVER_EMAIL
```

## Run (development)

```bash
python run.py
```

Visit **http://127.0.0.1:8000**

## Run (production)

```bash
gunicorn wsgi:application --bind 0.0.0.0:8000
```

## Deploy to Vercel

1. Push this repository to GitHub and import it from the Vercel dashboard
   (**Add New → Project**). Keep the project root set to the repository root;
   Vercel will detect the Python function in `api/index.py`.
2. Create a Resend account and a **Sending access** API key. In **Project
   Settings → Environment Variables**, add these for **Production**:
   - `RESEND_API_KEY`: the API key from Resend (store as a Secret).
   - `CONTACT_RECEIVER_EMAIL`: your Resend account's sign-up email for testing.
   - `RESEND_FROM_EMAIL`: `onboarding@resend.dev` for the test sender.
   Also set `SECRET_KEY` to a unique random value and `DEBUG` to `False`.
   Resend requires a verified sending domain for production senders. Redeploy
   after adding or changing variables.
3. Vercel will build and deploy each push to the connected production branch.

You can also deploy from a terminal with `vercel login`, `vercel link`, and
`vercel --prod`.

The SQLite database on Vercel uses temporary serverless storage; contact
messages and database edits are not durable across function instances or
deployments. Use a hosted database if those records must persist. Never commit
`.env` or `.env.local`; use `.env.example` as the safe local template and add
production secrets in Vercel's Environment Variables settings.

## Adding content

By default all content (skills, projects, services, experience, certifications)
comes from `data.py`. If you'd rather manage it from a database, insert rows
into the corresponding SQLite tables (`skills`, `projects`, `services`,
`experience`, `certifications` in `db.sqlite3`) — the app automatically
prefers DB content over the defaults once any rows exist in a table.

## Notes

- On Vercel, contact notifications use Resend's HTTPS API. The default sender
  is intended for testing; follow Resend's sender/domain verification rules
  for production sending. Locally, Gmail SMTP remains available as a fallback
  using a [Gmail App Password](https://myaccount.google.com/apppasswords), not
  your normal password.
- If sending fails, the server logs the exception and the contact response
  shows the provider error; the browser console also logs it for debugging.
- CSRF protection uses the double-submit-cookie pattern, so it works without
  server-side sessions.
- Static files are served directly by the app for simplicity; for real
  production traffic, put nginx or a CDN in front of `/static/`.

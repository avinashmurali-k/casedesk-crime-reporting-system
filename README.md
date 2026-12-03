# CaseDesk — Crime Reporting System

A Django coursework prototype for submitting crime reports, tracking case progress, and coordinating officer review and admin assignment. CaseDesk includes role-based workspaces for citizens, officers, and administrators, with a responsive dashboard and saved light/dark theme preference.

> **Prototype only:** Do not enter real crime reports, personal information, or evidence. This project is not ready for production or emergency use. Contact local emergency services for urgent help.

## Features

- Citizen registration and sign-in, with a password visibility control.
- Incident report submission with optional JPG, JPEG, PNG, and PDF attachments (5 MB maximum per file).
- Citizen report list, reference codes, details, and status history.
- Officer case queue with search, status filtering, detail review, evidence download, and status updates.
- Admin dashboard with live status counts, assignment totals, officer workloads, status chart, and recent reports.
- Admin assignment of cases to officers and Django Admin record management.
- Responsive navigation, a persistent light/dark theme toggle, and an in-app help panel.

## Built with

Python, Django, SQLite, HTML, CSS, and JavaScript. No external frontend framework or chart service is required.

## Run locally

Requires Python 3.12 or newer and pip. From the extracted project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Register a citizen account through the site. Sign in to Django Admin with the superuser to create officer accounts and set their role to **Officer**. Admin dashboard access requires an account with the **Admin** role.

## Roles

| Role | Access |
| --- | --- |
| Citizen | Submit reports, attach evidence, and follow their own report history. |
| Officer | Review reports assigned to them and record status updates. |
| Admin | View system-wide statistics, assign reports, review workload, and manage records. |

## Data and security notes

The local SQLite database and uploaded evidence are excluded from Git. The project uses local development settings and placeholder configuration; configure secrets, hosts, HTTPS, secure file storage/scanning, audit controls, backups, privacy and legal safeguards, and deployment settings before any production use. Treat evidence as sensitive and use synthetic data for demonstrations.

## GitHub checklist

- Keep `.venv/`, `db.sqlite3`, uploaded `media/`, and environment files out of commits (covered by `.gitignore`).
- Use only synthetic demonstration records and screenshots.
- Replace this section with screenshots captured from a running local demo before publishing; do not use mockups as product screenshots.
- Review settings and remove any real user data before pushing.

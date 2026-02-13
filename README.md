# NextGen Junior College – Student Management System

This is a Django-based web application for managing **intermediate college students** for **NextGen Junior College**.

It provides:

- A **landing page** with a scrolling college name banner.
- **College management (admin)** access via the Django admin (`/admin/`) with full control over student data.
- **Student registration and login** using **Roll Number** and **Date of Birth**.
- Student **dashboard** to view:
  - Personal details
  - Course and year
  - Hostel/Day scholar status
  - Fee summary (total, paid, remaining)
  - Subject-wise marks and results (once entered by management)

## Tech stack

- Python
- Django (templates + Bootstrap for UI)
- SQLite (default) – can be switched to MySQL

> Note: You can later configure MySQL in `nextgen_college/settings.py` if you prefer, by changing the `DATABASES` setting.

## Quick start

1. Create and activate virtual environment (already set up if you use `.venv`):

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run migrations:

```bash
python manage.py migrate
```

4. Create superuser for **college management** (already created in this template as `nextgen` / `nextgen@143` if you run the provided command; see below).

5. Start development server:

```bash
python manage.py runserver
```

Visit:

- Landing page: `http://127.0.0.1:8000/`
- College management (admin): `http://127.0.0.1:8000/admin/`


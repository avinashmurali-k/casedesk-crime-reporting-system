CRIME REPORTING SYSTEM - LOCAL SETUP

This package contains the Django project source code. It excludes the virtual environment, local database, and user-uploaded media.

1. Extract the ZIP and open the folder in VS Code.
2. In PowerShell:
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
3. Open http://127.0.0.1:8000/

Register citizen accounts from the site. Create Officer/Admin accounts in Django Admin and set their Role.
Evidence uploads accept JPG/JPEG/PNG/PDF, max 5 MB each.
This is a local coursework prototype. Do not use real sensitive information.

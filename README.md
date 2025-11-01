# Credit Approval System (Django)

This project implements the backend assignment: a credit approval system.

This project runs the Loan API in Docker.

Build and run:

1. Ensure no other service (e.g. Django runserver) is using port 8001.
2. From the project root run:

   ```
   docker-compose up --build
   ```

3. Open interactive docs:

   ```
   http://localhost:8001/docs
   ```

Notes:

- The server binds to HOST/PORT environment variables (defaults to 0.0.0.0:8001).
- If you want to run locally without Docker, install requirements.txt and run:

  ```
  python run_server.py
  ```

- To stop containers:

  ```
  docker-compose down
  ```

Quick start (local, development):

1. Create a virtual environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

2. Run migrations and load initial data

```powershell
python manage.py migrate
python manage.py load_initial_data
```

3. Run server

```powershell
python manage.py runserver
```

API endpoints (prefixed with `/api/`):

- POST `/api/register/` - register a customer
- POST `/api/check-eligibility/` - check loan eligibility
- POST `/api/create-loan/` - create a loan if eligible
- GET `/api/view-loan/<loan_id>/` - view a loan
- GET `/api/view-loans/<customer_id>/` - list active loans for a customer

Docker (development):

```powershell
docker compose up --build
```

Notes

- The project uses PostgreSQL in `docker-compose.yml`.
- There is a management command `load_initial_data` to import the provided `customer_data.xlsx` and `loan_data.xlsx`.
- There are minimal unit tests in `credits/tests.py`. Run them with `python manage.py test`.

## Git / GitHub setup

To add the repository remote and push your code to GitHub (once you have created the GitHub repo at:
https://github.com/vamsi-lpu18/alemeno_project.git):

Recommended (automatic helper)

1. From the project root, make the script executable and run it:
   On Git Bash / WSL / Linux / macOS:
   chmod +x git_setup.sh
   ./git_setup.sh
   The script will:
   - initialize git if needed,
   - add remote origin (will not overwrite an existing origin),
   - create an initial commit if there are uncommitted files,
   - instruct you how to push.

Manual commands

1. If you prefer to run commands manually (PowerShell / CMD / Git Bash), run:
   git init
   git remote add origin https://github.com/vamsi-lpu18/alemeno_project.git
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git push -u origin main

Notes

- If 'origin' already exists, the helper script will not overwrite it. To overwrite:
  git remote set-url origin https://github.com/vamsi-lpu18/alemeno_project.git
  then push:
  git push -u origin main
- Ensure you have the proper access to the GitHub repository (SSH keys or HTTPS credentials).
- If you want me to prepare the repository (commit files and create a pushable bundle), say so and I will generate the necessary commit/patch steps you can run locally.

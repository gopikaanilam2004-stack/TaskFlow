# TaskFlow

A simple task manager built with **Flask** and **SQLite**, packaged with **Docker**.
Built as a Cloud & DevOps portfolio project.

**Features:** add, view, edit, complete and delete tasks.

## Project structure

```
taskflow/
├── app.py                 # The whole backend (routes + database logic)
├── requirements.txt       # Python dependencies (Flask, gunicorn)
├── Dockerfile             # Instructions to build the container image
├── .dockerignore          # Files kept OUT of the Docker image
├── .gitignore             # Files kept OUT of Git
├── README.md              # This file
├── templates/             # HTML pages (Jinja2)
│   ├── base.html          #   Shared layout: header, footer, CSS link
│   ├── index.html         #   Home page: add form + task list
│   ├── edit.html          #   Edit a task
│   └── 404.html           #   "Task not found" page
├── static/
│   └── style.css          # All styling
└── tests/
    └── test_app.py        # Automated tests (built-in unittest)
```

## What each important file does

| File | Purpose |
|---|---|
| `app.py` | Flask app. Defines the routes (`/`, `/add`, `/edit/<id>`, `/toggle/<id>`, `/delete/<id>`, `/health`), creates the SQLite table on startup, and reads the database location from the `DATABASE_PATH` environment variable. |
| `templates/base.html` | Layout every page extends, so the header/footer are written once. |
| `templates/index.html` | Shows the add-task form and the list of tasks with Complete / Edit / Delete buttons. |
| `templates/edit.html` | Form pre-filled with the task title for editing. |
| `static/style.css` | Clean, responsive styling. No CSS framework needed. |
| `requirements.txt` | Flask is the web framework. gunicorn is the production server used inside Docker (Flask's built-in server is for development only). |
| `Dockerfile` | Builds a small image: installs dependencies, copies the app, runs as a non-root user, stores the database in `/data`, and defines a health check. |
| `.dockerignore` | Keeps the image small and stops local data/tests/secrets being copied in. |
| `tests/test_app.py` | 8 tests covering every feature. Uses only Python's standard library. Will run later in GitHub Actions. |
| `/health` route | Returns `{"status": "ok"}`. Used later by Docker, K3s probes and load balancers. |

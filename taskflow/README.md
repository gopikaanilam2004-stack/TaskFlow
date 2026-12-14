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

## Run locally (without Docker)

```bash
python -m venv venv
source venv/bin/activate        # Windows (Git Bash): source venv/Scripts/activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Run with Docker

```bash
# Build the image
docker build -t taskflow:latest .

# Run it, keeping the database in a named volume so tasks survive restarts
docker run -d --name taskflow -p 5000:5000 -v taskflow-data:/data taskflow:latest
```

Open http://localhost:5000

Useful commands:

```bash
docker ps                      # is it running? (STATUS shows "healthy" after ~30s)
docker logs taskflow           # view logs
docker stop taskflow && docker rm taskflow
```

## Test the application

**Automated tests:**

```bash
python -m unittest discover tests -v
```

You should see `Ran 8 tests ... OK`.

**Manual checklist** (at http://localhost:5000):

1. Add a task -> it appears at the top of the list.
2. Click **Edit**, change the text, **Save Changes** -> the title updates.
3. Click **Complete** -> the task is struck through and moves to the bottom. Click **Undo** to reverse it.
4. Click **Delete** -> the task disappears.
5. Try adding an empty task -> an error message is shown.
6. Visit `/health` -> returns `{"status":"ok"}`.
7. Persistence check (Docker): add a task, then `docker restart taskflow` -> the task is still there.

## Notes for the AWS / K3s stage

- SQLite is a single file, so run **one replica** of the app and mount a persistent volume at `/data` (a PersistentVolumeClaim in K3s).
- The container listens on port **5000**.
- Use `/health` for readiness and liveness probes.
- Image flow: GitHub Actions builds the image -> pushes to Amazon ECR -> EC2 (K3s) pulls it.

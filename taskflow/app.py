"""TaskFlow - a simple task manager built with Flask and SQLite."""

import os
import sqlite3

from flask import Flask, g, redirect, render_template, request, url_for

app = Flask(__name__)

# Where the SQLite file lives. Overridable so Docker/K3s can point it at a volume.
DATABASE = os.environ.get("DATABASE_PATH", os.path.join(app.root_path, "data", "tasks.db"))

MAX_TITLE_LENGTH = 200


# ---------- Database helpers ----------

def get_db():
    """Open one database connection per request and reuse it."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tasks table if it does not exist yet."""
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    with sqlite3.connect(DATABASE) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT    NOT NULL,
                completed  INTEGER NOT NULL DEFAULT 0,
                created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def clean_title(raw):
    """Trim whitespace and enforce the length limit. Returns None if invalid."""
    title = (raw or "").strip()
    if not title or len(title) > MAX_TITLE_LENGTH:
        return None
    return title


# ---------- Routes ----------

@app.route("/")
def index():
    """View all tasks (pending first, then completed)."""
    tasks = get_db().execute(
        "SELECT * FROM tasks ORDER BY completed ASC, id DESC"
    ).fetchall()
    error = request.args.get("error")
    return render_template("index.html", tasks=tasks, error=error)


@app.route("/add", methods=["POST"])
def add_task():
    """Add a new task."""
    title = clean_title(request.form.get("title"))
    if title is None:
        return redirect(url_for("index", error="Task title is required (max 200 characters)."))
    db = get_db()
    db.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    """Show the edit form (GET) or save the new title (POST)."""
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        return render_template("404.html"), 404

    if request.method == "POST":
        title = clean_title(request.form.get("title"))
        if title is None:
            return render_template(
                "edit.html", task=task, error="Task title is required (max 200 characters)."
            )
        db.execute("UPDATE tasks SET title = ? WHERE id = ?", (title, task_id))
        db.commit()
        return redirect(url_for("index"))

    return render_template("edit.html", task=task, error=None)


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    """Mark a task completed, or back to pending."""
    db = get_db()
    db.execute(
        "UPDATE tasks SET completed = CASE completed WHEN 0 THEN 1 ELSE 0 END WHERE id = ?",
        (task_id,),
    )
    db.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    """Delete a task."""
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Simple health check - used later by Docker, K3s and load balancers."""
    return {"status": "ok"}, 200


# Make sure the table exists whenever the app starts (python app.py or gunicorn).
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

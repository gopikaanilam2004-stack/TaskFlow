"""Basic tests using only Python's built-in unittest (no extra dependencies).

Run from the project root:  python -m unittest discover tests -v
"""
import os
import sys
import tempfile
import unittest

# Point the app at a throwaway database BEFORE importing it
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_PATH"] = os.path.join(_tmp, "test.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as taskflow  # noqa: E402


class TaskFlowTests(unittest.TestCase):
    def setUp(self):
        taskflow.app.config["TESTING"] = True
        self.client = taskflow.app.test_client()
        with taskflow.sqlite3.connect(taskflow.DATABASE) as conn:
            conn.execute("DELETE FROM tasks")

    def _first_id(self):
        with taskflow.sqlite3.connect(taskflow.DATABASE) as conn:
            return conn.execute("SELECT id FROM tasks").fetchone()[0]

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json(), {"status": "ok"})

    def test_empty_list(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"No tasks yet", r.data)

    def test_add_and_view(self):
        self.client.post("/add", data={"title": "Learn Docker"})
        r = self.client.get("/")
        self.assertIn(b"Learn Docker", r.data)

    def test_empty_title_rejected(self):
        r = self.client.post("/add", data={"title": "   "}, follow_redirects=True)
        self.assertIn(b"Task title is required", r.data)

    def test_edit(self):
        self.client.post("/add", data={"title": "Old"})
        tid = self._first_id()
        self.client.post(f"/edit/{tid}", data={"title": "New"})
        self.assertIn(b"New", self.client.get("/").data)

    def test_toggle_complete(self):
        self.client.post("/add", data={"title": "Finish project"})
        tid = self._first_id()
        self.client.post(f"/toggle/{tid}")
        self.assertIn(b'class="task done"', self.client.get("/").data)
        self.client.post(f"/toggle/{tid}")
        self.assertNotIn(b'class="task done"', self.client.get("/").data)

    def test_delete(self):
        self.client.post("/add", data={"title": "Temp"})
        tid = self._first_id()
        self.client.post(f"/delete/{tid}")
        self.assertNotIn(b"Temp", self.client.get("/").data)

    def test_edit_missing_task_404(self):
        self.assertEqual(self.client.get("/edit/9999").status_code, 404)


if __name__ == "__main__":
    unittest.main()

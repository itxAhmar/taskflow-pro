"""Regression tests: public registration must never create an admin."""
import json
import os
import sys
import tempfile
import unittest

_tmp = tempfile.mkdtemp()
os.environ["TASKFLOW_DB_PATH"] = os.path.join(_tmp, "database.json")
os.environ["SECRET_KEY"] = "test-secret-key"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as taskflow  # noqa: E402


class RegistrationPrivilegeTest(unittest.TestCase):
    def setUp(self):
        taskflow.app.config["TESTING"] = True
        with open(os.environ["TASKFLOW_DB_PATH"], "w") as f:
            json.dump({"users": []}, f)
        self.client = taskflow.app.test_client()

    def test_is_admin_true_still_creates_normal_user(self):
        resp = self.client.post("/register", json={
            "username": "attacker", "email": "a@example.com",
            "password": "password123", "is_admin": True, "role": "admin",
        })
        self.assertEqual(resp.status_code, 200)
        stored = taskflow.db.get_user("attacker")
        self.assertIsNotNone(stored)
        self.assertEqual(stored["role"], "user")

        login = self.client.post("/login", json={
            "username": "attacker", "password": "password123"})
        self.assertEqual(login.get_json()["role"], "user")

        # Admin endpoints must reject this normal user.
        self.assertEqual(self.client.get("/api/admin/users").status_code, 403)
        self.assertEqual(self.client.get("/api/admin/stats").status_code, 403)
        self.assertEqual(
            self.client.delete("/api/admin/users/attacker").status_code, 403)
        admin_page = self.client.get("/admin")
        self.assertIn(admin_page.status_code, (302, 403))


if __name__ == "__main__":
    unittest.main()

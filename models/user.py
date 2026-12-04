import json
import uuid
from datetime import datetime

from werkzeug.security import generate_password_hash, check_password_hash


def verify_password(stored, provided):
    """Check a password against a stored hash (or legacy plaintext).

    Returns (ok, needs_upgrade): needs_upgrade is True when the stored
    value was legacy plaintext and should be re-hashed on login.
    """
    if not stored:
        return False, False
    if stored.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(stored, provided), False
    return stored == provided, stored == provided


class User:
    def __init__(self, username, email, password, role="user"):
        self.username = username
        self.email = email
        self.password = password
        self.role = role
        self.created_at = datetime.now().isoformat()
        self.tasks = []
        self.is_active = True

    def set_password(self, plain_password):
        """Hash and store a new password (Werkzeug scrypt)."""
        self.password = generate_password_hash(plain_password)

    def to_dict(self):
        return {
            "username": self.username,
            "email": self.email,
            "password": self.password,
            "role": self.role,
            "created_at": self.created_at,
            "tasks": self.tasks,
            "is_active": self.is_active
        }

    @classmethod
    def from_dict(cls, data):
        user = cls(
            username=data["username"],
            email=data["email"],
            password=data["password"],
            role=data.get("role", "user")
        )
        user.created_at = data.get("created_at", datetime.now().isoformat())
        user.tasks = data.get("tasks", [])
        user.is_active = data.get("is_active", True)
        return user

    def add_task(self, task):
        self.tasks.append(task.to_dict())
        return True

    def get_tasks(self):
        return self.tasks

    def __str__(self):
        return f"User({self.username}, {self.role})"

    def __repr__(self):
        return self.__str__()

import uuid
from datetime import datetime

class Task:
    STATUS_CHOICES = ["pending", "in_progress", "completed", "cancelled"]
    PRIORITY_CHOICES = ["low", "medium", "high", "urgent"]

    def __init__(self, title, description="", priority="medium", due_date=None):
        self.id = str(uuid.uuid4())[:8]
        self.title = title
        self.description = description
        self.priority = priority
        self.status = "pending"
        self.due_date = due_date
        self.created_at = datetime.now().isoformat()
        self.completed_at = None
        self._comments = []

    @property
    def comments(self):
        return self._comments.copy()

    def add_comment(self, comment, author):
        self._comments.append({
            "text": comment,
            "author": author,
            "timestamp": datetime.now().isoformat()
        })

    def update_status(self, new_status):
        if new_status in self.STATUS_CHOICES:
            self.status = new_status
            if new_status == "completed":
                self.completed_at = datetime.now().isoformat()
            return True
        return False

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "due_date": self.due_date,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "comments": self._comments
        }

    @classmethod
    def from_dict(cls, data):
        task = cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=data.get("priority", "medium"),
            due_date=data.get("due_date")
        )
        task.id = data.get("id", task.id)
        task.status = data.get("status", "pending")
        task.created_at = data.get("created_at", datetime.now().isoformat())
        task.completed_at = data.get("completed_at")
        task._comments = data.get("comments", [])
        return task

    def __str__(self):
        return f"Task({self.id}: {self.title} [{self.status}])"

    def __repr__(self):
        return self.__str__()

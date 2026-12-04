from .user import User

class Admin(User):
    def __init__(self, username, email, password):
        super().__init__(username, email, password, role="admin")
        self.permissions = ["manage_users", "view_all_tasks", "delete_any_task", "system_stats"]

    def to_dict(self):
        data = super().to_dict()
        data["permissions"] = self.permissions
        return data

    @classmethod
    def from_dict(cls, data):
        admin = cls(
            username=data["username"],
            email=data["email"],
            password=data["password"]
        )
        admin.created_at = data.get("created_at")
        admin.tasks = data.get("tasks", [])
        admin.is_active = data.get("is_active", True)
        return admin

    def get_all_users(self, db_manager):
        return db_manager.get_all_users()

    def delete_user(self, db_manager, username):
        return db_manager.delete_user(username)

    def get_system_stats(self, db_manager):
        users = db_manager.get_all_users()
        total_users = len(users)
        total_tasks = sum(len(u.get("tasks", [])) for u in users)
        active_users = sum(1 for u in users if u.get("is_active", True))

        return {
            "total_users": total_users,
            "total_tasks": total_tasks,
            "active_users": active_users,
            "admin_count": sum(1 for u in users if u.get("role") == "admin")
        }

    def __str__(self):
        return f"Admin({self.username})"

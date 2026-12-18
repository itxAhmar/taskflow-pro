from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from functools import wraps
import json
import os
import secrets
from datetime import datetime

from models.user import User, verify_password
from models.admin import Admin
from models.task import Task

__version__ = "1.1.0"

app = Flask(__name__)
# Secret key comes from the environment in production. Without it, an
# ephemeral per-process key is generated for local development only
# (sessions reset on restart) — never a known constant. In production
# (APP_ENV=production or FLASK_ENV=production) SECRET_KEY is required.
_secret = os.environ.get('SECRET_KEY')
if not _secret:
    if os.environ.get('APP_ENV') == 'production' or os.environ.get('FLASK_ENV') == 'production':
        raise RuntimeError('SECRET_KEY environment variable is required in production')
    _secret = secrets.token_hex(32)
app.secret_key = _secret
app.config.setdefault('SESSION_COOKIE_HTTPONLY', True)
app.config.setdefault('SESSION_COOKIE_SAMESITE', 'Lax')

# ============ JSON Database Manager (OOP) ============
class JSONDatabase:
    def __init__(self, filepath='data/database.json'):
        self.filepath = filepath
        self._ensure_file()

    def _ensure_file(self):
        _dir = os.path.dirname(self.filepath)
        if _dir:
            os.makedirs(_dir, exist_ok=True)
        if not os.path.exists(self.filepath):
            self._save_data({"users": []})

    def _load_data(self):
        with open(self.filepath, 'r') as f:
            return json.load(f)

    def _save_data(self, data):
        with open(self.filepath, 'w') as f:
            json.dump(data, f, indent=4)

    def get_all_users(self):
        return self._load_data()["users"]

    def get_user(self, username):
        users = self.get_all_users()
        for user_data in users:
            if user_data["username"] == username:
                return user_data
        return None

    def save_user(self, user_obj):
        data = self._load_data()
        users = data["users"]

        for i, u in enumerate(users):
            if u["username"] == user_obj.username:
                users[i] = user_obj.to_dict()
                break
        else:
            users.append(user_obj.to_dict())

        self._save_data(data)
        return True

    def delete_user(self, username):
        data = self._load_data()
        data["users"] = [u for u in data["users"] if u["username"] != username]
        self._save_data(data)
        return True

# Initialize database
db = JSONDatabase(os.environ.get('TASKFLOW_DB_PATH', 'data/database.json'))

# ============ Decorators ============
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        user_data = db.get_user(session['username'])
        if not user_data or user_data.get('role') != 'admin':
            if request.path.startswith('/api/'):
                return jsonify({"success": False, "message": "Admin access required!"}), 403
            flash('Admin access required!', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ============ Routes ============
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username')
        password = data.get('password')

        user_data = db.get_user(username)
        ok, needs_upgrade = verify_password(user_data['password'], password) if user_data else (False, False)
        if user_data and ok:
            if needs_upgrade:
                # Migrate a legacy plaintext password to a hash on login.
                cls = Admin if user_data.get('role') == 'admin' else User
                user = cls.from_dict(user_data)
                user.set_password(password)
                db.save_user(user)
            session['username'] = username
            session['role'] = user_data['role']
            return jsonify({
                "success": True,
                "role": user_data['role'],
                "redirect": url_for('admin_dashboard' if user_data['role'] == 'admin' else 'dashboard')
            })
        return jsonify({"success": False, "message": "Invalid credentials!"}), 401

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = (data.get('username') or '').strip()
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''
        # SECURITY: public registration NEVER grants admin. Any
        # client-supplied role/is_admin field is ignored; the server
        # always assigns the normal "user" role. Admins are created
        # only out-of-band by the project owner.
        if not username or not email or not password:
            return jsonify({"success": False, "message": "All fields are required!"}), 400
        if len(password) < 8:
            return jsonify({"success": False, "message": "Password must be at least 8 characters!"}), 400

        if db.get_user(username):
            return jsonify({"success": False, "message": "Username already exists!"}), 400

        user = User(username, email, password, role="user")
        user.set_password(password)

        db.save_user(user)
        return jsonify({"success": True, "message": "Registration successful!"})

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ============ User Routes ============
@app.route('/dashboard')
@login_required
def dashboard():
    user_data = db.get_user(session['username'])
    return render_template('user_dashboard.html', user=user_data)

@app.route('/api/tasks', methods=['GET', 'POST'])
@login_required
def tasks():
    username = session['username']

    if request.method == 'POST':
        data = request.get_json()
        task = Task(
            title=data['title'],
            description=data.get('description', ''),
            priority=data.get('priority', 'medium'),
            due_date=data.get('due_date')
        )

        user_data = db.get_user(username)
        user = User.from_dict(user_data)
        user.add_task(task)
        db.save_user(user)

        return jsonify({"success": True, "task": task.to_dict()})

    user_data = db.get_user(username)
    return jsonify({"tasks": user_data.get('tasks', [])})

@app.route('/api/tasks/<task_id>', methods=['PUT', 'DELETE'])
@login_required
def task_detail(task_id):
    username = session['username']
    user_data = db.get_user(username)
    user = User.from_dict(user_data)

    if request.method == 'DELETE':
        user.tasks = [t for t in user.tasks if t['id'] != task_id]
        db.save_user(user)
        return jsonify({"success": True})

    data = request.get_json()
    for task in user.tasks:
        if task['id'] == task_id:
            task_obj = Task.from_dict(task)
            task_obj.update_status(data.get('status', task['status']))
            idx = user.tasks.index(task)
            user.tasks[idx] = task_obj.to_dict()
            db.save_user(user)
            return jsonify({"success": True, "task": task_obj.to_dict()})

    return jsonify({"success": False, "message": "Task not found"}), 404

# ============ Admin Routes ============
@app.route('/admin')
@admin_required
def admin_dashboard():
    admin_data = db.get_user(session['username'])
    admin = Admin.from_dict(admin_data)
    stats = admin.get_system_stats(db)
    users = admin.get_all_users(db)
    return render_template('admin_dashboard.html', stats=stats, users=users)

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_users():
    admin_data = db.get_user(session['username'])
    admin = Admin.from_dict(admin_data)
    return jsonify({"users": admin.get_all_users(db)})

@app.route('/api/admin/users/<username>', methods=['DELETE'])
@admin_required
def admin_delete_user(username):
    admin_data = db.get_user(session['username'])
    admin = Admin.from_dict(admin_data)
    success = admin.delete_user(db, username)
    return jsonify({"success": success})

@app.route('/api/admin/stats')
@admin_required
def admin_stats():
    admin_data = db.get_user(session['username'])
    admin = Admin.from_dict(admin_data)
    return jsonify(admin.get_system_stats(db))

# ============ Error Handlers ============
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    # Debug mode is OFF by default; enable only with FLASK_DEBUG=1.
    app.run(debug=os.environ.get('FLASK_DEBUG', '0') == '1', port=5000)

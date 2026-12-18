# TaskFlow Pro

**Version 1.1.0** · Built by Muhammad Ahmar

A clean, modern task manager web app with user and admin dashboards — built with
Flask and a JSON-file database, styled with a "ChatGPT deep purple / violet" UI:
a deep violet gradient with a glassy glowing orb, rounded glassy cards, white
pill primary buttons, and self-hosted Font Awesome icons. The palette IS the
brand — one exact 5-colour story used everywhere and shown as a swatch strip
in the footer of every page: `#12041f` (deep violet-black) · `#2a0a4a` (dark
violet) · `#7c3aed` (violet) · `#a855f7` (bright purple) · `#f3e8ff`
(lavender-white).

## Features

- **Authentication** — register / login with session-based auth; passwords are
  hashed with Werkzeug scrypt (legacy plaintext passwords auto-upgrade on login).
- **User dashboard** — create, list, complete and delete tasks; priorities
  (low / medium / high / urgent), due dates, descriptions and live stats
  (total / pending / completed).
- **Admin dashboard** — system stats (total users, total tasks, active users,
  admin count), user distribution, task completion overview, and a full users
  table with delete.
- **Task model** — status workflow (pending / in progress / completed /
  cancelled), priorities, due dates and comments support in the model.
- **Design** — deep purple gradient background with a glassy glowing orb
  (CSS radial-gradient, no drifting blobs), rounded 16px glassy cards, white
  pill "Get Started"-style primary buttons, purple glow on active elements.
  The dashboard is a virtual fitting-room board: floating glass task cards
  on a central stage, category pills on top (All / To Do / Doing / Done)
  that filter the board live, a bottom selection bar showing the clicked
  task with its details and actions, and a giant outlined "FLOW" word
  behind the board (and behind the login hero). Tasks sit in a 3-column
  kanban grid, each card with a coloured left-edge stripe for its status
  (violet = to do, bright purple = in progress, lavender-white = done).
  A 5-colour palette swatch strip in the footer of every page shows the
  exact palette in order. Icons are Font Awesome, self-hosted under
  `static/vendor/fontawesome/` — no CDN required.

## Tech Stack

- Python 3.12, Flask 3.0.0, Werkzeug 3.0.1
- JSON-file database (`data/database.json`), OOP models (`User` / `Admin` / `Task`)
- Jinja2 templates, vanilla JS (`fetch` API), Font Awesome 6 (self-hosted)

## How to Run

### Windows

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY = "a-long-random-secret"
python app.py
```

### Apple / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="a-long-random-secret"
python app.py
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="a-long-random-secret"
python app.py
```

Then open http://localhost:5000 in your browser.

Notes: without `SECRET_KEY` an ephemeral development key is generated
(sessions reset on restart); with `APP_ENV=production` (or
`FLASK_ENV=production`) `SECRET_KEY` is required and the app refuses to
start without it. Debug mode is off by default; set `FLASK_DEBUG=1` only
for local development.

Run the security regression tests with:

```bash
python -m unittest discover -s tests -v
```

## Demo Accounts

| Role  | Username | Password |
|-------|----------|----------|
| Admin | `admin`  | `admin123` |
| User  | `user1`  | `user123` |

(Login is by **username**, not email. The demo emails are
`admin@taskflow.com` and `user1@test.com`.)

## Security Notes

- Passwords are stored as Werkzeug **scrypt** hashes in `data/database.json` —
  never in plaintext. New registrations are hashed, and any legacy plaintext
  password is re-hashed automatically on the next successful login.
- The Flask secret key comes from the `SECRET_KEY` environment variable.
  There is no known fallback constant: without it an ephemeral per-process
  key is used for local development, and production mode requires it.
- Public registration always creates a normal **user** account. Any
  client-supplied `is_admin`/`role` field is ignored, and every admin
  endpoint checks the stored role server-side.
- Debug mode is **off** by default and only turns on with `FLASK_DEBUG=1`.
- Demo credentials above are for local demo use only — change them before any
  public deployment.

## Project Structure

```
TaskFlow-Pro/
├── app.py                  # Flask app, routes, JSON database manager
├── models/
│   ├── user.py             # User model + password hashing helpers
│   ├── admin.py            # Admin model (permissions, system stats)
│   └── task.py             # Task model (status, priority, comments)
├── data/
│   └── database.json       # Seeded demo users (hashed passwords)
├── templates/              # login, register, user/admin dashboards, 404
├── static/
│   ├── css/                # glass.css (design system), taskflow.css
│   └── vendor/fontawesome/ # self-hosted Font Awesome 6
└── requirements.txt
```

---

Built by Muhammad Ahmar — https://github.com/itxAhmar

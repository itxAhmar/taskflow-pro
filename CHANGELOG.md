# Changelog

## 1.1.0 — 2026-12-18

### Security
- Fixed privilege escalation: public registration no longer accepts an
  `is_admin`/`role` field — the server always assigns the normal `user`
  role, and the "Register as Admin" checkbox was removed.
- Admin API endpoints return `403` for non-admin users (admin checks were
  already enforced server-side on every admin route).
- Removed the known `dev-only-change-me` secret fallback: an ephemeral
  per-process key is used in development, and `SECRET_KEY` is required
  when `APP_ENV=production` or `FLASK_ENV=production`.
- Registration now validates required fields and a minimum 8-character
  password.

### Added
- Regression test (`tests/test_security.py`) proving that registering
  with `is_admin: true` creates a normal user who is rejected by the
  admin endpoints.
- README setup instructions ordered Windows → Apple/macOS → Linux.

Built by Muhammad Ahmar.

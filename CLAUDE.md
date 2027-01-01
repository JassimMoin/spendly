# CLAUDE.md

## Project overview

Spendly is a lightweight personal expense tracker (amounts in rupees, ₹) built with Flask and SQLite. It is a teaching project built step by step, so unfinished parts are intentional.

---

## Architecture
```
spendly/
├── app.py                # All routes — single file, no blueprints
├── database/
│   ├── db.py             # SQLite helpers: get_db(), init_db(), seed_db(), create_user(), authenticate_user()
│   └── queries.py        # Read-only queries for the profile page
├── tests/                # pytest tests
├── templates/
│   ├── base.html         # Shared layout — all templates must extend this
│   └── *.html            # One template per page
├── static/
│   ├── css/
│   │   └── style.css     # Global styles, colours and fonts as CSS variables
│   └── js/
│       └── main.js       # Vanilla JS only
└── requirements.txt
```

**Where things belong:**
- New routes → `app.py` only, no blueprints
- DB logic → `database/db.py`, with profile page read queries in `database/queries.py`, never inline in routes
- New pages → new `.html` file extending `base.html`
- Page-specific styles → new `.css` file, not inline `<style>` tags
- Page-specific scripts → the `scripts` block of that template

---

## Code style

- Python: PEP 8, snake_case for all variables and functions
- Templates: Jinja2 with `url_for()` for every internal link — never hardcode URLs
- Route functions: one responsibility only — fetch data, render template, done
- DB queries: always use parameterized queries (`?` placeholders) — never f-strings in SQL
- Error handling: use `abort()` for HTTP errors, not bare `return "error string"`

---

## Tech constraints

- **Flask only** — no FastAPI, no Django, no other web frameworks
- **SQLite only** — no PostgreSQL, no SQLAlchemy ORM, no external DB
- **Vanilla JS only** — no React, no jQuery, no npm packages
- **No new pip packages** — work within `requirements.txt` as-is unless explicitly told otherwise
- Python 3.10+ assumed — f-strings and `match` statements are fine

---

## Commands

This project is used on both Windows and Mac. Check the operating system first, then always use the venv's Python by its path. Never use plain `python`, `python3`, `pip` or `pytest`, because they may open a different Python.

- **Windows:** `venv/Scripts/python.exe`
- **Mac:** `venv/bin/python`

```bash
# Setup on Windows
py -3.12 -m venv venv
venv/Scripts/python.exe -m pip install -r requirements.txt

# Setup on Mac
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt

# The commands below are for Windows. On Mac, use venv/bin/python instead.

# Run dev server (port 5001)
venv/Scripts/python.exe app.py

# Run all tests
venv/Scripts/python.exe -m pytest

# Run a specific test file
venv/Scripts/python.exe -m pytest tests/test_foo.py

# Run a specific test by name
venv/Scripts/python.exe -m pytest -k "test_name"

# Run tests with output visible
venv/Scripts/python.exe -m pytest -s
```

Tests live in `tests/`.

---

## Implemented vs stub routes

| Route | Status |
|---|---|
| `GET /` | Implemented — renders `landing.html`, redirects signed-in users to `/profile` |
| `GET /register` | Implemented — renders `register.html` |
| `POST /register` | Implemented — creates the account, redirects to `/login` |
| `GET /login` | Implemented — renders `login.html` |
| `POST /login` | Implemented — signs the user in, redirects to `/profile` |
| `GET /terms` | Implemented — renders `terms.html` |
| `GET /privacy` | Implemented — renders `privacy.html` |
| `GET /logout` | Implemented — clears the session, redirects to `/` |
| `GET /profile` | Implemented — renders `profile.html` with the signed-in user's data from the database, signed-out users go to `/login` |
| `GET /expenses/add` | Stub — Step 7 |
| `GET /expenses/<id>/edit` | Stub — Step 8 |
| `GET /expenses/<id>/delete` | Stub — Step 9 |

**Do not implement a stub route unless the active task explicitly targets that step.**

---

## Warnings and things to avoid

- **Never use raw string returns for stub routes** once a step is implemented — always render a template
- **Never hardcode URLs** in templates — always use `url_for()`
- **Never put DB logic in route functions** — it belongs in `database/db.py` or `database/queries.py`
- **Never install new packages** mid-feature without flagging it — keep `requirements.txt` in sync
- **Never use JS frameworks** — the frontend is intentionally vanilla
- **`database/db.py` provides `get_db()`, `init_db()`, `seed_db()`, `create_user()` and `authenticate_user()`** — `init_db()` and `seed_db()` run at app startup; do not assume other helpers exist until the step that implements them
- **FK enforcement is manual** — SQLite foreign keys are off by default; `get_db()` must run `PRAGMA foreign_keys = ON` on every connection
- The app runs on **port 5001**, not the Flask default 5000 — don't change this

---

## Commit messages

Use an area prefix and a lowercase summary, e.g. `landing: add privacy policy page and route`.
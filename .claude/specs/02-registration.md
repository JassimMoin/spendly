# Spec: Registration

## Overview
Make the existing sign-up form work. `GET /register` already renders
`register.html`, but submitting it returns 405. This step accepts the form,
validates it, stores a new user with a hashed password and sends the visitor
to the sign-in page. It is the first feature that writes user data, and login
and everything behind it depend on having real accounts.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`)

## Routes
No new paths. One existing route gains a method:
- `GET /register` — show the sign-up form — public (already implemented)
- `POST /register` — validate the form and create the account — public

## Database changes
No schema changes. `users` in `database/db.py` already has `name`, `email`
(UNIQUE), `password_hash` and `created_at`.

Add one helper to `database/db.py`:
- `create_user(name, email, password)` — hashes the password, inserts the row
  and returns the new user id. Returns `None` if the email is already
  registered (catch `sqlite3.IntegrityError` from the UNIQUE constraint).

## Templates
- **Create:** none
- **Modify:**
  - `templates/register.html` — form action uses `url_for('register')`; keep
    the entered name and email after an error (never the password)
  - `templates/login.html` — show "Account created. Please sign in." when the
    URL has `?registered=1`

## Files to change
- `app.py`
- `database/db.py`
- `templates/register.html`
- `templates/login.html`
- `static/css/style.css` — style for the success message

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- DB logic stays in `database/db.py`, never in the route
- Use `url_for()` for internal links and redirects
- Trim `name` and `email`, and lowercase `email`, before validating and saving.
  Do not trim the password
- Validate on the server, not only with HTML attributes:
  - all three fields are required
  - email contains `@` with text on both sides
  - password is at least 8 characters
- On a validation error or duplicate email, re-render `register.html` with a
  message in `error` and status 400
- On success, redirect to `url_for('login', registered=1)`
- Do not log the user in, add sessions or set a secret key. Do not implement
  `POST /login` or any stub route
- `CLAUDE.md` will be out of date after this step (route table and the
  "GET only" warning). Report the needed changes and ask before editing it

## Definition of done
- [ ] `GET /register` still shows the form
- [ ] Submitting valid details lands on the sign-in page with the success message
- [ ] The new user is in the `users` table with a hashed password
- [ ] Registering `demo@spendly.com` shows an "already registered" error and adds no row
- [ ] The same email in different capitals is also rejected
- [ ] A password under 8 characters shows an error and adds no row
- [ ] A name made only of spaces shows an error and adds no row
- [ ] After an error, name and email are still filled in and the password is empty
- [ ] `/login` opened without `?registered=1` shows no success message
- [ ] The app starts and runs without errors on port 5001

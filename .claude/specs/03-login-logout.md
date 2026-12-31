# Spec: Login and Logout

## Overview
Let a registered user sign in and out. `GET /login` already renders
`login.html`, but submitting it returns 405, and `/logout` is a placeholder.
This step checks the email and password against the `users` table, remembers
the user in Flask's signed session cookie and clears it on logout. The profile
and expense steps that follow need to know who is signed in.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, demo user)
- Step 2: Registration (`create_user()`, hashed passwords, `?registered=1`)

## Routes
No new paths. Two existing routes change:
- `GET /login` — show the sign-in form — public (already implemented)
- `POST /login` — check the credentials and start a session — public
- `GET /logout` — end the session and redirect to the landing page — public
  (replaces the stub; harmless if nobody is signed in)

## Database changes
No schema changes. `users` in `database/db.py` already has `email` (UNIQUE)
and `password_hash`.

Add one helper to `database/db.py`:
- `authenticate_user(email, password)` — looks the user up by email, checks
  the password with `check_password_hash` and returns the user row. Returns
  `None` if the email is unknown or the password is wrong.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — form action uses `url_for('login')`; keep the
    entered email after an error (never the password)
  - `templates/base.html` — when signed in, the navbar shows the user's name
    and a "Sign out" link instead of "Sign in" and "Get started"

## Files to change
- `app.py`
- `database/db.py`
- `templates/login.html`
- `templates/base.html`
- `static/css/style.css` — navbar user name, and keep "Sign out" visible on
  small screens (the 600px rule hides every nav link except `.nav-cta`)

## Files to create
None.

## New dependencies
No new dependencies. Sessions are built into Flask.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- DB logic stays in `database/db.py`, never in the route
- Use `url_for()` for internal links and redirects
- Set `app.secret_key` from the `SECRET_KEY` environment variable, with a
  clearly named development-only fallback so the app still runs without it
- Trim and lowercase `email`, as registration does. Do not trim the password
- Do not apply the 8-character minimum at login: the demo password `demo123`
  is shorter
- Missing fields, unknown email and wrong password all re-render `login.html`
  with status 400. Unknown email and wrong password show the same message,
  "Invalid email or password.", so it does not reveal which emails exist
- On success, call `session.clear()`, store `user_id` and `user_name`, and
  redirect to `url_for('landing')` (`/profile` is still a stub until Step 4)
- Logout calls `session.clear()` and redirects to `url_for('landing')`
- A signed-in user opening `/login` or `/register` is redirected to the
  landing page
- Do not implement any other stub route, add a login-required decorator,
  "remember me" or password reset
- `CLAUDE.md` will be out of date after this step (route table, the helper
  list and the "`/login` accepts GET only" warning). Report the needed changes
  and ask before editing it

## Definition of done
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on the home page
- [ ] While signed in, the navbar shows "Demo User" and "Sign out", not
      "Sign in" or "Get started"
- [ ] The navbar stays signed in after a page reload and on `/terms`
- [ ] A newly registered account can sign in
- [ ] The email in different capitals still signs in
- [ ] A wrong password and an unknown email show the same error
- [ ] After an error, the email is still filled in and the password is empty
- [ ] Opening `/login` or `/register` while signed in redirects to `/`
- [ ] "Sign out" returns to the home page with the signed-out navbar
- [ ] Opening `/logout` while signed out redirects to `/` without an error
- [ ] "Sign out" is visible on a screen narrower than 600px
- [ ] The app starts and runs without errors on port 5001

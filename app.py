import os

from flask import Flask, redirect, render_template, request, session, url_for

from database.db import authenticate_user, create_user, get_db, init_db, seed_db

# Used only when SECRET_KEY is not set. Never rely on it outside development
DEV_ONLY_SECRET_KEY = "dev-only-insecure-secret-key"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or DEV_ONLY_SECRET_KEY

# Make sure the database is ready before any route is used
with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    if "user_id" in session:
        return redirect(url_for("profile"))

    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    local_part, _, domain = email.partition("@")

    if not (name and email and password):
        error = "All fields are required."
    elif not (local_part and domain):
        error = "Enter a valid email address."
    elif len(password) < 8:
        error = "Password must be at least 8 characters."
    elif create_user(name, email, password) is None:
        error = "That email is already registered."
    else:
        return redirect(url_for("login", registered=1))

    return render_template(
        "register.html", error=error, name=name, email=email
    ), 400


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not (email and password):
        error = "All fields are required."
    elif (user := authenticate_user(email, password)) is None:
        error = "Invalid email or password."
    else:
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        return redirect(url_for("profile"))

    return render_template("login.html", error=error, email=email), 400


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    # Hardcoded sample data until Step 5 connects the database
    user = {
        "initials": "DU",
        "name": "Demo User",
        "email": "demo@spendly.com",
        "member_since": "December 2026",
    }
    stats = {
        "total_spent": 6488.00,
        "transaction_count": 8,
        "top_category": "Shopping",
    }
    transactions = [
        {"date": "27 Dec 2026", "description": "Dinner with friends", "category": "Food", "amount": 380.00},
        {"date": "23 Dec 2026", "description": "Gift wrapping", "category": "Other", "amount": 250.00},
        {"date": "19 Dec 2026", "description": "New shoes", "category": "Shopping", "amount": 2299.00},
        {"date": "15 Dec 2026", "description": "Movie tickets", "category": "Entertainment", "amount": 499.00},
        {"date": "11 Dec 2026", "description": "Pharmacy", "category": "Health", "amount": 640.00},
        {"date": "8 Dec 2026", "description": "Electricity bill", "category": "Bills", "amount": 1850.00},
        {"date": "5 Dec 2026", "description": "Auto rickshaw fare", "category": "Transport", "amount": 120.00},
        {"date": "2 Dec 2026", "description": "Groceries", "category": "Food", "amount": 450.00},
    ]
    categories = [
        {"name": "Shopping", "amount": 2299.00},
        {"name": "Bills", "amount": 1850.00},
        {"name": "Food", "amount": 830.00},
        {"name": "Health", "amount": 640.00},
        {"name": "Entertainment", "amount": 499.00},
        {"name": "Other", "amount": 250.00},
        {"name": "Transport", "amount": 120.00},
    ]
    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)

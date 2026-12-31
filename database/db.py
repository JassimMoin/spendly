import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "expense_tracker.db"


def get_db():
    """Return a SQLite connection with dict-like rows and foreign keys on."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # SQLite leaves foreign keys off by default, so enable them every time
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they do not exist. Safe to call repeatedly."""
    with closing(get_db()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """
        )


def create_user(name, email, password):
    """Insert a user and return the new id, or None if the email is taken."""
    password_hash = generate_password_hash(password)
    try:
        with closing(get_db()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None


def authenticate_user(email, password):
    """Return the user row if the email and password match, else None."""
    with closing(get_db()) as conn:
        user = conn.execute(
            "SELECT id, name, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return None
    return user


def seed_db():
    """Insert a demo user and sample expenses, only if there are no users."""
    # (day of current month, amount in rupees, category, description)
    sample_expenses = [
        (2, 450.00, "Food", "Groceries"),
        (5, 120.00, "Transport", "Auto rickshaw fare"),
        (8, 1850.00, "Bills", "Electricity bill"),
        (11, 640.00, "Health", "Pharmacy"),
        (15, 499.00, "Entertainment", "Movie tickets"),
        (19, 2299.00, "Shopping", "New shoes"),
        (23, 250.00, "Other", "Gift wrapping"),
        (27, 380.00, "Food", "Dinner with friends"),
    ]

    # "conn" as a context manager commits on success and rolls back on error
    with closing(get_db()) as conn, conn:
        if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
        )
        user_id = cursor.lastrowid

        today = date.today()
        conn.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (user_id, amount, category, today.replace(day=day).isoformat(), description)
                for day, amount, category, description in sample_expenses
            ],
        )

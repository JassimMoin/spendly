"""Read-only query helpers for the profile page. No Flask imports here."""

from contextlib import closing
from datetime import date, datetime

from database.db import get_db


# ---------------------------- User ---------------------------------- #

def get_user_by_id(user_id):
    """Return the user's profile details, or None if there is no such user."""
    with closing(get_db()) as conn:
        row = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    if row is None:
        return None

    words = row["name"].split()
    # A one-word name gives one letter, otherwise first and last words
    picked = words[:1] + words[1:][-1:]
    return {
        "initials": "".join(word[0] for word in picked).upper(),
        "name": row["name"],
        "email": row["email"],
        "member_since": f"{datetime.fromisoformat(row['created_at']):%B %Y}",
    }


# ------------------------ Summary stats ----------------------------- #

def get_summary_stats(user_id):
    """Return total_spent, transaction_count and top_category."""
    with closing(get_db()) as conn:
        totals = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total_spent, "
            "COUNT(*) AS transaction_count "
            "FROM expenses WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        top = conn.execute(
            "SELECT category FROM expenses WHERE user_id = ? "
            "GROUP BY category ORDER BY SUM(amount) DESC, category ASC LIMIT 1",
            (user_id,),
        ).fetchone()
    return {
        "total_spent": totals["total_spent"],
        "transaction_count": totals["transaction_count"],
        "top_category": top["category"] if top else "—",
    }


# --------------------- Transaction history -------------------------- #

def get_recent_transactions(user_id, limit=10):
    """Return the newest expenses as date, description, category, amount."""
    with closing(get_db()) as conn:
        rows = conn.execute(
            """
            SELECT date, description, category, amount
            FROM expenses
            WHERE user_id = ?
            ORDER BY date DESC, id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()

    transactions = []
    for row in rows:
        spent_on = date.fromisoformat(row["date"])
        transactions.append(
            {
                # spent_on.day avoids %-d, which Windows does not support
                "date": f"{spent_on.day} {spent_on:%b %Y}",
                "description": row["description"] or "",
                "category": row["category"],
                "amount": row["amount"],
            }
        )
    return transactions


# ---------------------- Category breakdown -------------------------- #

def get_category_breakdown(user_id):
    """Return name, amount and pct for each category, largest first."""
    with closing(get_db()) as conn:
        rows = conn.execute(
            """
            SELECT category, SUM(amount) AS amount
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY amount DESC, category ASC
            """,
            (user_id,),
        ).fetchall()

    total = sum(row["amount"] for row in rows)
    if not total:
        return []

    categories = [
        {
            "name": row["category"],
            "amount": row["amount"],
            "pct": round(row["amount"] * 100 / total),
        }
        for row in rows
    ]
    # Rounding can miss 100, so the largest category absorbs the difference
    categories[0]["pct"] += 100 - sum(item["pct"] for item in categories)
    return categories

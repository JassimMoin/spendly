import re
from datetime import datetime

import pytest

import database.db as db
from database.queries import (
    get_category_breakdown,
    get_recent_transactions,
    get_summary_stats,
    get_user_by_id,
)

CATEGORIES = {
    "Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other",
}


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Point every test at a throwaway database holding only the seed data."""
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init_db()
    db.seed_db()


@pytest.fixture
def client(temp_db):
    # Imported here because importing app sets up the database at DB_PATH
    from app import app

    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def seed_id():
    return db.authenticate_user("demo@spendly.com", "demo123")["id"]


@pytest.fixture
def empty_id():
    return db.create_user("New Person", "new@example.com", "password123")


def add_expense(user_id, amount, category, day="2020-01-01", description=None):
    conn = db.get_db()
    with conn:
        conn.execute(
            "INSERT INTO expenses (user_id, amount, category, date, description)"
            " VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, day, description),
        )
    conn.close()


def sign_in(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id


def test_user_by_id(seed_id):
    user = get_user_by_id(seed_id)
    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    assert user["initials"] == "DU"
    datetime.strptime(user["member_since"], "%B %Y")
    assert "password_hash" not in user


def test_user_by_id_missing():
    assert get_user_by_id(9999) is None


def test_summary_stats(seed_id):
    assert get_summary_stats(seed_id) == {
        "total_spent": 6488.00,
        "transaction_count": 8,
        "top_category": "Shopping",
    }


def test_summary_stats_empty(empty_id):
    assert get_summary_stats(empty_id) == {
        "total_spent": 0,
        "transaction_count": 0,
        "top_category": "—",
    }


def test_recent_transactions(seed_id):
    rows = get_recent_transactions(seed_id)
    assert len(rows) == 8
    assert set(rows[0]) == {"date", "description", "category", "amount"}
    dates = [datetime.strptime(row["date"], "%d %b %Y") for row in rows]
    assert dates == sorted(dates, reverse=True)
    assert rows[0]["description"] == "Dinner with friends"


def test_recent_transactions_empty(empty_id):
    assert get_recent_transactions(empty_id) == []


def test_recent_transactions_limit_and_missing_description(empty_id):
    for day in range(1, 13):
        add_expense(empty_id, 10, "Food", f"2020-01-{day:02d}")
    rows = get_recent_transactions(empty_id)
    assert len(rows) == 10
    assert rows[0]["date"] == "12 Jan 2020"
    assert rows[0]["description"] == ""
    assert get_summary_stats(empty_id)["transaction_count"] == 12


def test_category_breakdown(seed_id):
    rows = get_category_breakdown(seed_id)
    assert {row["name"] for row in rows} == CATEGORIES
    amounts = [row["amount"] for row in rows]
    assert amounts == sorted(amounts, reverse=True)
    assert all(isinstance(row["pct"], int) for row in rows)
    assert sum(row["pct"] for row in rows) == 100


def test_category_breakdown_rounding_and_ties(empty_id):
    for category in ("Other", "Food", "Bills"):
        add_expense(empty_id, 10, category)
    rows = get_category_breakdown(empty_id)
    assert [row["name"] for row in rows] == ["Bills", "Food", "Other"]
    assert [row["pct"] for row in rows] == [34, 33, 33]
    assert get_summary_stats(empty_id)["top_category"] == "Bills"


def test_category_breakdown_empty(empty_id):
    assert get_category_breakdown(empty_id) == []


def test_profile_signed_out(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_profile_seed_user(client, seed_id):
    sign_in(client, seed_id)
    response = client.get("/profile")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    for text in ("Demo User", "demo@spendly.com", "₹6,488.00", "Shopping"):
        assert text in page
    assert page.index("Dinner with friends") < page.index("Groceries")
    assert all(category in page for category in CATEGORIES)
    assert sum(int(pct) for pct in re.findall(r"· (\d+)%", page)) == 100


def test_profile_new_user_sees_only_their_own_data(client, empty_id):
    sign_in(client, empty_id)
    response = client.get("/profile")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    for text in ("₹0.00", "No transactions yet.", "No spending to show yet."):
        assert text in page
    assert "Dinner with friends" not in page


def test_profile_deleted_user(client):
    sign_in(client, 9999)
    response = client.get("/profile")
    assert response.headers["Location"].endswith("/login")
    # The session was cleared, so /login shows the form instead of looping
    assert client.get("/login").status_code == 200

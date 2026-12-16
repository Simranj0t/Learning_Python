"""Validate backend data with SQL after driving the API."""
import sqlite3

import pytest
import requests

pytestmark = pytest.mark.db


@pytest.fixture
def con(db_path):
    c = sqlite3.connect(db_path)
    c.row_factory = sqlite3.Row
    yield c
    c.close()


def test_order_row_persisted_and_stock_decremented(base_url, auth, con):
    before = con.execute("SELECT stock FROM products WHERE id=3").fetchone()["stock"]
    oid = requests.post(
        f"{base_url}/api/orders", json={"product_id": 3, "quantity": 3}, headers=auth
    ).json()["id"]
    row = con.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    assert (row["product_id"], row["quantity"], row["total"], row["status"]) == (3, 3, 147.0, "CREATED")
    after = con.execute("SELECT stock FROM products WHERE id=3").fetchone()["stock"]
    assert after == before - 3


def test_rejected_order_leaves_no_row(base_url, auth, con):
    count = lambda: con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    before = count()
    requests.post(f"{base_url}/api/orders", json={"product_id": 1, "quantity": -5}, headers=auth)
    assert count() == before


def test_no_orphan_orders(base_url, con):
    orphans = con.execute(
        """SELECT o.id FROM orders o
           LEFT JOIN products p ON p.id = o.product_id
           LEFT JOIN users u ON u.id = o.user_id
           WHERE p.id IS NULL OR u.id IS NULL"""
    ).fetchall()
    assert orphans == []


def test_order_totals_match_price_times_quantity(base_url, auth, con):
    requests.post(f"{base_url}/api/orders", json={"product_id": 2, "quantity": 4}, headers=auth)
    bad = con.execute(
        """SELECT o.id FROM orders o JOIN products p ON p.id = o.product_id
           WHERE ROUND(p.price * o.quantity, 2) <> o.total"""
    ).fetchall()
    assert bad == []


def test_no_negative_stock(base_url, con):
    assert con.execute("SELECT COUNT(*) FROM products WHERE stock < 0").fetchone()[0] == 0

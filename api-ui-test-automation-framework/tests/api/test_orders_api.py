import pytest
import requests

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_create_and_fetch_order(base_url, auth):
    r = requests.post(f"{base_url}/api/orders", json={"product_id": 2, "quantity": 2}, headers=auth)
    assert r.status_code == 201
    body = r.json()
    assert body["total"] == 39.0 and body["status"] == "CREATED"
    got = requests.get(f"{base_url}/api/orders/{body['id']}", headers=auth)
    assert got.status_code == 200 and got.json()["quantity"] == 2


@pytest.mark.regression
def test_order_requires_auth(base_url):
    r = requests.post(f"{base_url}/api/orders", json={"product_id": 1, "quantity": 1})
    assert r.status_code == 401


@pytest.mark.regression
@pytest.mark.parametrize("qty", [0, -1, "2", 1.5, None, True])
def test_order_rejects_invalid_quantity(base_url, auth, qty):
    r = requests.post(f"{base_url}/api/orders", json={"product_id": 1, "quantity": qty}, headers=auth)
    assert r.status_code == 400


@pytest.mark.regression
def test_order_unknown_product(base_url, auth):
    r = requests.post(f"{base_url}/api/orders", json={"product_id": 9999, "quantity": 1}, headers=auth)
    assert r.status_code == 404


@pytest.mark.regression
def test_order_insufficient_stock(base_url, auth):
    r = requests.post(f"{base_url}/api/orders", json={"product_id": 1, "quantity": 10_000}, headers=auth)
    assert r.status_code == 409

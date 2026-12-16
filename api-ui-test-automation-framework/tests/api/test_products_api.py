import pytest
import requests

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_list_products(base_url):
    r = requests.get(f"{base_url}/api/products")
    assert r.status_code == 200
    names = {p["name"] for p in r.json()}
    assert {"Laptop", "Mouse", "Keyboard"} <= names


@pytest.mark.regression
def test_product_schema(base_url):
    p = requests.get(f"{base_url}/api/products/1").json()
    assert set(p) == {"id", "name", "price", "stock"}
    assert isinstance(p["price"], float) and p["price"] >= 0


@pytest.mark.regression
def test_unknown_product_returns_404(base_url):
    assert requests.get(f"{base_url}/api/products/9999").status_code == 404

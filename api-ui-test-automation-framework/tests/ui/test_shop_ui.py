import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.ui


def login(page: Page, base_url, user="alice", pwd="wonderland1"):
    page.goto(base_url)
    page.fill("#username", user)
    page.fill("#password", pwd)
    page.click("#login-btn")


@pytest.mark.smoke
def test_login_shows_product_list(page: Page, base_url):
    login(page, base_url)
    expect(page).to_have_url(f"{base_url}/shop")
    expect(page.locator("#products tbody tr")).to_have_count(3)


@pytest.mark.regression
def test_invalid_login_shows_error(page: Page, base_url):
    login(page, base_url, pwd="bad")
    expect(page.locator("#error")).to_have_text("Invalid credentials")
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.smoke
def test_place_order_updates_stock(page: Page, base_url):
    login(page, base_url)
    row = page.locator("tr", has_text="Mouse")
    stock = int(row.locator(".stock").inner_text())
    row.locator(".order-btn").click()
    expect(page.locator("#order-status")).to_contain_text("placed")
    expect(page.locator("tr", has_text="Mouse").locator(".stock")).to_have_text(str(stock - 1))


@pytest.mark.regression
def test_shop_redirects_when_logged_out(page: Page, base_url):
    page.goto(f"{base_url}/shop")
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.regression
def test_logout(page: Page, base_url):
    login(page, base_url)
    page.click("#logout-btn")
    expect(page).to_have_url(f"{base_url}/")

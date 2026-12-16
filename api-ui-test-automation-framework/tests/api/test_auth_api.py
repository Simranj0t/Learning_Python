import pytest
import requests

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_health(base_url):
    r = requests.get(f"{base_url}/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


@pytest.mark.smoke
def test_login_success_returns_token(base_url):
    r = requests.post(f"{base_url}/api/login", json={"username": "alice", "password": "wonderland1"})
    assert r.status_code == 200
    assert len(r.json()["token"]) == 32


@pytest.mark.regression
@pytest.mark.parametrize(
    "payload",
    [
        {"username": "alice", "password": "wrong"},
        {"username": "nobody", "password": "wonderland1"},
        {"username": "alice"},
        {},
    ],
)
def test_login_rejects_bad_credentials(base_url, payload):
    r = requests.post(f"{base_url}/api/login", json=payload)
    assert r.status_code == 401
    assert r.json()["error"] == "Invalid credentials"

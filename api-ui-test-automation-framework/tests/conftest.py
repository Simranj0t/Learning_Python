import socket
import threading

import pytest
import requests
from werkzeug.serving import make_server

from app.app import create_app


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def db_path(tmp_path_factory):
    return str(tmp_path_factory.mktemp("db") / "test.db")


@pytest.fixture(scope="session")
def base_url(db_path):
    """Start the sample app on a free port for the whole session."""
    server = make_server("127.0.0.1", _free_port(), create_app(db_path), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="session")
def token(base_url):
    r = requests.post(f"{base_url}/api/login", json={"username": "alice", "password": "wonderland1"})
    return r.json()["token"]


@pytest.fixture
def auth(token):
    return {"Authorization": f"Bearer {token}"}

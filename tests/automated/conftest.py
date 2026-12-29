import os

import pytest
import requests


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("API_BASE_URL", "http://localhost:3000")


@pytest.fixture(scope="session")
def api(base_url):
    session = requests.Session()
    session.headers.update({"Accept": "application/json"})

    try:
        session.get(f"{base_url}/books", timeout=5)
    except requests.exceptions.RequestException as exc:
        session.close()
        pytest.exit(
            f"API not reachable at {base_url} ({exc.__class__.__name__}). "
            "Start it with 'npm start' or set API_BASE_URL.",
            returncode=1,
        )

    yield session
    session.close()


@pytest.fixture
def valid_book_payload():
    return {
        "name": "Clean Code",
        "author": "Robert C. Martin",
        "year": "2008",
        "available": 5,
    }


@pytest.fixture
def book_factory(api, base_url, valid_book_payload):
    created_ids = []

    class Factory:
        def __call__(self, **overrides):
            res = api.post(f"{base_url}/books", json={**valid_book_payload, **overrides})
            assert res.status_code == 201, f"Setup failed: {res.text}"
            book = res.json()
            self.track(book)
            return book

        @staticmethod
        def track(book):
            created_ids.append(book["id"])

    yield Factory()

    for book_id in created_ids:
        # 404 is expected when the test already deleted the book
        cleanup = api.delete(f"{base_url}/books/{book_id}")
        assert cleanup.status_code in (204, 404), f"Teardown failed: {cleanup.text}"


@pytest.fixture
def created_book(book_factory):
    return book_factory()
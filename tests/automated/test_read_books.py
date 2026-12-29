import pytest

from helpers import assert_book_shape, assert_error


@pytest.mark.positive
def test_list_books_contains_created_books(api, base_url, book_factory):
    first = book_factory()
    second = book_factory(name="The Pragmatic Programmer")

    res = api.get(f"{base_url}/books")

    assert res.status_code == 200
    assert "application/json" in res.headers.get("Content-Type", "")
    books = res.json()
    assert isinstance(books, list)
    for book in books:
        assert_book_shape(book)
    assert first in books
    assert second in books


@pytest.mark.positive
def test_get_single_book_returns_created_resource(api, base_url, created_book):
    res = api.get(f"{base_url}/books/{created_book['id']}")

    assert res.status_code == 200
    assert "application/json" in res.headers.get("Content-Type", "")
    assert res.json() == created_book


@pytest.mark.negative
def test_get_unknown_book_returns_404(api, base_url):
    res = api.get(f"{base_url}/books/does-not-exist")

    assert_error(res, 404, "Book not found: does-not-exist")

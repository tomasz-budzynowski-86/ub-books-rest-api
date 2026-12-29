import pytest

from helpers import assert_error


@pytest.mark.positive
def test_delete_book_removes_resource(api, base_url, created_book):
    book_id = created_book["id"]

    delete_res = api.delete(f"{base_url}/books/{book_id}")

    assert delete_res.status_code == 204
    assert delete_res.content == b""
    assert api.get(f"{base_url}/books/{book_id}").status_code == 404


@pytest.mark.positive
def test_deleted_book_is_removed_from_list_and_others_remain(api, base_url, book_factory):
    deleted = book_factory()
    kept = book_factory()

    api.delete(f"{base_url}/books/{deleted['id']}")

    books = api.get(f"{base_url}/books").json()
    assert deleted not in books
    assert kept in books


@pytest.mark.negative
def test_delete_unknown_book_returns_404(api, base_url):
    res = api.delete(f"{base_url}/books/does-not-exist")

    assert_error(res, 404, "Book not found: does-not-exist")


@pytest.mark.negative
def test_delete_book_twice_returns_404_on_second_call(api, base_url, created_book):
    url = f"{base_url}/books/{created_book['id']}"
    assert api.delete(url).status_code == 204

    assert_error(api.delete(url), 404)

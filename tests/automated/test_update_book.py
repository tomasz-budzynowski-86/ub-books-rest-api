import pytest

from helpers import (
    INVALID_FIELD_CASES,
    JSON_HEADERS,
    NON_OBJECT_BODY_CASES,
    assert_book_shape,
    assert_error,
    assert_invalid_json,
    assert_validation_error,
)


@pytest.mark.positive
def test_partial_update_changes_only_given_field(api, base_url, created_book):
    res = api.put(f"{base_url}/books/{created_book['id']}", json={"available": 3})

    assert res.status_code == 200
    assert res.json() == {**created_book, "available": 3}
    assert api.get(f"{base_url}/books/{created_book['id']}").json() == res.json()


@pytest.mark.positive
def test_full_update_changes_all_fields(api, base_url, created_book):
    update = {
        "name": "Balkanskie upiory. Podroz przez historie",
        "author": "Robert D. Kaplan",
        "year": "2022",
        "available": 1,
    }

    res = api.put(f"{base_url}/books/{created_book['id']}", json=update)

    assert res.status_code == 200
    assert res.json() == {"id": created_book["id"], **update}


@pytest.mark.positive
def test_update_accepts_zero_available(api, base_url, created_book):
    res = api.put(f"{base_url}/books/{created_book['id']}", json={"available": 0})

    assert res.status_code == 200
    assert res.json()["available"] == 0


@pytest.mark.positive
def test_update_keeps_id_and_ignores_unknown_fields(api, base_url, created_book):
    res = api.put(
        f"{base_url}/books/{created_book['id']}",
        json={"id": "other-id", "isbn": "123", "name": "Renamed"},
    )

    book = res.json()
    assert res.status_code == 200
    assert_book_shape(book)
    assert book["id"] == created_book["id"]
    assert book["name"] == "Renamed"


@pytest.mark.negative
def test_update_unknown_book_returns_404(api, base_url):
    res = api.put(f"{base_url}/books/does-not-exist", json={"available": 1})

    assert_error(res, 404, "Book not found: does-not-exist")


@pytest.mark.negative
def test_update_unknown_book_with_invalid_body_returns_404(api, base_url):
    res = api.put(f"{base_url}/books/does-not-exist", json={})

    assert_error(res, 404)


@pytest.mark.negative
def test_update_rejects_empty_payload(api, base_url, created_book):
    res = api.put(f"{base_url}/books/{created_book['id']}", json={})

    assert_validation_error(res, "At least one")


@pytest.mark.negative
@pytest.mark.parametrize("field, value", INVALID_FIELD_CASES)
def test_update_rejects_invalid_field_and_keeps_book_unchanged(api, base_url, created_book, field, value):
    res = api.put(f"{base_url}/books/{created_book['id']}", json={field: value})

    assert_validation_error(res, field)
    assert api.get(f"{base_url}/books/{created_book['id']}").json() == created_book


@pytest.mark.negative
@pytest.mark.parametrize("request_kwargs", NON_OBJECT_BODY_CASES)
def test_update_rejects_non_object_body(api, base_url, created_book, request_kwargs):
    res = api.put(f"{base_url}/books/{created_book['id']}", **request_kwargs)

    assert_validation_error(res, "JSON object")


@pytest.mark.negative
def test_update_rejects_malformed_json(api, base_url, created_book):
    res = api.put(f"{base_url}/books/{created_book['id']}", data='{ "available": ', headers=JSON_HEADERS)

    assert_invalid_json(res)

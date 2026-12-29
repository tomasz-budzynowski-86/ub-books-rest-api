import json

import pytest

from helpers import (
    INVALID_FIELD_CASES,
    REQUIRED_FIELDS,
    assert_book_shape,
    assert_error,
    assert_invalid_json,
    assert_validation_error,
)

JSON_HEADERS = {"Content-Type": "application/json"}


@pytest.mark.positive
def test_create_book_returns_201_and_echoes_fields(api, base_url, valid_book_payload, book_factory):
    res = api.post(f"{base_url}/books", json=valid_book_payload)

    assert res.status_code == 201
    assert "application/json" in res.headers.get("Content-Type", "")
    book = res.json()
    book_factory.track(book)
    assert_book_shape(book)
    assert {k: book[k] for k in valid_book_payload} == valid_book_payload


@pytest.mark.positive
def test_create_book_generates_unique_ids(book_factory):
    first = book_factory()
    second = book_factory()

    assert first["id"] != second["id"]


@pytest.mark.positive
def test_create_book_accepts_zero_available(book_factory):
    book = book_factory(available=0)

    assert book["available"] == 0


@pytest.mark.positive
def test_create_book_ignores_unknown_fields_and_client_id(api, base_url, valid_book_payload, book_factory):
    payload = {**valid_book_payload, "id": "client-id", "isbn": "123"}

    res = api.post(f"{base_url}/books", json=payload)

    book = res.json()
    book_factory.track(book)
    assert res.status_code == 201
    assert_book_shape(book)
    assert book["id"] != "client-id"


@pytest.mark.negative
@pytest.mark.parametrize("missing", REQUIRED_FIELDS)
def test_create_book_rejects_missing_field(api, base_url, valid_book_payload, missing):
    payload = {k: v for k, v in valid_book_payload.items() if k != missing}

    res = api.post(f"{base_url}/books", json=payload)

    assert_validation_error(res, missing)


@pytest.mark.negative
@pytest.mark.parametrize("field, value", INVALID_FIELD_CASES)
def test_create_book_rejects_invalid_field(api, base_url, valid_book_payload, field, value):
    res = api.post(f"{base_url}/books", json={**valid_book_payload, field: value})

    assert_validation_error(res, field)


@pytest.mark.negative
def test_create_book_rejects_empty_payload(api, base_url):
    res = api.post(f"{base_url}/books", json={})

    assert_validation_error(res, *REQUIRED_FIELDS)


@pytest.mark.negative
def test_create_book_rejects_array_body(api, base_url):
    res = api.post(f"{base_url}/books", json=["not", "an", "object"])

    assert_validation_error(res, "JSON object")


@pytest.mark.negative
@pytest.mark.parametrize("raw_body", ["null", '"text"', "123"], ids=["null", "string", "number"])
def test_create_book_rejects_non_object_json(api, base_url, raw_body):
    res = api.post(f"{base_url}/books", data=raw_body, headers=JSON_HEADERS)

    assert_invalid_json(res)


@pytest.mark.negative
def test_create_book_rejects_malformed_json(api, base_url):
    res = api.post(f"{base_url}/books", data='{ "name": "Broken", ', headers=JSON_HEADERS)

    assert_invalid_json(res)


@pytest.mark.negative
def test_create_book_rejects_missing_body(api, base_url):
    res = api.post(f"{base_url}/books")

    assert_validation_error(res, "JSON object")


@pytest.mark.negative
def test_create_book_rejects_non_json_content_type(api, base_url, valid_book_payload):
    res = api.post(
        f"{base_url}/books",
        data=json.dumps(valid_book_payload),
        headers={"Content-Type": "text/plain"},
    )

    assert_validation_error(res, "JSON object")


@pytest.mark.negative
def test_failed_create_does_not_add_book(api, base_url):
    count_before = len(api.get(f"{base_url}/books").json())

    res = api.post(f"{base_url}/books", json={"name": "Only name"})

    assert_error(res, 400)
    assert len(api.get(f"{base_url}/books").json()) == count_before

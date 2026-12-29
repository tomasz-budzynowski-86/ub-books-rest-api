import pytest

BOOK_FIELDS = {"id", "name", "author", "year", "available"}
REQUIRED_FIELDS = ("name", "author", "year", "available")
JSON_HEADERS = {"Content-Type": "application/json"}

NON_OBJECT_BODY_CASES = [
    pytest.param({"data": "[1, 2]", "headers": JSON_HEADERS}, id="array"),
    pytest.param({"data": "null", "headers": JSON_HEADERS}, id="null"),
    pytest.param({"data": '"text"', "headers": JSON_HEADERS}, id="string"),
    pytest.param({"data": "123", "headers": JSON_HEADERS}, id="number"),
    pytest.param({}, id="missing-body"),
    pytest.param({"data": '{"name": "x"}', "headers": {"Content-Type": "text/plain"}}, id="non-json-content-type"),
]

INVALID_FIELD_CASES = [
    pytest.param("name", "", id="empty-name"),
    pytest.param("name", "   ", id="blank-name"),
    pytest.param("name", 12345, id="numeric-name"),
    pytest.param("name", None, id="null-name"),
    pytest.param("author", "", id="empty-author"),
    pytest.param("author", "   ", id="blank-author"),
    pytest.param("year", 2008, id="numeric-year"),
    pytest.param("year", "", id="empty-year"),
    pytest.param("available", "five", id="string-available"),
    pytest.param("available", -1, id="negative-available"),
    pytest.param("available", 1.5, id="float-available"),
    pytest.param("available", True, id="boolean-available"),
    pytest.param("available", None, id="null-available"),
]


def assert_book_shape(book):
    assert set(book) == BOOK_FIELDS, book
    assert isinstance(book["id"], str) and book["id"]
    assert isinstance(book["name"], str)
    assert isinstance(book["author"], str)
    assert isinstance(book["year"], str)
    assert isinstance(book["available"], int) and not isinstance(book["available"], bool)


def assert_error(res, status, message=None):
    assert res.status_code == status, res.text
    assert "application/json" in res.headers.get("Content-Type", ""), res.headers
    body = res.json()
    assert "error" in body, body
    if message is not None:
        assert body["error"] == message, body
    return body


def assert_validation_error(res, *fragments):
    body = assert_error(res, 400, "Validation failed")
    for fragment in fragments:
        assert any(fragment in detail for detail in body["details"]), body
    return body


def assert_invalid_json(res):
    assert_error(res, 400, "Invalid JSON body")

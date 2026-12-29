import pytest

from helpers import assert_error

COLLECTION_ALLOW = "GET, POST"
ITEM_ALLOW = "GET, PUT, DELETE"


@pytest.mark.negative
@pytest.mark.parametrize("path", ["/unknown", "/books/1/extra"])
def test_unknown_route_returns_json_404(api, base_url, path):
    res = api.get(f"{base_url}{path}")

    assert_error(res, 404)


@pytest.mark.negative
@pytest.mark.parametrize(
    "method, path, allow",
    [
        pytest.param("put", "/books", COLLECTION_ALLOW, id="put-collection"),
        pytest.param("patch", "/books", COLLECTION_ALLOW, id="patch-collection"),
        pytest.param("delete", "/books", COLLECTION_ALLOW, id="delete-collection"),
        pytest.param("post", "/books/some-id", ITEM_ALLOW, id="post-item"),
        pytest.param("patch", "/books/some-id", ITEM_ALLOW, id="patch-item"),
    ],
)
def test_unsupported_method_returns_405_with_allow_header(api, base_url, method, path, allow):
    res = api.request(method, f"{base_url}{path}")

    assert_error(res, 405)
    assert res.headers.get("Allow") == allow

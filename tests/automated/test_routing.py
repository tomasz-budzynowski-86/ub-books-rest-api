import pytest

from helpers import assert_error


@pytest.mark.negative
@pytest.mark.parametrize("path", ["/unknown", "/books/1/extra"])
def test_unknown_route_returns_json_404(api, base_url, path):
    res = api.get(f"{base_url}{path}")

    assert_error(res, 404)


@pytest.mark.negative
@pytest.mark.parametrize("method", ["put", "delete", "patch"])
def test_unsupported_method_on_collection_returns_404(api, base_url, method):
    res = api.request(method, f"{base_url}/books")

    assert_error(res, 404)

from unittest.mock import patch

import pytest

from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize(
    ("connection_uri", "host", "expected_port"),
    [
        ("http://example.test:7000", "https://example.test", 443),
        ("https://example.test", "example.test", 443),
        ("https://example.test:7443", "http://example.test", 80),
        ("http://example.test:7000", "https://example.test:8443", 8443),
        ("http://example.test:7000", "example.test", 7000),
        ("http://example.test:7000", "example.test:8000", 8000),
    ],
)
def test_ping_uses_target_port(connection_uri, host, expected_port):
    client = ApiClient(connection_uri)

    with patch("ru.hse.client.ApiClient.socket.create_connection") as connect:
        assert client.ping(host, retry_count=1)

    connect.assert_called_once_with(
        ("example.test", expected_port), timeout=client.timeout
    )

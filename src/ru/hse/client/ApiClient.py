import socket
from typing import Any
from urllib.parse import urlparse

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    DEFAULT_TIMEOUT = 10.0

    def __init__(self, url: str, timeout: float = DEFAULT_TIMEOUT) -> None:
        self.connection_uri = url
        self.timeout = timeout

    def _post(self, endpoint: str, payload: dict[str, Any]) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{endpoint}",
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw",
            {"login": login, "session": session, "amount": balance},
        )

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/deposit",
            {"login": login, "session": session, "amount": balance},
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post(
            "/account/balance",
            {"login": login, "session": session},
        )

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post(
            "/register",
            {"login": login, "password": password},
        )

    def ping(self, host: str, retry_count: int) -> bool:
        parsed = urlparse(host if "://" in host else f"//{host}")
        hostname = parsed.hostname or host
        server = parsed if parsed.scheme else urlparse(self.connection_uri)
        default_port = {"http": 80, "https": 443}.get(server.scheme, 80)
        port = parsed.port or server.port or default_port

        for _ in range(max(1, retry_count)):
            try:
                with socket.create_connection((hostname, port), timeout=self.timeout):
                    return True
            except OSError:
                continue
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post(
            "/login",
            {"login": login, "password": password},
        )

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout",
            {"login": login, "session": active_session},
        )

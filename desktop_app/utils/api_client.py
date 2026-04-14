from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import requests

from desktop_app.config import DesktopSettings


class ApiError(Exception):
    pass


@dataclass
class ApiClient:
    settings: DesktopSettings
    token: str = ""

    def set_token(self, token: str) -> None:
        self.token = token

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(self, method: str, path: str, payload: Optional[dict] = None) -> dict:
        url = f"{self.settings.api_base_url.rstrip('/')}{path}"
        response = requests.request(method, url, json=payload, headers=self._headers(), timeout=20)
        if response.ok:
            return response.json()
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise ApiError(detail or "Unknown server error")

    def signup(self, email: str, phone: str, password: str) -> dict:
        return self._request("POST", "/signup", {"email": email, "phone": phone, "password": password})

    def login(self, email: str, password: str) -> dict:
        return self._request("POST", "/login", {"email": email, "password": password})

    def verify_user(self) -> dict:
        return self._request("GET", "/verify-user")

    def create_order(self, email: str, phone: str) -> dict:
        return self._request("POST", "/create-order", {"email": email, "phone": phone})

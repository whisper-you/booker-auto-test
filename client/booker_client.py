"""restful-booker 的接口客户端。

URL 拼接、超时、token 请求头都收在这里，测试文件只表达业务语义。
"""
from __future__ import annotations

from typing import Any

import allure
import requests

TIMEOUT = 40  # Heroku 免费实例冷启动偶尔要十几秒


class BookerClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"

    def close(self) -> None:
        self.session.close()

    @staticmethod
    def _auth_headers(token: str | None) -> dict[str, str]:
        # 这个接口用 Cookie 传 token，不是 Authorization 头
        return {"Cookie": f"token={token}"} if token else {}

    @allure.step("登录换取 token：{username}")
    def login(self, username: str, password: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/auth",
            json={"username": username, "password": password},
            timeout=TIMEOUT,
        )

    @allure.step("查询预约列表")
    def list_bookings(self, **filters: str) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/booking", params=filters or None, timeout=TIMEOUT
        )

    @allure.step("查询预约 {booking_id}")
    def get_booking(self, booking_id: int) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/booking/{booking_id}", timeout=TIMEOUT
        )

    @allure.step("创建预约")
    def create_booking(self, payload: dict[str, Any]) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/booking", json=payload, timeout=TIMEOUT
        )

    @allure.step("整体更新预约 {booking_id}")
    def update_booking(
        self, booking_id: int, payload: dict[str, Any], token: str | None
    ) -> requests.Response:
        return self.session.put(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers=self._auth_headers(token),
            timeout=TIMEOUT,
        )

    @allure.step("局部更新预约 {booking_id}")
    def patch_booking(
        self, booking_id: int, payload: dict[str, Any], token: str | None
    ) -> requests.Response:
        return self.session.patch(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers=self._auth_headers(token),
            timeout=TIMEOUT,
        )

    @allure.step("删除预约 {booking_id}")
    def delete_booking(self, booking_id: int, token: str | None) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/booking/{booking_id}",
            headers=self._auth_headers(token),
            timeout=TIMEOUT,
        )

"""共享 fixture：客户端、token、预约数据工厂（创建后自动清理）。"""
from __future__ import annotations

import os
import platform
import uuid
from importlib.metadata import version
from pathlib import Path
from typing import Any

import pytest

from client.booker_client import BookerClient

BASE_URL = os.getenv("BOOKER_BASE_URL", "https://restful-booker.herokuapp.com")
USERNAME = "admin"
PASSWORD = "password123"


def pytest_sessionstart(session):
    """有 --alluredir 时，顺手写入报告的环境信息。"""
    allure_dir = getattr(session.config.option, "allure_report_dir", None)
    if not allure_dir:
        return

    out_dir = Path(allure_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"OS={platform.platform()}",
        f"Python={platform.python_version()}",
        f"pytest={version('pytest')}",
        f"requests={version('requests')}",
        f"API_BASE_URL={BASE_URL}",
    ]
    (out_dir / "environment.properties").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def client(base_url):
    c = BookerClient(base_url)
    yield c
    c.close()


@pytest.fixture(scope="session")
def token(client):
    """整个会话登录一次，复用 token（站点 token 有效期 10 分钟，够一次全量跑完）。"""
    resp = client.login(USERNAME, PASSWORD)
    token = resp.json().get("token")
    assert token, f"登录失败：{resp.status_code} {resp.text}"
    return token


def booking_payload(**overrides: Any) -> dict[str, Any]:
    """一份合法的预约数据；姓氏带随机后缀，避免和线上历史数据撞车。"""
    payload = {
        "firstname": f"Auto{uuid.uuid4().hex[:8]}",
        "lastname": "Tester",
        "totalprice": 120,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-03-01", "checkout": "2026-03-05"},
        "additionalneeds": "Breakfast",
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def booking_factory(client, token):
    """创建预约并登记，用例结束后统一删除，不往线上留垃圾数据。"""
    created: list[int] = []

    def create(**overrides: Any) -> tuple[int, dict[str, Any]]:
        resp = client.create_booking(booking_payload(**overrides))
        assert resp.status_code == 200, resp.text
        data = resp.json()
        created.append(data["bookingid"])
        return data["bookingid"], data["booking"]

    yield create

    for booking_id in created:
        try:
            client.delete_booking(booking_id, token)
        except Exception:
            pass

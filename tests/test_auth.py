"""认证接口：admin 账号换 token。"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("restful-booker API"),
    allure.feature("认证"),
    allure.severity(allure.severity_level.CRITICAL),
]


def test_login_with_valid_credentials_returns_token(client):
    resp = client.login("admin", "password123")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body.get("token"), str)
    assert body["token"]


@allure.title("错误凭据应返回 Bad credentials：{username}")
@pytest.mark.parametrize(
    "username, password",
    [("admin", "wrong"), ("nobody", "password123")],
)
def test_login_with_bad_credentials_returns_reason(client, username, password):
    resp = client.login(username, password)
    # 这个接口的错误凭据也返回 200，靠 body 里的 reason 表达失败
    assert resp.status_code == 200
    assert resp.json() == {"reason": "Bad credentials"}

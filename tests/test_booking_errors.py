"""错误路径：鉴权拦截、不存在的资源、未处理的非法输入。"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    allure.epic("restful-booker API"),
    allure.feature("错误路径"),
    allure.severity(allure.severity_level.NORMAL),
]


def test_update_without_token_is_forbidden(client, booking_factory):
    booking_id, created = booking_factory()
    assert client.update_booking(booking_id, created, None).status_code == 403


def test_delete_without_token_is_forbidden(client, booking_factory):
    booking_id, _ = booking_factory()
    assert client.delete_booking(booking_id, None).status_code == 403


def test_get_unknown_booking_returns_404(client):
    assert client.get_booking(999_999_999).status_code == 404


# 已知缺陷：空请求体创建时接口直接 500，正确行为应是 400。
# 站点修复后这条会 XPASS，strict=True 让 CI 变红，提醒改成正向断言。
@pytest.mark.xfail(reason="已知缺陷：空请求体创建返回 500，应返回 400", strict=True)
def test_create_with_empty_payload_returns_400(client):
    assert client.create_booking({}).status_code == 400

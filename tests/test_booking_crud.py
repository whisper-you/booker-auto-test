"""预约 CRUD 生命周期：创建 → 查询 → 整体更新 → 局部更新 → 删除。"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("restful-booker API"),
    allure.feature("预约 CRUD"),
    allure.severity(allure.severity_level.CRITICAL),
]


def test_list_bookings_returns_booking_ids(client):
    resp = client.list_bookings()
    assert resp.status_code == 200
    items = resp.json()
    assert items
    assert all(isinstance(item["bookingid"], int) for item in items)


def test_create_then_get_returns_same_booking(client, booking_factory):
    booking_id, created = booking_factory()
    resp = client.get_booking(booking_id)
    assert resp.status_code == 200
    assert resp.json() == created


def test_update_replaces_all_fields(client, token, booking_factory):
    booking_id, _ = booking_factory()
    updated = {
        "firstname": "Updated",
        "lastname": "Person",
        "totalprice": 456,
        "depositpaid": False,
        "bookingdates": {"checkin": "2026-04-01", "checkout": "2026-04-03"},
        "additionalneeds": "Lunch",
    }

    resp = client.update_booking(booking_id, updated, token)

    assert resp.status_code == 200
    assert resp.json() == updated
    assert client.get_booking(booking_id).json() == updated


def test_partial_update_changes_only_given_field(client, token, booking_factory):
    booking_id, created = booking_factory()

    resp = client.patch_booking(booking_id, {"totalprice": 999}, token)

    assert resp.status_code == 200
    assert resp.json() == {**created, "totalprice": 999}


def test_delete_then_get_returns_404(client, token, booking_factory):
    booking_id, _ = booking_factory()

    # 这个接口删除成功返回 201，不是常见的 204
    assert client.delete_booking(booking_id, token).status_code == 201
    assert client.get_booking(booking_id).status_code == 404


def test_filter_by_firstname_returns_only_that_booking(client, booking_factory):
    booking_id, created = booking_factory()

    resp = client.list_bookings(firstname=created["firstname"])

    assert resp.status_code == 200
    assert [item["bookingid"] for item in resp.json()] == [booking_id]

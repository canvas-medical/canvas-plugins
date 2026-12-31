"""Tests for StaffPermission and Staff.has_permission."""

import pytest
from pytest_django import DjangoAssertNumQueries

from canvas_sdk.test_utils.factories import StaffFactory, StaffPermissionFactory
from canvas_sdk.v1.data import Staff, StaffPermission


@pytest.mark.django_db
def test_has_permission_answers_for_the_permission_and_the_staff_member() -> None:
    """Only a permission the staff member holds, named in full, answers True."""
    staff = StaffFactory.create()
    StaffPermissionFactory.create(staff=staff, permission="api.view_note")
    colleague = StaffFactory.create()

    assert staff.has_permission("api.view_note") is True
    assert staff.has_permission("api.change_note") is False
    assert staff.has_permission("view_note") is False
    assert staff.has_permission("") is False
    assert colleague.has_permission("api.view_note") is False


@pytest.mark.django_db
def test_has_permission_is_false_for_staff_without_a_login() -> None:
    """Staff with no user hold nothing, and asking raises nothing."""
    staff = StaffFactory.create(user=None)

    assert Staff.objects.get(id=staff.id).has_permission("api.view_note") is False


@pytest.mark.django_db
def test_has_permission_asks_again_each_time(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    """One query a call, and a permission taken away is gone from the next call."""
    grant = StaffPermissionFactory.create(permission="api.view_note")
    staff = Staff.objects.get(id=grant.staff.id)

    with django_assert_num_queries(1):
        assert staff.has_permission("api.view_note")
    StaffPermission.objects.filter(dbid=grant.dbid).delete()
    with django_assert_num_queries(1):
        assert not staff.has_permission("api.view_note")


@pytest.mark.django_db
def test_permissions_are_listed_from_the_staff_member() -> None:
    """A staff member's permissions read back through the reverse relation."""
    staff = StaffFactory.create()
    for permission in ("api.view_note", "api.view_patient"):
        StaffPermissionFactory.create(staff=staff, permission=permission)
    StaffPermissionFactory.create(permission="api.change_note")

    assert set(staff.permissions.values_list("permission", flat=True)) == {
        "api.view_note",
        "api.view_patient",
    }

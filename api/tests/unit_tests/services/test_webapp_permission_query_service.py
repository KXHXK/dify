from unittest.mock import MagicMock

import pytest

from enums.webapp_access_mode import WebAppAccessMode
from services.webapp_permission_query_service import WebAppPermissionQueryService


def _service(
    *,
    enabled: bool = True,
    access_mode: WebAppAccessMode = WebAppAccessMode.PRIVATE,
    allowed: bool = True,
) -> tuple[WebAppPermissionQueryService, MagicMock, MagicMock]:
    access_mode_for_app = MagicMock(return_value=access_mode)
    is_user_allowed_for_app = MagicMock(return_value=allowed)
    return (
        WebAppPermissionQueryService(
            webapp_auth_enabled=enabled,
            access_mode_for_app=access_mode_for_app,
            is_user_allowed_for_app=is_user_allowed_for_app,
        ),
        access_mode_for_app,
        is_user_allowed_for_app,
    )


@pytest.mark.parametrize(
    ("access_mode", "expected"),
    [
        pytest.param(WebAppAccessMode.PUBLIC, False, id="public"),
        pytest.param(WebAppAccessMode.SSO_VERIFIED, False, id="sso-verified"),
        pytest.param(WebAppAccessMode.PRIVATE, True, id="private"),
        pytest.param(WebAppAccessMode.PRIVATE_ALL, True, id="private-all"),
    ],
)
def test_requires_permission_check_for_private_modes(access_mode: WebAppAccessMode, expected: bool) -> None:
    service, access_mode_for_app, _ = _service(access_mode=access_mode)

    assert service.requires_permission_check("app-1") is expected
    access_mode_for_app.assert_called_once_with("app-1")


def test_disabled_auth_still_reads_configured_mode_before_passport() -> None:
    service, access_mode_for_app, _ = _service(enabled=False, access_mode=WebAppAccessMode.PRIVATE)

    assert service.requires_permission_check("app-1") is True
    access_mode_for_app.assert_called_once_with("app-1")


def test_disabled_auth_allows_after_passport_without_querying_user_permission() -> None:
    service, _, is_user_allowed_for_app = _service(enabled=False, allowed=False)

    assert service.is_user_allowed(user_id="user-1", app_id="app-1") is True
    is_user_allowed_for_app.assert_not_called()


def test_enabled_auth_delegates_user_permission() -> None:
    service, _, is_user_allowed_for_app = _service(allowed=False)

    assert service.is_user_allowed(user_id="user-1", app_id="app-1") is False
    is_user_allowed_for_app.assert_called_once_with("user-1", "app-1")

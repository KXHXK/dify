"""Application service for querying web-app permissions."""

from collections.abc import Callable

from enums.webapp_access_mode import WebAppAccessMode

_PERMISSION_CHECK_MODES = frozenset({WebAppAccessMode.PRIVATE, WebAppAccessMode.PRIVATE_ALL})


class WebAppPermissionQueryService:
    def __init__(
        self,
        *,
        webapp_auth_enabled: bool,
        access_mode_for_app: Callable[[str], WebAppAccessMode],
        is_user_allowed_for_app: Callable[[str, str], bool],
    ) -> None:
        self._webapp_auth_enabled = webapp_auth_enabled
        self._access_mode_for_app = access_mode_for_app
        self._is_user_allowed_for_app = is_user_allowed_for_app

    def requires_permission_check(self, app_id: str) -> bool:
        return self._access_mode_for_app(app_id) in _PERMISSION_CHECK_MODES

    def is_user_allowed(self, *, user_id: str, app_id: str) -> bool:
        if not self._webapp_auth_enabled:
            return True

        return self._is_user_allowed_for_app(user_id, app_id)

import pytest

from ckanext.login_throttle.api import is_login_locked, record_failed_login


@pytest.mark.usefixtures("clean_db", "clean_redis", "with_plugins")
class TestLoginThrottleAPI:
    @pytest.mark.ckan_config("ckanext.login_throttle.login_max_count", 2)
    @pytest.mark.ckan_config("ckanext.login_throttle.disable_lock_notification", True)
    def test_failed_logins_are_locked_by_request_ip(
        self, normal_user, test_request_context
    ):
        username = normal_user["name"]

        with test_request_context(
            "/user/login", environ_base={"REMOTE_ADDR": "203.0.113.10"}
        ):
            record_failed_login(username)
            assert is_login_locked(username) is False

            record_failed_login(username)
            assert is_login_locked(username) is True

        with test_request_context(
            "/user/login", environ_base={"REMOTE_ADDR": "203.0.113.11"}
        ):
            assert is_login_locked(username) is False

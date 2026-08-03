import logging

import ckan.plugins.toolkit as tk
from ckan.model import User

import ckanext.login_throttle.config as throttle_config

from .login_throttle import LoginThrottle

log = logging.getLogger(__name__)


def get_request_ip_address(request):
    """Return the request IP used by the throttle."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    remote_addr = forwarded_for or request.environ.get("REMOTE_ADDR")
    if remote_addr is None:
        log.critical("X-Forwarded-For header/REMOTE_ADDR missing from request.")

    return remote_addr


def get_login_throttle_key(request, user_name):
    """Return the configured IP- or username-based throttle key."""
    login_throttle_key = get_request_ip_address(request)
    if throttle_config.login_throttle_brute_force_key() == "user_name":
        login_throttle_key = user_name

    return login_throttle_key


def get_login_throttle(user_name, request=None):
    """Return the throttle for a login in the current request."""
    if not user_name:
        return None

    request = request if request is not None else tk.request
    key = get_login_throttle_key(request, user_name)
    if key is None:
        return None

    return LoginThrottle(User.by_name(user_name), key)


def is_login_locked(user_name, request=None):
    """Check whether the configured throttle currently blocks a login."""
    throttle = get_login_throttle(user_name, request)
    return bool(throttle and throttle.is_locked())


def record_failed_login(user_name, request=None):
    """Record one failed login against the configured throttle key."""
    throttle = get_login_throttle(user_name, request)
    if throttle is None:
        return

    throttle.check_attempts()
    throttle.increment()

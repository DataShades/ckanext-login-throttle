from ckan.lib.authenticator import default_authenticate
from ckan.model import AnonymousUser, User

import ckanext.login_throttle.config as throttle_config

from .api import (
    get_login_throttle_key,
    get_request_ip_address,
    is_login_locked,
    record_failed_login,
)
from .login_throttle import LoginThrottle

__all__ = [
    "authenticate",
    "get_address_throttle",
    "get_login_throttle_key",
    "get_request_ip_address",
    "get_user_throttle",
    "reset_address_throttle",
    "reset_user_throttle",
]


def get_user_throttle(user_name):
    if throttle_config.login_throttle_brute_force_key() != "user_name":
        return {}
    return LoginThrottle(User.by_name(user_name), user_name).get()


def get_address_throttle(address):
    if throttle_config.login_throttle_brute_force_key() == "user_name":
        return {}
    return LoginThrottle(None, address).get()


def reset_user_throttle(user_name):
    if throttle_config.login_throttle_brute_force_key() != "user_name":
        return
    LoginThrottle(User.by_name(user_name), user_name).reset()


def reset_address_throttle(address):
    if throttle_config.login_throttle_brute_force_key() == "user_name":
        return
    LoginThrottle(None, address).reset()


def authenticate(identity):
    """A username/password authenticator that throttles login request
    by user name, ie only a limited number of attempts can be made
    to log into a specific account within a period of time."""
    # Run through the CKAN auth sequence first, so we can hit the DB
    # in every case and make timing attacks a little more difficult.
    ckan_auth_result = default_authenticate(identity)

    try:
        user_name = identity["login"]
    except KeyError:
        return None

    if is_login_locked(user_name):
        return AnonymousUser()

    if ckan_auth_result is None:
        record_failed_login(user_name)
        return None

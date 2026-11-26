"""Login rate limiting per username (SEC-10).

After ``LOGIN_FAILURE_LIMIT`` failed attempts for the same username, further
attempts are rejected for ``LOGIN_BLOCK_SECONDS`` (counted from the first
failure). The limit is per username, not per IP: behind Render's proxy the
client address is not reliable. Keys are hashed so usernames never reach the
cache table.
"""

import hashlib
import logging

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


def cache_key(username):
    normalized = username.strip().lower().encode()
    return "login-failures:" + hashlib.sha256(normalized).hexdigest()


def is_blocked(username):
    return cache.get(cache_key(username), 0) >= settings.LOGIN_FAILURE_LIMIT


def register_failure(username):
    key = cache_key(username)
    # add() only sets the value (and its expiry) when the key does not exist yet.
    cache.add(key, 0, timeout=settings.LOGIN_BLOCK_SECONDS)
    try:
        failures = cache.incr(key)
    except ValueError:  # expired between add() and incr()
        cache.set(key, 1, timeout=settings.LOGIN_BLOCK_SECONDS)
        failures = 1
    if failures == settings.LOGIN_FAILURE_LIMIT:
        logger.warning("Inicio de sesión bloqueado tras %s intentos fallidos.", failures)


def reset(username):
    cache.delete(cache_key(username))

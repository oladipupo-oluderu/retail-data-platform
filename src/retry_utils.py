import time
from functools import wraps

from sqlalchemy.exc import OperationalError

from logger import get_logger

log = get_logger()


def with_retries(attempts=3, wait_seconds=5):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except OperationalError as e:
                    if "password authentication failed" in str(e.orig):
                        log.error(f"{func.__name__}: bad credentials, not retrying")
                        raise
                    log.warning(f"{func.__name__}: attempt {attempt}/{attempts} failed: {e.orig}")
                    if attempt == attempts:
                        log.error(f"{func.__name__}: giving up after {attempts} attempts")
                        raise
                    time.sleep(wait_seconds * attempt)
        return wrapper
    return decorator

def call_with_retries(func, *args, attempts=3, wait_seconds=5, **kwargs):
    for attempt in range(1, attempts + 1):
        try:
            return func(*args, **kwargs)
        except OperationalError as e:
            if "password authentication failed" in str(e.orig):
                log.error(f"{func.__name__}: bad credentials, not retrying")
                raise
            log.warning(f"{func.__name__}: attempt {attempt}/{attempts} failed: {e.orig}")
            if attempt == attempts:
                log.error(f"{func.__name__}: giving up after {attempts} attempts")
                raise
            time.sleep(wait_seconds * attempt)
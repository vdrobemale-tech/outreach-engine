import time
import functools
from typing import Callable, Any
from config.constants import MAX_RETRIES, RETRY_BACKOFF_BASE


def retry_on_rate_limit(max_retries: int = MAX_RETRIES, backoff_base: int = RETRY_BACKOFF_BASE):
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except RateLimitError:
                    if attempt == max_retries:
                        raise
                    wait = backoff_base ** attempt
                    time.sleep(wait)
                except APIError:
                    raise
            return None
        return wrapper
    return decorator


class APIError(Exception):
    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.status_code = status_code


class RateLimitError(APIError):
    pass


def safe_get(d: dict, *keys, default=None):
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, default)
    return d


def chunk_list(lst: list, size: int) -> list:
    return [lst[i:i + size] for i in range(0, len(lst), size)]
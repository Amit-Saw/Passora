from app.core.rate_limit import FixedWindowRateLimiter


def test_fixed_window_blocks_then_expires() -> None:
    now = [100.0]
    limiter = FixedWindowRateLimiter(clock=lambda: now[0])
    key = ("login", "127.0.0.1")

    assert limiter.hit(key, limit=2, window_seconds=60) is None
    assert limiter.hit(key, limit=2, window_seconds=60) is None

    retry_after = limiter.hit(key, limit=2, window_seconds=60)
    assert retry_after is not None
    assert 1 <= retry_after <= 60

    now[0] += 60
    assert limiter.hit(key, limit=2, window_seconds=60) is None


def test_keys_are_independent() -> None:
    limiter = FixedWindowRateLimiter(clock=lambda: 0.0)
    assert limiter.hit(("login", "a"), limit=1, window_seconds=60) is None
    assert limiter.hit(("login", "a"), limit=1, window_seconds=60) is not None
    assert limiter.hit(("login", "b"), limit=1, window_seconds=60) is None


def test_storage_is_bounded_and_expired_entries_are_pruned() -> None:
    now = [0.0]
    limiter = FixedWindowRateLimiter(max_keys=2, clock=lambda: now[0])
    for index in range(5):
        limiter.hit((str(index),), limit=1, window_seconds=1)
        now[0] += 1
    assert limiter.size <= 2


def test_non_positive_limits_disable_counting() -> None:
    limiter = FixedWindowRateLimiter(clock=lambda: 0.0)
    assert limiter.hit(("login", "a"), limit=0, window_seconds=60) is None
    assert limiter.hit(("login", "a"), limit=1, window_seconds=0) is None

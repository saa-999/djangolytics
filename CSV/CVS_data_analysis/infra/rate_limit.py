from django.core.cache import cache

class RateLimiter:
    @staticmethod
    def rate_limit_ok(identifier, limit=6, window_seconds=60):
        k = f"ratelimit:{identifier}"
        v = cache.get(k)
        if v is None:
            cache.set(k, 1, window_seconds)
            return True
        if v >= limit:
            return False
        cache.incr(k)
        return True

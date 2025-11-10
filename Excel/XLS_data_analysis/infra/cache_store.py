import uuid
from django.core.cache import cache
from ..core.constants import CACHE_TTL_SECONDS

class CacheStore:
    @staticmethod
    def cache_dataframe(df, session_key):
        key = f"exceldf:{session_key}:{uuid.uuid4().hex}"
        cache.set(key, df, CACHE_TTL_SECONDS)
        return key

    @staticmethod
    def get_cached_dataframe(cache_key):
        return cache.get(cache_key)

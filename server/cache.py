from redis import Redis
import json
from .core.config import settings
from functools import lru_cache

class RedisCache:
    def __init__(self, redis_url: str, cache_ttl_seconds: int | None = None):
        self.redis = Redis.from_url(redis_url, decode_responses=True)
        self.cache_ttl_seconds = cache_ttl_seconds

    def set(self, key: str, value: dict) -> bool | None:
        return self.redis.set(key, json.dumps(value), ex=self.cache_ttl_seconds)
    
    def get(self, key: str) -> dict | None:
        raw = self.redis.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    def delete(self, key: str):
        return self.redis.delete(key)

@lru_cache
def get_cache() -> RedisCache:
    
    return RedisCache(settings.redis_url, settings.cache_ttl_seconds) # создаем зависимость с кешем чтобы при каждом запросе не создавалось отдельное соединение
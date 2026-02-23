import redis.asyncio as redis
from app.configs.config import settings
from infrastructure.logging import logger

class CacheService:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

    async def get(self, key: str):
        try:
            value = await self.redis.get(key)
            return value
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None

    async def set(self, key: str, value: str, expire: int = 3600):
        try:
            await self.redis.set(key, value, ex=expire)
        except Exception as e:
            logger.error(f"Redis set error: {e}")

    async def close(self):
        await self.redis.close()

# Global instance
cache_service = CacheService()

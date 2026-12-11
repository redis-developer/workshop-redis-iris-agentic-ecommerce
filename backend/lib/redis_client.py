"""The Redis connection the whole app shares."""

from redis.asyncio import Redis

from backend.config import config

redis_client = Redis.from_url(config.redis_url, decode_responses=True)

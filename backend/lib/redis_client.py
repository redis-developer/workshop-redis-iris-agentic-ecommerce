"""The Redis connection the whole app shares."""

from redis.asyncio import BlockingConnectionPool, Redis

from backend.config import config

# The most connections the app opens to Redis at the same time. A page of products reads 24 records at once, and without a limit that
# opens 24 connections. The free Redis Cloud plan allows only 30 connections for everything on the database, including the Iris
# services, so a request that needs more than this waits for a free connection instead of being refused.
MOST_CONNECTIONS = 8

connection_pool = BlockingConnectionPool.from_url(config.redis_url, max_connections=MOST_CONNECTIONS, decode_responses=True)
redis_client = Redis(connection_pool=connection_pool)

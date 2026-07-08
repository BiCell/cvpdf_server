import aioredis
from fastapi import FastAPI
from config import settings


def register_redis(
        app: FastAPI,

) -> None:
    @app.on_event("startup")
    async def init_redis() -> None:
        app.state.redis = aioredis.from_url(settings.REDIS.BROKER)

    @app.on_event("shutdown")
    async def close_redis() -> None:
        await app.state.redis.close()

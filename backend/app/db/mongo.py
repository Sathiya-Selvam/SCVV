"""
MongoDB Connection (Motor - async)

Why we create this now:
- Backend modules will need DB access (duplicates, history, audit trail).
- Centralizing DB connection avoids repeated connections and bugs.
"""

from motor.motor_asyncio import AsyncIOMotorClient

from app.core.settings import settings


class MongoDB:
    client: AsyncIOMotorClient | None = None

    @classmethod
    def connect(cls) -> None:
        cls.client = AsyncIOMotorClient(settings.mongodb_url)

    @classmethod
    def close(cls) -> None:
        if cls.client is not None:
            cls.client.close()
            cls.client = None

    @classmethod
    def db(cls):
        if cls.client is None:
            raise RuntimeError("MongoDB client is not connected.")
        return cls.client[settings.mongodb_db_name]


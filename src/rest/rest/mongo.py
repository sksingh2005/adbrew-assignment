"""MongoDB connection management.

A single MongoClient is shared per process: it is thread-safe and maintains
its own connection pool, so it must not be created per request. It is built
lazily so importing modules (e.g. in unit tests) never opens a connection.
"""
from functools import lru_cache

from django.conf import settings
from pymongo import MongoClient
from pymongo.database import Database


@lru_cache(maxsize=None)
def get_client() -> MongoClient:
    config = settings.MONGO
    return MongoClient(
        host=config["HOST"],
        port=config["PORT"],
        # Fail fast (-> 503) instead of hanging the request when Mongo is down.
        serverSelectionTimeoutMS=config["SERVER_SELECTION_TIMEOUT_MS"],
        # Return timezone-aware datetimes (UTC) instead of naive ones.
        tz_aware=True,
    )


def get_database() -> Database:
    return get_client()[settings.MONGO["DB_NAME"]]

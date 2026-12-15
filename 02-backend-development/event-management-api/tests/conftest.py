
import pytest
from pymongo import MongoClient
from fastapi.testclient import TestClient

from app.main import app
from app.config import MONGODB_URI, MONGODB_TEST_DATABASE, MONGODB_COLLECTION

from app.database import mongodb
from app.storage import event_storage, user_storage, token_storage
from app.services import auth_dependency
from app.storage import registration_storage


@pytest.fixture(scope="session")
def mongo_test_db():
    sync_client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=5000
    )

    async_database = mongodb.client[MONGODB_TEST_DATABASE]
    sync_database = sync_client[MONGODB_TEST_DATABASE]

    events_async = async_database[MONGODB_COLLECTION]
    users_async = async_database["users"]
    refresh_async = async_database["refresh_tokens"]

    events_sync = sync_database[MONGODB_COLLECTION]
    users_sync = sync_database["users"]
    refresh_sync = sync_database["refresh_tokens"]
    registrations_async = async_database["registrations"]
    registrations_sync = sync_database["registrations"]

    # Save original application collections.
    originals = {
        "mongodb_events": mongodb.events_collection,
        "mongodb_users": mongodb.users_collection,
        "mongodb_refresh": mongodb.refresh_tokens_collection,
        "event_storage": event_storage.events_collection,
        "user_storage": user_storage.users_collection,
        "token_storage": token_storage.refresh_tokens_collection,
        "auth_dependency": auth_dependency.users_collection,
        "mongodb_registrations": mongodb.registrations_collection,
        "registration_storage": registration_storage.registrations_collection,
        "registration_storage_events": registration_storage.events_collection,
        
    }

    # Redirect application collections to the test database.
    mongodb.events_collection = events_async
    mongodb.users_collection = users_async
    mongodb.refresh_tokens_collection = refresh_async
    mongodb.registrations_collection = registrations_async

    event_storage.events_collection = events_async
    user_storage.users_collection = users_async
    token_storage.refresh_tokens_collection = refresh_async
    auth_dependency.users_collection = users_async
    registration_storage.registrations_collection = registrations_async
    registration_storage.events_collection = events_async

    # Create test indexes.
    users_sync.create_index("email", unique=True)
    refresh_sync.create_index("token_id", unique=True)
    refresh_sync.create_index("expires_at", expireAfterSeconds=0)
    registrations_sync.create_index([("user_id", 1), ("event_id", 1)], unique=True,)

    try:
        yield {
            "events": events_sync,
            "users": users_sync,
            "refresh_tokens": refresh_sync,
            "registrations": registrations_sync,
        }
    finally:
        # Restore original application collections.
        mongodb.events_collection = originals["mongodb_events"]
        mongodb.users_collection = originals["mongodb_users"]
        mongodb.refresh_tokens_collection = originals["mongodb_refresh"]
        mongodb.registrations_collection = originals["mongodb_registrations"]

        event_storage.events_collection = originals["event_storage"]
        user_storage.users_collection = originals["user_storage"]
        token_storage.refresh_tokens_collection = originals["token_storage"]
        auth_dependency.users_collection = originals["auth_dependency"]
        registration_storage.registrations_collection = originals["registration_storage"]
        registration_storage.events_collection = originals["registration_storage_events"]

        sync_client.drop_database(MONGODB_TEST_DATABASE)
        sync_client.close()


@pytest.fixture(scope="session")
def mongo_test_collection(mongo_test_db):
    return mongo_test_db["events"]


@pytest.fixture(scope="session")
def client(mongo_test_db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_test_collections(mongo_test_db):
    for collection in mongo_test_db.values():
        collection.delete_many({})

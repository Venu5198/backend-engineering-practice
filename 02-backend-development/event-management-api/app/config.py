
import os

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://127.0.0.1:27017",
)

MONGODB_DATABASE = os.getenv(
    "MONGODB_DATABASE",
    "event_management",
)

MONGODB_COLLECTION = os.getenv(
    "MONGODB_COLLECTION",
    "event",
)

MONGODB_TEST_DATABASE = os.getenv(
    "MONGODB_TEST_DATABASE",
    "event_management_test",
)

REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)
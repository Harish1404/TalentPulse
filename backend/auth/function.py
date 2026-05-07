"""
Auth service entrypoint for FastAPI and AWS Lambda.
"""

import logging
import os

from fastapi import FastAPI
from mangum import Mangum

from postgres_service import get_postgres_version
from mongo_service import get_mongo_version
from routes import router

app = FastAPI()
app.include_router(router)

# Configure logging for Lambda
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# PostgreSQL connection string
PG_CONFIG = (
    f"host={os.getenv('POSTGRES_HOST', 'localhost')} "
    f"port={os.getenv('POSTGRES_PORT', '5432')} "
    f"user={os.getenv('POSTGRES_USER', 'test')} "
    f"password={os.getenv('POSTGRES_PASS', 'test')} "
    f"dbname={os.getenv('POSTGRES_NAME', 'test')} "
    f"connect_timeout=15"
)

# MongoDB configuration
_mongo_host = os.getenv("MONGO_HOST", "")
_mongo_user = os.getenv("MONGO_USER", "")
_mongo_pass = os.getenv("MONGO_PASS", "")
_is_local = os.getenv("IS_LOCAL", "false") == "true"

MONGO_CONFIG = {
    "host": _mongo_host,
    "port": int(os.getenv("MONGO_PORT", "27017")),
    "serverSelectionTimeoutMS": 5000,
    "socketTimeoutMS": 45000,
    **({"username": _mongo_user, "password": _mongo_pass, "authSource": os.getenv("MONGO_NAME", "admin")} if _mongo_user else {}),
    **({"tls": True, "tlsAllowInvalidCertificates": True, "retryWrites": False} if not _is_local else {}),
} if _mongo_host else None


@app.get("/")
def home():
    return {"message": "Auth service is ready"}


@app.get("/db-check")
def db_check():
    try:
        pg_version = get_postgres_version(PG_CONFIG)
        mongo_version = get_mongo_version(MONGO_CONFIG) if MONGO_CONFIG else None
        return {
            "message": "Database connectivity OK",
            "postgres": pg_version,
            "mongodb": mongo_version,
        }
    except Exception as e:
        logger.error("DB check error: %s", str(e))
        return {
            "error": "Failed to retrieve database versions",
            "message": str(e),
        }

@app.get("/health")
def health_check():
    return {"status": "healthy"}


# def handler(event=None, context=None):
#     logger.debug("Received event: %s", event)
#     logger.debug("Received context: %s", context)

#     try:
#         pg_version = get_postgres_version(PG_CONFIG)
#         mongo_version = get_mongo_version(MONGO_CONFIG) if MONGO_CONFIG else None

#         logger.info("PostgreSQL Version: %s", pg_version)
#         logger.info("MongoDB Version: %s", mongo_version)

#         return {
#             "statusCode": 200,
#             "headers": {"Content-Type": "application/json"},
#             "body": json.dumps({
#                 "message": "Hello, World!",
#                 "postgres": pg_version,
#                 "mongodb": mongo_version,
#             }),
#         }
#     except Exception as e:
#         logger.error("Handler error: %s", str(e))
#         return {
#             "statusCode": 500,
#             "headers": {"Content-Type": "application/json"},
#             "body": json.dumps({
#                 "error": "Failed to retrieve database versions",
#                 "message": str(e),
#             }),
#         }


# Strip the CloudFront prefix (/api/auth-service) before routing to FastAPI.
# Locally the Lambda URL is called directly so no prefix stripping is needed.
# _base_path = None if os.getenv("IS_LOCAL", "false") == "true" else "/api/auth-service"
handler = Mangum(app)


# Local test
if __name__ == "__main__":
    print(handler())
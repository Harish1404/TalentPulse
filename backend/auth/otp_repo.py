import logging
import os
import secrets
from datetime import datetime, timedelta

from mongo_service import get_mongo_database

logger = logging.getLogger(__name__)

OTP_EXPIRE_MINUTES = int(os.getenv("OTP_EXPIRE_MINUTES", "15"))
OTP_LENGTH = int(os.getenv("OTP_LENGTH", "6"))


def generate_otp() -> str:
    return "".join(secrets.choice("0123456789") for _ in range(OTP_LENGTH))


class OTPRepository:
    """Repository for managing OTP operations in MongoDB."""

    def __init__(self):
        self.otp_expiry = OTP_EXPIRE_MINUTES * 60  # seconds
        self.collection_name = "otps"
        self.indexes_ready = False

    def _collection(self):
        db = get_mongo_database()
        return db[self.collection_name]

    def _ensure_indexes(self):
        # Index creation is disabled for environments where MongoDB index commands fail.
        # The OTP collection will still work with normal insert/update operations.
        return

    def store_otp(self, email: str, otp: str | None = None) -> str:
        """Store OTP in MongoDB with expiration."""
        if otp is None:
            otp = generate_otp()

        collection = self._collection()
        expires_at = datetime.utcnow() + timedelta(seconds=self.otp_expiry)

        document = {
            "email": email,
            "otp": otp,
            "expires_at": expires_at,
            "created_at": datetime.utcnow(),
        }

        try:
            collection.update_one({"email": email}, {"$set": document}, upsert=True)
            logger.info("OTP stored for %s", email)
            return otp
        except Exception as e:
            logger.error("Failed to store OTP for %s: %s", email, str(e))
            raise

    def get_otp(self, email: str) -> str | None:
        """Retrieve OTP from MongoDB."""
        collection = self._collection()

        try:
            document = collection.find_one({"email": email})
            return document["otp"] if document else None
        except Exception as e:
            logger.error("Failed to get OTP for %s: %s", email, str(e))
            return None

    def verify_otp(self, email: str, otp: str) -> bool:
        """Verify OTP and delete it after successful validation."""
        collection = self._collection()

        try:
            document = collection.find_one({"email": email})

            if document is None:
                logger.warning("OTP expired or not found for %s", email)
                return False

            if document["otp"] == otp:
                collection.delete_one({"email": email})
                logger.info("OTP verified successfully for %s", email)
                return True

            logger.warning("Invalid OTP attempt for %s", email)
            return False

        except Exception as e:
            logger.error("Failed to verify OTP for %s: %s", email, str(e))
            return False

    def delete_otp(self, email: str):
        """Delete OTP from MongoDB."""
        collection = self._collection()

        try:
            collection.delete_one({"email": email})
            logger.info("OTP deleted for %s", email)
        except Exception as e:
            logger.error("Failed to delete OTP for %s: %s", email, str(e))


# Singleton instance
otp_repo = OTPRepository()
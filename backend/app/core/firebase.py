import logging
import firebase_admin
from firebase_admin import credentials, firestore, auth
from app.core.config import settings

logger = logging.getLogger("careflow.firebase")

_db = None


def init_firebase():
    global _db
    if not firebase_admin._apps:
        try:
            if settings.FIREBASE_CREDENTIALS_PATH and os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)
                logger.info("Firebase initialized with credentials file.")
            else:
                # Default app initialization (for Cloud Run or local emulator)
                firebase_admin.initialize_app()
                logger.info("Firebase initialized with default credentials.")
            _db = firestore.client()
        except Exception as e:
            logger.warning(f"Firebase initialization skipped or failed: {e}")
            _db = None
    return _db


def get_db():
    global _db
    if _db is None:
        _db = init_firebase()
    return _db

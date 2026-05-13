import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=int(os.getenv("JWT_ACCESS_MINUTES", "30")))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.getenv("JWT_REFRESH_DAYS", "7")))

    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    DB_NAME = os.getenv("DB_NAME", "customer_behavior")
    ACTIVITY_COLLECTION = os.getenv("ACTIVITY_COLLECTION", "activities")

    USERS_COLLECTION = "users"
    SESSIONS_COLLECTION = "sessions"
    ALERTS_COLLECTION = "alerts"
    SNAPSHOTS_COLLECTION = "analytics_snapshots"
    RECOMMENDATIONS_COLLECTION = "recommendations"

    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
    SOCKETIO_ASYNC_MODE = os.getenv("SOCKETIO_ASYNC_MODE", "threading")

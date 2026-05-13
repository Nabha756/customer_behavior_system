import os


class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    DB_NAME = os.getenv("DB_NAME", "customer_behavior")
    ACTIVITY_COLLECTION = os.getenv("ACTIVITY_COLLECTION", "activities")
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

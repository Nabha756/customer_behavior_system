from pymongo import MongoClient
from pymongo.errors import PyMongoError


class MongoDBClient:
    """MongoDB connection utility wrapper."""

    def __init__(self, uri: str, db_name: str):
        self.uri = uri
        self.db_name = db_name
        self.client = None
        self.db = None

    def connect(self):
        try:
            self.client = MongoClient(self.uri)
            self.db = self.client[self.db_name]
            # Trigger a quick health check on server availability.
            self.client.admin.command("ping")
            return self.db
        except PyMongoError as exc:
            raise RuntimeError(f"Failed to connect to MongoDB: {exc}") from exc

    def get_collection(self, collection_name: str):
        if self.db is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.db[collection_name]

    def close(self):
        if self.client:
            self.client.close()

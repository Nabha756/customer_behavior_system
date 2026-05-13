from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO

from database.mongo import MongoDBClient


jwt = JWTManager()
socketio = SocketIO(cors_allowed_origins="*")
mongo_client: MongoDBClient | None = None

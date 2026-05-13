from flask import Flask, jsonify, render_template
from flask_cors import CORS
from pymongo import DESCENDING
from dotenv import load_dotenv

from backend.api import register_blueprints
from backend.api.activities import ensure_activity_indexes
from backend.core.config import Config
from backend.core.errors import register_error_handlers
from backend.core.extensions import jwt, mongo_client, socketio
from backend.core.logger import configure_logging, setup_request_logging
from backend.realtime.socket_handlers import register_socket_handlers
from database.mongo import MongoDBClient


def create_app():
    load_dotenv()
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(Config())
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    configure_logging()
    setup_request_logging(app)
    jwt.init_app(app)
    socketio.init_app(app, async_mode=app.config["SOCKETIO_ASYNC_MODE"])

    global mongo_client
    mongo_client = MongoDBClient(app.config["MONGO_URI"], app.config["DB_NAME"])
    db = mongo_client.connect()

    collections = {
        "activities": db[app.config["ACTIVITY_COLLECTION"]],
        "users": db[app.config["USERS_COLLECTION"]],
        "sessions": db[app.config["SESSIONS_COLLECTION"]],
        "alerts": db[app.config["ALERTS_COLLECTION"]],
        "analytics_snapshots": db[app.config["SNAPSHOTS_COLLECTION"]],
        "recommendations": db[app.config["RECOMMENDATIONS_COLLECTION"]],
    }
    app.config["COLLECTIONS"] = collections

    collections["users"].create_index("email", unique=True)
    collections["alerts"].create_index([("timestamp", DESCENDING)])
    collections["analytics_snapshots"].create_index([("created_at", DESCENDING)])
    ensure_activity_indexes(app)

    register_blueprints(app)
    register_socket_handlers()
    register_error_handlers(app)

    @app.route("/")
    def dashboard():
        return render_template("index.html")

    @app.route("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "mongo_uri": app.config["MONGO_URI"],
                "db_name": app.config["DB_NAME"],
                "collection_name": app.config["ACTIVITY_COLLECTION"],
            }
        ), 200

    return app

from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import (
    get_jwt_identity,
    jwt_required,
    create_access_token,
)
from pymongo.errors import DuplicateKeyError

from backend.core.auth_utils import hash_password, issue_tokens, verify_password
from backend.core.validation import require_fields


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    payload = request.get_json(silent=True) or {}
    err = require_fields(payload, ["email", "password", "name"])
    if err:
        return err

    users = current_app.config["COLLECTIONS"]["users"]
    doc = {
        "email": payload["email"].lower(),
        "name": payload["name"],
        "password_hash": hash_password(payload["password"]),
        "role": "admin",
        "created_at": datetime.now(timezone.utc),
    }
    try:
        users.insert_one(doc)
    except DuplicateKeyError:
        return jsonify({"error": "Email already registered"}), 409

    tokens = issue_tokens(doc["email"])
    return jsonify({"message": "registered", "user": {"email": doc["email"], "name": doc["name"]}, **tokens}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True) or {}
    err = require_fields(payload, ["email", "password"])
    if err:
        return err
    users = current_app.config["COLLECTIONS"]["users"]
    user = users.find_one({"email": payload["email"].lower()})
    if not user or not verify_password(payload["password"], user["password_hash"]):
        return jsonify({"error": "Invalid credentials"}), 401
    tokens = issue_tokens(user["email"])
    return jsonify({"message": "login success", "user": {"email": user["email"], "name": user.get("name", "")}, **tokens})


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    return jsonify({"access_token": create_access_token(identity=identity)})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    identity = get_jwt_identity()
    users = current_app.config["COLLECTIONS"]["users"]
    user = users.find_one({"email": identity}, {"password_hash": 0})
    if not user:
        return jsonify({"error": "User not found"}), 404
    user["_id"] = str(user["_id"])
    return jsonify(user)


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    return jsonify({"message": "Logout successful. Delete tokens on client side."}), 200

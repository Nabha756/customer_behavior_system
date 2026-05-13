from datetime import datetime, timezone

from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def issue_tokens(identity: str):
    now = datetime.now(timezone.utc).isoformat()
    return {
        "access_token": create_access_token(identity=identity, additional_claims={"issued_at": now}),
        "refresh_token": create_refresh_token(identity=identity, additional_claims={"issued_at": now}),
    }

from flask import current_app, request
from flask_jwt_extended import decode_token

from backend.core.extensions import socketio
from backend.services.presence_service import PresenceTracker


presence_tracker = PresenceTracker(timeout_seconds=120)


def _extract_identity(auth_header):
    if not auth_header:
        return None
    token = auth_header.replace("Bearer ", "").strip()
    if not token:
        return None
    try:
        decoded = decode_token(token)
        return decoded.get("sub")
    except Exception:
        return None


def register_socket_handlers():
    @socketio.on("connect", namespace="/live")
    def on_connect(auth=None):
        auth_header = None
        if isinstance(auth, dict):
            auth_header = auth.get("Authorization")
        user_id = _extract_identity(auth_header) or "anonymous"
        presence_tracker.heartbeat(user_id)
        socketio.emit(
            "presence:update",
            {"active_users": presence_tracker.active_users(), "count": len(presence_tracker.active_users())},
            namespace="/live",
        )
        current_app.logger.info("socket connect sid=%s user=%s", request.sid, user_id)

    @socketio.on("heartbeat", namespace="/live")
    def on_heartbeat(data):
        user_id = (data or {}).get("user_id", "anonymous")
        presence_tracker.heartbeat(user_id)
        socketio.emit(
            "presence:update",
            {"active_users": presence_tracker.active_users(), "count": len(presence_tracker.active_users())},
            namespace="/live",
        )

    @socketio.on("disconnect", namespace="/live")
    def on_disconnect():
        socketio.emit(
            "presence:update",
            {"active_users": presence_tracker.active_users(), "count": len(presence_tracker.active_users())},
            namespace="/live",
        )
        current_app.logger.info("socket disconnect sid=%s", request.sid)

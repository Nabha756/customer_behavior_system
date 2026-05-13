from datetime import datetime, timedelta, timezone


class PresenceTracker:
    def __init__(self, timeout_seconds=120):
        self.timeout = timedelta(seconds=timeout_seconds)
        self._online = {}

    def heartbeat(self, user_id):
        self._online[user_id] = datetime.now(timezone.utc)

    def disconnect(self, user_id):
        self._online.pop(user_id, None)

    def active_users(self):
        now = datetime.now(timezone.utc)
        stale = [uid for uid, ts in self._online.items() if now - ts > self.timeout]
        for uid in stale:
            self._online.pop(uid, None)
        return list(self._online.keys())

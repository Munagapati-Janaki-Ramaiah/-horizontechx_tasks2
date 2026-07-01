from datetime import datetime, timezone


class ChatHistory:
    def __init__(self):
        self._sessions = {}

    def add(self, session_id, role, content, metadata=None):
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if metadata:
            message["metadata"] = metadata

        self._sessions.setdefault(session_id, []).append(message)
        return message

    def get(self, session_id):
        return self._sessions.get(session_id, [])

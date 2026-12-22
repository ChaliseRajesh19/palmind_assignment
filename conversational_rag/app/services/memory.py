import json
from redis import Redis
from app.core.config import get_settings

class ConversationMemory:
    def __init__(self) -> None:
        settings = get_settings()
        self.redis = Redis.from_url(settings.redis_url, decode_responses=True)
        self.ttl = settings.redis_ttl_seconds
        self.history_limit = settings.history_limit

    def history(self, session_id: str) -> list[dict[str, str]]:
        raw = self.redis.get(f"chat:{session_id}:history")
        return json.loads(raw) if raw else []

    def append_turn(self, session_id: str, user_message: str, assistant_message: str) -> None:
        history = self.history(session_id)
        history.extend([{"role": "user", "content": user_message}, {"role": "assistant", "content": assistant_message}])
        history = history[-self.history_limit * 2:]
        self.redis.set(f"chat:{session_id}:history", json.dumps(history), ex=self.ttl)

    def get_booking_state(self, session_id: str) -> dict[str, str]:
        raw = self.redis.get(f"chat:{session_id}:booking")
        return json.loads(raw) if raw else {}

    def set_booking_state(self, session_id: str, state: dict[str, str]) -> None:
        self.redis.set(f"chat:{session_id}:booking", json.dumps(state), ex=self.ttl)

    def clear_booking_state(self, session_id: str) -> None:
        self.redis.delete(f"chat:{session_id}:booking")

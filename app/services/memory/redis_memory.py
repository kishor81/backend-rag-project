import json
from typing import List, Dict, Any
import redis
from app.core.config import settings

redis_client: redis.Redis = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)


def save_message(session_id: str, role: str, content: str) -> None:
    key: str = f"chat:{session_id}"
    redis_client.rpush(key, json.dumps({"role": role, "content": content}))


def get_chat_history(session_id: str) -> List[Dict[str, Any]]:
    key: str = f"chat:{session_id}"
    messages: List[str] = redis_client.lrange(key, 0, -1)
    return [json.loads(m) for m in messages]


def clear_chat_history(session_id: str) -> None:
    redis_client.delete(f"chat:{session_id}")
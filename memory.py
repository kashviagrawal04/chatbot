import json
import redis
from typing import List, Dict, Optional

class ShortTermMemory:
    def __init__(self, host='localhost', port=6379, ttl_seconds=86400, max_messages=10):
        try:
            self.client = redis.Redis(host=host, port=port, decode_responses=True)
            self.client.ping()
            self.available = True
        except Exception as e:
            print(f"Redis not available: {e}")
            self.available = False
        
        self.ttl = ttl_seconds
        self.max_messages = max_messages

    def _get_key(self, user_id: int) -> str:
        return f"chat_history:{user_id}"

    def get_history(self, user_id: int) -> List[Dict[str, str]]:
        if not self.available:
            return []
            
        key = self._get_key(user_id)
        data = self.client.get(key)
        if data:
            return json.loads(data)
        return []

    def save_history(self, user_id: int, history: List[Dict[str, str]]):
        if not self.available:
            return
            
        key = self._get_key(user_id)
        # Keep only the last N messages to fit in prompt easily
        trimmed_history = history[-self.max_messages:]
        self.client.setex(key, self.ttl, json.dumps(trimmed_history))

    def add_message(self, user_id: int, role: str, content: str):
        if not self.available:
            return
            
        history = self.get_history(user_id)
        history.append({"role": role, "content": content})
        self.save_history(user_id, history)
        
    def clear_history(self, user_id: int):
        if not self.available:
            return
        self.client.delete(self._get_key(user_id))

# Create a singleton instance
memory = ShortTermMemory()

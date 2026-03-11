import json
import os
from datetime import datetime

LOGS_FILE = os.path.join(os.path.dirname(__file__), 'chat_logs.json')

class ChatLogger:
    def __init__(self):
        if not os.path.exists(LOGS_FILE):
            with open(LOGS_FILE, 'w') as f:
                json.dump([], f)

    def log(self, session_id, user_message, bot_response):
        logs = self._load()
        logs.append({
            'id': f"log_{len(logs)+1}",
            'session_id': session_id,
            'user_message': user_message,
            'bot_response': bot_response[:200],
            'timestamp': datetime.now().isoformat()
        })
        logs = logs[-1000:]
        with open(LOGS_FILE, 'w') as f:
            json.dump(logs, f, indent=2)

    def log_feedback(self, session_id, rating, message_id):
        logs = self._load()
        for log in reversed(logs):
            if log.get('session_id') == session_id:
                log['feedback_rating'] = rating
                log['feedback_message_id'] = message_id
                break
        with open(LOGS_FILE, 'w') as f:
            json.dump(logs, f, indent=2)

    def get_logs(self):
        return self._load()[-100:]

    def _load(self):
        try:
            with open(LOGS_FILE) as f:
                return json.load(f)
        except:
            return []

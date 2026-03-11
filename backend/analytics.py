import json
import os
from datetime import datetime
from collections import defaultdict

ANALYTICS_FILE = os.path.join(os.path.dirname(__file__), 'analytics_data.json')

class Analytics:
    def __init__(self):
        self.data = self._load()

    def _load(self):
        if os.path.exists(ANALYTICS_FILE):
            with open(ANALYTICS_FILE) as f:
                return json.load(f)
        return {
            'total_messages': 0,
            'intent_counts': {},
            'hourly_activity': defaultdict(int),
            'feedback_ratings': [],
            'daily_counts': {}
        }

    def _save(self):
        with open(ANALYTICS_FILE, 'w') as f:
            json.dump(self.data, f, indent=2)

    def record(self, message, intent):
        self.data['total_messages'] = self.data.get('total_messages', 0) + 1
        intents = self.data.get('intent_counts', {})
        intents[intent] = intents.get(intent, 0) + 1
        self.data['intent_counts'] = intents

        today = datetime.now().strftime('%Y-%m-%d')
        daily = self.data.get('daily_counts', {})
        daily[today] = daily.get(today, 0) + 1
        self.data['daily_counts'] = daily

        hour = datetime.now().strftime('%H')
        hourly = self.data.get('hourly_activity', {})
        hourly[hour] = hourly.get(hour, 0) + 1
        self.data['hourly_activity'] = hourly
        self._save()

    def record_feedback(self, rating):
        ratings = self.data.get('feedback_ratings', [])
        ratings.append({'rating': rating, 'time': datetime.now().isoformat()})
        self.data['feedback_ratings'] = ratings[-500:]
        self._save()

    def get_summary(self):
        intents = self.data.get('intent_counts', {})
        sorted_intents = sorted(intents.items(), key=lambda x: x[1], reverse=True)
        ratings = self.data.get('feedback_ratings', [])
        avg_rating = sum(r['rating'] for r in ratings) / len(ratings) if ratings else 0

        return {
            'total_messages': self.data.get('total_messages', 0),
            'top_intents': sorted_intents[:10],
            'daily_counts': self.data.get('daily_counts', {}),
            'hourly_activity': self.data.get('hourly_activity', {}),
            'total_feedback': len(ratings),
            'avg_rating': round(avg_rating, 2),
            'rating_distribution': self._rating_dist(ratings)
        }

    def _rating_dist(self, ratings):
        dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for r in ratings:
            dist[r['rating']] = dist.get(r['rating'], 0) + 1
        return dist

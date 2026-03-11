from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import re
import uuid
import os
from rules_engine import RulesEngine
from analytics import Analytics
from logger import ChatLogger

app = Flask(__name__)
CORS(app)

engine = RulesEngine()
analytics = Analytics()
logger = ChatLogger()

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id', str(uuid.uuid4()))
    context = data.get('context', {})

    if not user_message:
        return jsonify({'error': 'Empty message'}), 400

    response = engine.get_response(user_message, context)
    logger.log(session_id, user_message, response['message'])
    analytics.record(user_message, response['intent'])

    return jsonify({
        'session_id': session_id,
        'message': response['message'],
        'quick_replies': response.get('quick_replies', []),
        'intent': response.get('intent', 'unknown'),
        'context': response.get('context', {}),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/feedback', methods=['POST'])
def feedback():
    data = request.json
    session_id = data.get('session_id')
    rating = data.get('rating')
    message_id = data.get('message_id')
    logger.log_feedback(session_id, rating, message_id)
    analytics.record_feedback(rating)
    return jsonify({'status': 'ok'})

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    return jsonify(analytics.get_summary())

@app.route('/api/rules', methods=['GET'])
def get_rules():
    return jsonify(engine.get_rules_list())

@app.route('/api/rules', methods=['POST'])
def add_rule():
    data = request.json
    result = engine.add_rule(data)
    return jsonify(result)

@app.route('/api/rules/<rule_id>', methods=['PUT'])
def update_rule(rule_id):
    data = request.json
    result = engine.update_rule(rule_id, data)
    return jsonify(result)

@app.route('/api/rules/<rule_id>', methods=['DELETE'])
def delete_rule(rule_id):
    result = engine.delete_rule(rule_id)
    return jsonify(result)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify(logger.get_logs())

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'rules_count': len(engine.rules)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)  
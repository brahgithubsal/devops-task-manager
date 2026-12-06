"""
DevOps Task Manager — Backend REST API
Flask application with PostgreSQL for the DevOps Bootcamp Final Project.
"""

import os
from datetime import datetime
from flask import Flask, jsonify, request, Response
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.environ.get(
    'DATABASE_URL',
    'postgresql://taskuser:change_me@localhost:5432/taskmanager'
)


def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT DEFAULT '',
            status VARCHAR(20) DEFAULT 'pending'
                CHECK (status IN ('pending', 'in_progress', 'completed')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()


def _serialize_task(task):
    if task is None:
        return None
    task = dict(task)
    for field in ('created_at', 'updated_at'):
        if isinstance(task.get(field), datetime):
            task[field] = task[field].isoformat()
    return task


@app.route('/api/health')
def health():
    return jsonify({"status": "healthy"})


@app.route('/metrics')
def metrics():
    """Prometheus scrape endpoint (text exposition format)."""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute('SELECT * FROM tasks ORDER BY created_at DESC')
    tasks = [_serialize_task(t) for t in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(tasks)


@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute('SELECT * FROM tasks WHERE id = %s', (task_id,))
    task = cur.fetchone()
    cur.close()
    conn.close()
    if task is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(_serialize_task(task))


@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({"error": "Title is required"}), 400
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(
        'INSERT INTO tasks (title, description, status) VALUES (%s, %s, %s) RETURNING *',
        (data['title'], data.get('description', ''), data.get('status', 'pending'))
    )
    task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return jsonify(_serialize_task(task)), 201


@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(
        '''UPDATE tasks SET title=%s, description=%s, status=%s,
           updated_at=CURRENT_TIMESTAMP WHERE id=%s RETURNING *''',
        (data.get('title'), data.get('description', ''),
         data.get('status', 'pending'), task_id)
    )
    task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if task is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(_serialize_task(task))


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM tasks WHERE id = %s RETURNING id', (task_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if deleted is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"message": "Task deleted successfully"}), 200


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)

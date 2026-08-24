"""
Test suite for the DevOps Task Manager REST API.
All database calls are mocked so tests run without PostgreSQL.
"""

import json
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime


def _mock_db():
    """Create a mock database connection and cursor."""
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_conn.cursor.return_value = mock_cur
    return mock_conn, mock_cur


NOW = datetime(2026, 1, 15, 10, 30, 0)


# ---------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------

class TestHealth:
    def test_health_returns_200(self, client):
        """GET /api/health should return status healthy."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


# ---------------------------------------------------------------
# Task CRUD endpoints
# ---------------------------------------------------------------

class TestCreateTask:
    @patch('app.get_db_connection')
    def test_create_task_success(self, mock_get_db, client):
        """POST /api/tasks with valid data should return 201."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = {
            'id': 1,
            'title': 'Deploy to K8s',
            'description': 'Create manifests',
            'status': 'pending',
            'created_at': NOW,
            'updated_at': NOW,
        }
        response = client.post(
            '/api/tasks',
            data=json.dumps({
                'title': 'Deploy to K8s',
                'description': 'Create manifests',
            }),
            content_type='application/json',
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Deploy to K8s'
        assert data['status'] == 'pending'

    def test_create_task_no_title(self, client):
        """POST /api/tasks without title should return 400."""
        response = client.post(
            '/api/tasks',
            data=json.dumps({'description': 'Missing title'}),
            content_type='application/json',
        )
        assert response.status_code == 400

    def test_create_task_empty_body(self, client):
        """POST /api/tasks with empty body should return 400."""
        response = client.post(
            '/api/tasks',
            data=json.dumps({}),
            content_type='application/json',
        )
        assert response.status_code == 400


class TestGetTasks:
    @patch('app.get_db_connection')
    def test_get_tasks_empty(self, mock_get_db, client):
        """GET /api/tasks should return empty list when no tasks."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchall.return_value = []
        response = client.get('/api/tasks')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data == []

    @patch('app.get_db_connection')
    def test_get_tasks_with_data(self, mock_get_db, client):
        """GET /api/tasks should return list of tasks."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchall.return_value = [
            {'id': 1, 'title': 'Task 1', 'description': '',
             'status': 'pending', 'created_at': NOW, 'updated_at': NOW},
        ]
        response = client.get('/api/tasks')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 1


class TestGetTask:
    @patch('app.get_db_connection')
    def test_get_task_found(self, mock_get_db, client):
        """GET /api/tasks/<id> should return the task."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = {
            'id': 1, 'title': 'Task 1', 'description': '',
            'status': 'pending', 'created_at': NOW, 'updated_at': NOW,
        }
        response = client.get('/api/tasks/1')
        assert response.status_code == 200

    @patch('app.get_db_connection')
    def test_get_task_not_found(self, mock_get_db, client):
        """GET /api/tasks/<id> should return 404 for unknown id."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = None
        response = client.get('/api/tasks/999')
        assert response.status_code == 404


class TestUpdateTask:
    @patch('app.get_db_connection')
    def test_update_task_success(self, mock_get_db, client):
        """PUT /api/tasks/<id> should update and return the task."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = {
            'id': 1, 'title': 'Updated', 'description': 'New desc',
            'status': 'completed', 'created_at': NOW, 'updated_at': NOW,
        }
        response = client.put(
            '/api/tasks/1',
            data=json.dumps({
                'title': 'Updated',
                'description': 'New desc',
                'status': 'completed',
            }),
            content_type='application/json',
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'completed'

    @patch('app.get_db_connection')
    def test_update_task_not_found(self, mock_get_db, client):
        """PUT /api/tasks/<id> should return 404 for unknown id."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = None
        response = client.put(
            '/api/tasks/999',
            data=json.dumps({'title': 'X', 'status': 'pending'}),
            content_type='application/json',
        )
        assert response.status_code == 404


class TestDeleteTask:
    @patch('app.get_db_connection')
    def test_delete_task_success(self, mock_get_db, client):
        """DELETE /api/tasks/<id> should return 200."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = (1,)
        response = client.delete('/api/tasks/1')
        assert response.status_code == 200

    @patch('app.get_db_connection')
    def test_delete_task_not_found(self, mock_get_db, client):
        """DELETE /api/tasks/<id> should return 404 for unknown id."""
        mock_conn, mock_cur = _mock_db()
        mock_get_db.return_value = mock_conn
        mock_cur.fetchone.return_value = None
        response = client.delete('/api/tasks/999')
        assert response.status_code == 404

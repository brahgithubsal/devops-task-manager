"""
Pytest fixtures for the DevOps Task Manager backend tests.
Uses mocking so tests run without a real PostgreSQL database.
"""

import pytest
import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app as flask_app


@pytest.fixture
def app():
    """Create application instance for testing."""
    flask_app.config['TESTING'] = True
    return flask_app


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()

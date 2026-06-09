import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'todo_project'))

import pytest
from todo_project import app, db, bcrypt
from todo_project.models import User, Task
from todo_project.routes import login_attempts


@pytest.fixture(autouse=True)
def _setup_app_context():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = False
    app.config['SERVER_NAME'] = 'localhost'

    login_attempts.clear()

    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def runner():
    return app.test_cli_runner()


@pytest.fixture
def test_user(client):
    client.post('/register', data={
        'username': 'testuser',
        'password': 'Test@123456',
        'confirm_password': 'Test@123456'
    })
    return User.query.filter_by(username='testuser').first()


@pytest.fixture
def logged_client(client, test_user):
    client.post('/login', data={
        'username': 'testuser',
        'password': 'Test@123456'
    })
    return client


@pytest.fixture
def second_user():
    pw_hash = bcrypt.generate_password_hash('Pass@123456').decode('utf-8')
    user = User(username='user2', password=pw_hash)
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def task_in_db(test_user):
    task = Task(content='Test task content', author=test_user)
    db.session.add(task)
    db.session.commit()
    return task

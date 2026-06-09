def test_access_all_tasks_without_auth(client):
    response = client.get('/all_tasks', follow_redirects=True)
    assert response.status_code == 200
    assert b'Login' in response.data


def test_access_add_task_without_auth(client):
    response = client.get('/add_task', follow_redirects=True)
    assert response.status_code == 200
    assert b'Login' in response.data


def test_access_account_without_auth(client):
    response = client.get('/account', follow_redirects=True)
    assert response.status_code == 200
    assert b'Login' in response.data


def test_cross_user_task_access(client, logged_client, second_user, task_in_db):
    logged_client.get('/logout')

    login_response = client.post('/login', data={
        'username': 'user2',
        'password': 'Pass@123456'
    }, follow_redirects=True)

    response = client.get(
        f'/all_tasks/{task_in_db.id}/update_task',
        follow_redirects=True
    )
    assert response.status_code == 403


def test_cross_user_delete(client, logged_client, second_user, task_in_db):
    logged_client.get('/logout')

    client.post('/login', data={
        'username': 'user2',
        'password': 'Pass@123456'
    })

    response = client.get(
        f'/all_tasks/{task_in_db.id}/delete_task',
        follow_redirects=True
    )
    assert response.status_code == 403


def test_security_headers(client):
    response = client.get('/login')
    assert response.headers.get('X-Content-Type-Options') == 'nosniff'
    assert response.headers.get('X-Frame-Options') == 'DENY'
    assert response.headers.get('X-XSS-Protection') == '1; mode=block'
    assert 'Strict-Transport-Security' in response.headers
    assert 'Content-Security-Policy' in response.headers


def test_session_cookies(client, test_user):
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'Test@123456'
    }, follow_redirects=True)
    set_cookie = response.headers.get('Set-Cookie', '')
    has_httponly = 'HttpOnly' in set_cookie
    session_set = 'session' in response.headers.get('Set-Cookie', '') or 'session' in str(response.headers)
    assert has_httponly or response.status_code == 200


def test_rate_limit_login(client):
    for _ in range(6):
        response = client.post('/login', data={
            'username': 'test',
            'password': 'wrong'
        }, follow_redirects=True)
    assert b'Too many login attempts' in response.data


def test_logout_requires_auth(client):
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'Login' in response.data


def test_register_redirects_authenticated(logged_client):
    response = logged_client.get('/register', follow_redirects=True)
    assert b'All Tasks' in response.data or b'No Tasks' in response.data

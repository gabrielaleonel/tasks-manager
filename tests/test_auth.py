def test_register_page_loads(client):
    response = client.get('/register')
    assert response.status_code == 200
    assert b'Register' in response.data


def test_register_valid(client):
    response = client.post('/register', data={
        'username': 'newuser',
        'password': 'Secure@123',
        'confirm_password': 'Secure@123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Account Created' in response.data


def test_register_duplicate_username(client, test_user):
    response = client.post('/register', data={
        'username': 'testuser',
        'password': 'Test@123456',
        'confirm_password': 'Test@123456'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Username already exists' in response.data


def test_login_page_loads(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data


def test_login_valid(client, test_user):
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'Test@123456'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'All Tasks' in response.data or b'No Tasks' in response.data


def test_login_invalid_password(client, test_user):
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Login Unsuccessful' in response.data


def test_login_invalid_username(client):
    response = client.post('/login', data={
        'username': 'nonexistent',
        'password': 'Test@123456'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Login Unsuccessful' in response.data


def test_logout(client, logged_client):
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'Login' in response.data


def test_change_password(logged_client, client, test_user):
    response = logged_client.post('/account/change_password', data={
        'old_password': 'Test@123456',
        'new_password': 'NewPass@789'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Password Changed Successfully' in response.data

    logged_client.get('/logout')

    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'NewPass@789'
    }, follow_redirects=True)
    assert response.status_code == 200

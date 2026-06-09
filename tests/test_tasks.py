def test_add_task_page(logged_client):
    response = logged_client.get('/add_task')
    assert response.status_code == 200
    assert b'Add Task' in response.data or b'Task Description' in response.data


def test_create_task(logged_client):
    response = logged_client.post('/add_task', data={
        'task_name': 'Buy groceries'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Task Created' in response.data


def test_view_all_tasks(logged_client):
    response = logged_client.get('/all_tasks')
    assert response.status_code == 200


def test_view_all_tasks_with_content(logged_client, task_in_db):
    response = logged_client.get('/all_tasks')
    assert response.status_code == 200
    assert b'Test task content' in response.data


def test_edit_task(logged_client, task_in_db):
    response = logged_client.post(
        f'/all_tasks/{task_in_db.id}/update_task',
        data={'task_name': 'Updated task content'},
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b'Task Updated' in response.data


def test_edit_task_no_changes(logged_client, task_in_db):
    response = logged_client.post(
        f'/all_tasks/{task_in_db.id}/update_task',
        data={'task_name': 'Test task content'},
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b'No Changes Made' in response.data


def test_delete_task(logged_client, task_in_db):
    response = logged_client.get(
        f'/all_tasks/{task_in_db.id}/delete_task',
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b'Task Deleted' in response.data


def test_search_tasks(logged_client, task_in_db):
    response = logged_client.get('/all_tasks?q=Test')
    assert response.status_code == 200
    assert b'Test task content' in response.data


def test_search_no_results(logged_client, task_in_db):
    response = logged_client.get('/all_tasks?q=Nothing')
    assert response.status_code == 200
    assert b'No Tasks' in response.data or b'0 found' in response.data


def test_account_page(logged_client):
    response = logged_client.get('/account')
    assert response.status_code == 200
    assert b'Account Settings' in response.data


def test_update_username(logged_client, client):
    response = logged_client.post('/account', data={
        'username': 'newname'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Username Updated Successfully' in response.data

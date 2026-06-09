import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from flask import render_template, url_for, flash, redirect, request, abort
from todo_project import app, db, bcrypt
from todo_project.forms import (
    LoginForm, RegistrationForm, UpdateUserInfoForm,
    UpdateUserPassword, TaskForm, UpdateTaskForm, SearchForm
)
from todo_project.models import User, Task
from flask_login import login_required, current_user, login_user, logout_user

login_attempts = defaultdict(list)


def _is_rate_limited(ip):
    now = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        if sys.version_info >= (3, 12)
        else datetime.utcnow()
    )
    login_attempts[ip] = [
        t for t in login_attempts[ip]
        if now - t < timedelta(minutes=5)
    ]
    if len(login_attempts[ip]) >= 5:
        return True
    login_attempts[ip].append(now)
    return False


@app.errorhandler(404)
def error_404(error):
    app.logger.warning(f"404 Not Found: {request.path} IP={request.remote_addr}")
    return render_template('errors/404.html'), 404


@app.errorhandler(403)
def error_403(error):
    app.logger.warning(
        f"403 Forbidden: {request.path} "
        f"user={current_user.username if current_user.is_authenticated else 'anonymous'} "
        f"IP={request.remote_addr}"
    )
    return render_template('errors/403.html'), 403


@app.errorhandler(500)
def error_500(error):
    app.logger.error(
        f"500 Internal Error: {request.path} "
        f"user={current_user.username if current_user.is_authenticated else 'anonymous'} "
        f"IP={request.remote_addr} error={error}"
    )
    return render_template('errors/500.html'), 500


@app.route("/")
@app.route("/about")
def about():
    return render_template('about.html', title='About')


@app.route("/login", methods=['POST', 'GET'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('all_tasks'))

    client_ip = request.remote_addr
    if _is_rate_limited(client_ip):
        app.logger.warning(f"Rate limit triggered for IP={client_ip}")
        flash('Too many login attempts. Try again in 5 minutes.', 'danger')
        return render_template('login.html', title='Login', form=LoginForm())

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            app.logger.info(f"Login success: user={user.username} IP={client_ip}")
            flash('Login Successful', 'success')
            return redirect(url_for('all_tasks'))
        else:
            app.logger.warning(f"Login failed: user={form.username.data} IP={client_ip}")
            flash('Login Unsuccessful. Please check Username Or Password', 'danger')

    return render_template('login.html', title='Login', form=form)


@app.route("/logout")
@login_required
def logout():
    username = current_user.username
    logout_user()
    app.logger.info(f"Logout: user={username} IP={request.remote_addr}")
    return redirect(url_for('login'))


@app.route("/register", methods=['POST', 'GET'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('all_tasks'))

    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(
            form.password.data
        ).decode('utf-8')
        user = User(username=form.username.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        app.logger.info(
            f"User registered: user={form.username.data} IP={request.remote_addr}"
        )
        flash(f'Account Created For {form.username.data}', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', title='Register', form=form)


@app.route("/all_tasks", methods=['GET'])
@login_required
def all_tasks():
    search_form = SearchForm()
    query = request.args.get('q', '').strip()

    base_query = Task.query.filter_by(user_id=current_user.id)

    if query:
        tasks = base_query.filter(
            Task.content.ilike(f'%{query}%')
        ).order_by(Task.date_posted.desc()).all()
        app.logger.info(
            f"Task search: user={current_user.username} "
            f"query={query} results={len(tasks)} IP={request.remote_addr}"
        )
    else:
        tasks = base_query.order_by(Task.date_posted.desc()).all()

    return render_template(
        'all_tasks.html', title='All Tasks',
        tasks=tasks, query=query, search_form=search_form
    )


@app.route("/add_task", methods=['POST', 'GET'])
@login_required
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(content=form.task_name.data, author=current_user)
        db.session.add(task)
        db.session.commit()
        app.logger.info(
            f"Task created: task_id={task.id} "
            f"user={current_user.username} IP={request.remote_addr}"
        )
        flash('Task Created', 'success')
        return redirect(url_for('add_task'))
    return render_template('add_task.html', form=form, title='Add Task')


@app.route("/all_tasks/<int:task_id>/update_task", methods=['GET', 'POST'])
@login_required
def update_task(task_id):
    task = Task.query.get_or_404(task_id)

    if task.author != current_user:
        app.logger.warning(
            f"Unauthorized update attempt: user={current_user.username} "
            f"task_id={task_id} owner_id={task.user_id} IP={request.remote_addr}"
        )
        abort(403)

    form = UpdateTaskForm()
    if form.validate_on_submit():
        if form.task_name.data != task.content:
            task.content = form.task_name.data
            db.session.commit()
            app.logger.info(
                f"Task updated: task_id={task.id} "
                f"user={current_user.username} IP={request.remote_addr}"
            )
            flash('Task Updated', 'success')
            return redirect(url_for('all_tasks'))
        else:
            flash('No Changes Made', 'warning')
            return redirect(url_for('all_tasks'))
    elif request.method == 'GET':
        form.task_name.data = task.content

    return render_template('add_task.html', title='Update Task', form=form)


@app.route("/all_tasks/<int:task_id>/delete_task")
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)

    if task.author != current_user:
        app.logger.warning(
            f"Unauthorized delete attempt: user={current_user.username} "
            f"task_id={task_id} owner_id={task.user_id} IP={request.remote_addr}"
        )
        abort(403)

    db.session.delete(task)
    db.session.commit()
    app.logger.info(
        f"Task deleted: task_id={task.id} "
        f"user={current_user.username} IP={request.remote_addr}"
    )
    flash('Task Deleted', 'info')
    return redirect(url_for('all_tasks'))


@app.route("/account", methods=['POST', 'GET'])
@login_required
def account():
    form = UpdateUserInfoForm()
    if form.validate_on_submit():
        if form.username.data != current_user.username:
            old_username = current_user.username
            current_user.username = form.username.data
            db.session.commit()
            app.logger.info(
                f"Username changed: from={old_username} "
                f"to={current_user.username} IP={request.remote_addr}"
            )
            flash('Username Updated Successfully', 'success')
            return redirect(url_for('account'))
    elif request.method == 'GET':
        form.username.data = current_user.username

    return render_template('account.html', title='Account Settings', form=form)


@app.route("/account/change_password", methods=['POST', 'GET'])
@login_required
def change_password():
    form = UpdateUserPassword()
    if form.validate_on_submit():
        if bcrypt.check_password_hash(current_user.password, form.old_password.data):
            current_user.password = bcrypt.generate_password_hash(
                form.new_password.data
            ).decode('utf-8')
            db.session.commit()
            app.logger.info(
                f"Password changed: user={current_user.username} "
                f"IP={request.remote_addr}"
            )
            flash('Password Changed Successfully', 'success')
            return redirect(url_for('account'))
        else:
            flash('Please Enter Correct Password', 'danger')
            app.logger.warning(
                f"Password change failed (wrong old password): "
                f"user={current_user.username} IP={request.remote_addr}"
            )

    return render_template('change_password.html', title='Change Password', form=form)

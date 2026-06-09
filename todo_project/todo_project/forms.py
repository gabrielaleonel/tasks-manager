from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, ValidationError

from todo_project.models import User
from flask_login import current_user


class RegistrationForm(FlaskForm):
    username = StringField(
        'Username',
        validators=[DataRequired(), Length(min=3, max=20)]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6, max=60)]
    )
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password')]
    )
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists')


class LoginForm(FlaskForm):
    username = StringField(
        'Username',
        validators=[DataRequired(), Length(min=3, max=20)]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired()]
    )
    submit = SubmitField('Login')


class UpdateUserInfoForm(FlaskForm):
    username = StringField(
        'Username',
        validators=[DataRequired(), Length(min=3, max=20)]
    )
    submit = SubmitField('Update Info')

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Username already exists')


class UpdateUserPassword(FlaskForm):
    old_password = PasswordField(
        'Enter Old Password',
        validators=[DataRequired()]
    )
    new_password = PasswordField(
        'Enter New Password',
        validators=[DataRequired(), Length(min=6, max=60)]
    )
    submit = SubmitField('Change password')


class TaskForm(FlaskForm):
    task_name = StringField(
        'Task Description',
        validators=[DataRequired(), Length(min=1, max=200)]
    )
    submit = SubmitField('Add Task')


class UpdateTaskForm(FlaskForm):
    task_name = StringField(
        'Update Task Description',
        validators=[DataRequired(), Length(min=1, max=200)]
    )
    submit = SubmitField('Save Changes')


class SearchForm(FlaskForm):
    q = StringField('Search', validators=[Length(max=100)])
    submit = SubmitField('Search')

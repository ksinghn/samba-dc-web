from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, validators

class LoginForm(FlaskForm):
    password = PasswordField('Password', [validators.DataRequired()])
    submit = SubmitField('Login')

class UserForm(FlaskForm):
    username = StringField('Username', [validators.DataRequired(), validators.Length(max=64)])
    givenName = StringField('Given name', [validators.Optional(), validators.Length(max=64)])
    sn = StringField('Surname', [validators.Optional(), validators.Length(max=64)])
    password = PasswordField('Password', [validators.DataRequired(), validators.Length(min=6)])
    submit = SubmitField('Create User')

class GroupForm(FlaskForm):
    groupname = StringField('Group name', [validators.DataRequired(), validators.Length(max=64)])
    submit = SubmitField('Create Group')

class MachineForm(FlaskForm):
    machine = StringField('Machine name (UPPER$ will be appended)', [validators.DataRequired(), validators.Length(max=64)])
    submit = SubmitField('Create Machine Account')

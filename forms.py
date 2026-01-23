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


class SSHForm(FlaskForm):
    host = StringField('Host (IP or hostname)', [validators.DataRequired(), validators.Length(max=128)])
    port = StringField('SSH Port', [validators.Optional()], default='22')
    username = StringField('SSH Username', [validators.DataRequired(), validators.Length(max=64)])
    password = PasswordField('SSH Password (optional)', [validators.Optional()])
    param1 = StringField('Parameter 1', [validators.Optional(), validators.Length(max=256)])
    param2 = StringField('Parameter 2', [validators.Optional(), validators.Length(max=256)])
    submit = SubmitField('Run Script')

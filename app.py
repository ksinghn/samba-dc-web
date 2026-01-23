from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import Config
from forms import LoginForm, UserForm, GroupForm, MachineForm, SSHForm
from utils import run_samba_tool, SambaToolError, run_ssh_command
import tempfile
import os

app = Flask(__name__)
app.config.from_object(Config)


def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapper


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        if form.password.data == app.config['ADMIN_PASSWORD']:
            session['logged_in'] = True
            return redirect(url_for('index'))
        flash('Invalid password', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/')
@login_required
def index():
    return render_template('index.html')


@app.route('/users', methods=['GET', 'POST'])
@login_required
def users():
    form = UserForm()
    result = None
    if form.validate_on_submit():
        username = form.username.data
        given = form.givenName.data or ''
        sn = form.sn.data or ''
        password = form.password.data
        args = [username, f'--given-name={given}', f'--surname={sn}', f'--random-password']
        # Note: samba-tool can accept --password or --random-password; for demo we'll set with setpassword after create
        dry = app.config['DRY_RUN']
        try:
            rc, out, err = run_samba_tool('user', 'add', [username, f'--given-name={given}', f'--surname={sn}', f'--password={password}'], dry_run=dry)
            result = (rc, out, err)
            if rc == 0 and not dry:
                flash('User created successfully', 'success')
            elif dry:
                flash('Dry-run: command composed', 'info')
            else:
                flash('Command finished with errors', 'warning')
        except SambaToolError as e:
            flash(str(e), 'danger')

    # list users
    rc, out, err = run_samba_tool('user', 'list', [], dry_run=app.config['DRY_RUN'])
    users_list = []
    if rc == 0 and out:
        users_list = [l.strip() for l in out.splitlines() if l.strip()]

    return render_template('users.html', form=form, result=result, users=users_list)


@app.route('/groups', methods=['GET', 'POST'])
@login_required
def groups():
    form = GroupForm()
    result = None
    if form.validate_on_submit():
        groupname = form.groupname.data
        try:
            rc, out, err = run_samba_tool('group', 'add', [groupname], dry_run=app.config['DRY_RUN'])
            result = (rc, out, err)
            if rc == 0 and not app.config['DRY_RUN']:
                flash('Group created', 'success')
            elif app.config['DRY_RUN']:
                flash('Dry-run: command composed', 'info')
            else:
                flash('Error creating group', 'warning')
        except SambaToolError as e:
            flash(str(e), 'danger')

    # list groups
    rc, out, err = run_samba_tool('group', 'list', [], dry_run=app.config['DRY_RUN'])
    groups_list = []
    if rc == 0 and out:
        groups_list = [l.strip() for l in out.splitlines() if l.strip()]

    return render_template('groups.html', form=form, groups=groups_list, result=result)


@app.route('/machines', methods=['GET', 'POST'])
@login_required
def machines():
    form = MachineForm()
    result = None
    if form.validate_on_submit():
        machine = form.machine.data
        # samba-tool computer create <MACHINE_NAME>$
        mname = machine if machine.endswith('$') else machine + '$'
        try:
            rc, out, err = run_samba_tool('computer', 'create', [mname], dry_run=app.config['DRY_RUN'])
            result = (rc, out, err)
            if rc == 0 and not app.config['DRY_RUN']:
                flash('Machine account created', 'success')
            elif app.config['DRY_RUN']:
                flash('Dry-run: command composed', 'info')
            else:
                flash('Error creating machine account', 'warning')
        except SambaToolError as e:
            flash(str(e), 'danger')

    # We don't list machines here; samba-tool can list computers via samba-tool computer list
    rc, out, err = run_samba_tool('computer', 'list', [], dry_run=app.config['DRY_RUN'])
    machines_list = []
    if rc == 0 and out:
        machines_list = [l.strip() for l in out.splitlines() if l.strip()]

    return render_template('machines.html', form=form, machines=machines_list, result=result)


@app.route('/ssh', methods=['GET', 'POST'])
@login_required
def ssh():
    form = SSHForm()
    output = None
    error = None
    status_title = None

    if form.validate_on_submit():
        host = form.host.data
        try:
            port = int(form.port.data or 22)
        except Exception:
            port = 22
        username = form.username.data
        password = form.password.data or None
        param1 = form.param1.data or ''
        param2 = form.param2.data or ''

        # Read the template script and replace placeholders
        base_dir = os.path.dirname(__file__)
        script_path = os.path.join(base_dir, 'scripts', 'run_task.sh')
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                script_content = f.read()
        except Exception as e:
            flash(f'Failed to read script: {e}', 'danger')
            return render_template('ssh.html', form=form)

        script_content = script_content.replace('__PARAM1__', param1)
        script_content = script_content.replace('__PARAM2__', param2)

        # write to a temporary local file to upload
        tmpf = tempfile.NamedTemporaryFile(delete=False, suffix='.sh')
        try:
            tmpf.write(script_content.encode('utf-8'))
            tmpf.flush()
            tmpf.close()

            # Execute remotely
            rc, out, err = run_ssh_command(host, port, username, tmpf.name, password=password)
            output = out
            error = err
            if rc == 0:
                status_title = 'Execution successful'
                flash('Remote script executed successfully', 'success')
            else:
                status_title = f'Execution failed (exit {rc})'
                flash(status_title, 'danger')
        except Exception as e:
            error = str(e)
            status_title = 'Execution error'
            flash(error, 'danger')
        finally:
            try:
                os.unlink(tmpf.name)
            except Exception:
                pass

    return render_template('ssh.html', form=form, output=output, error=error, status_title=status_title)


if __name__ == '__main__':
    app.run(debug=True)

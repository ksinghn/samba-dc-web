import re
import shlex
import subprocess
from typing import Tuple, List
import paramiko
import io
import os
import uuid

NAME_RE = re.compile(r'^[A-Za-z0-9._-]{1,64}$')

class SambaToolError(Exception):
    pass


def validate_name(name: str) -> bool:
    return bool(NAME_RE.match(name))


def run_samba_tool(component: str, action: str, args: List[str], dry_run: bool = True) -> Tuple[int, str, str]:
    """
    Safely run a limited set of `samba-tool` subcommands.
    Returns (returncode, stdout, stderr).
    If dry_run is True, returns the composed command as stdout and returncode 0.
    """
    allowed_components = {'user', 'group', 'computer', 'domain'}
    allowed_actions = {'add', 'create', 'delete', 'setpassword', 'list', 'addmembers', 'removemembers'}

    if component not in allowed_components:
        raise SambaToolError('Component not allowed')
    if action not in allowed_actions:
        raise SambaToolError('Action not allowed')

    # Validate each argument looks like a safe token
    for a in args:
        if not isinstance(a, str):
            raise SambaToolError('Invalid argument type')
        if a and not validate_name(a):
            # allow some args that are not simple names (like --userou=)
            if not a.startswith('--'):
                raise SambaToolError(f'Invalid token: {a}')

    cmd = ['samba-tool', component, action] + args

    if dry_run:
        return 0, ' '.join(shlex.quote(p) for p in cmd), ''

    try:
        proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except Exception as e:
        return 255, '', str(e)


def run_ssh_command(host: str, port: int, username: str, local_script_path: str, remote_path: str = None, password: str = None, key_path: str = None, timeout: int = 30) -> Tuple[int, str, str]:
    """
    Upload a local script file to the remote host (via SFTP), execute it, and return (rc, stdout, stderr).
    If `remote_path` is not provided, a temp path under /tmp will be used.
    """
    client = paramiko.SSHClient()
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    pkey = None
    try:
        if key_path:
            try:
                pkey = paramiko.RSAKey.from_private_key_file(key_path)
            except Exception:
                pkey = None

        connect_kwargs = {}
        if password and not pkey:
            connect_kwargs['password'] = password

        client.connect(hostname=host, port=port, username=username, pkey=pkey, **connect_kwargs, timeout=timeout)

        sftp = client.open_sftp()
        try:
            if not remote_path:
                remote_path = f"/tmp/{uuid.uuid4().hex}.sh"
            # upload
            sftp.put(local_script_path, remote_path)
            sftp.chmod(remote_path, 0o755)
        finally:
            sftp.close()

        # execute
        stdin, stdout, stderr = client.exec_command(remote_path, timeout=timeout)
        out = stdout.read().decode('utf-8', errors='replace')
        err = stderr.read().decode('utf-8', errors='replace')
        try:
            rc = stdout.channel.recv_exit_status()
        except Exception:
            rc = 0

        # attempt cleanup
        try:
            client.exec_command(f'rm -f {remote_path}')
        except Exception:
            pass

        return rc, out.strip(), err.strip()
    except Exception as e:
        return 255, '', str(e)
    finally:
        try:
            client.close()
        except Exception:
            pass

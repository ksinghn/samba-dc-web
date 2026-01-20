import re
import shlex
import subprocess
from typing import Tuple, List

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

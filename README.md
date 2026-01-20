Flask Samba GUI

This project provides a small Flask-based GUI to run limited, validated samba-tool commands for managing Samba AD DC users, groups, and machine accounts.

IMPORTANT SECURITY NOTES
- This tool must run only on the Samba AD DC host (or in an environment that has `samba-tool`) and under an account with appropriate privileges.
- Do NOT expose this web app to untrusted networks. Protect with mTLS, firewall, strong auth, and network segmentation.
- Inputs are validated and commands are executed without a shell, but running system commands from a web UI is inherently risky.

Quick start
1. Create a Python virtualenv and install requirements::

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Set a strong admin password in environment (recommended):

```bash
export SGA_ADMIN_PASSWORD="YourStrongPassword"
export FLASK_APP=app.py
export FLASK_ENV=production
```

3. Run (must run on Samba AD DC machine as root or an account with samba-tool rights):

```bash
flask run --host=127.0.0.1 --port=5000
```

Usage
- Open the web UI and login with the admin password.
- Add users, groups, and create machine accounts.
- For joining Linux machines to the domain, use the generated commands or create a computer account with `samba-tool computer create`.

Files
- `app.py`: main Flask app
- `utils.py`: safe command wrapper for `samba-tool`
- `forms.py`: WTForms used by the UI

Limitations
- This is a demonstrative implementation. Adapt, harden, and audit before using in production.

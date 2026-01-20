import os

class Config:
    SECRET_KEY = os.environ.get('SGA_SECRET_KEY', 'dev-secret-change-me')
    # Simple admin password for UI (use a stronger secret in production)
    ADMIN_PASSWORD = os.environ.get('SGA_ADMIN_PASSWORD', 'admin')
    # Dry-run default
    DRY_RUN = os.environ.get('SGA_DRY_RUN', '1') == '1'

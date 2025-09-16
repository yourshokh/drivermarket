from functools import wraps
from flask import abort
from flask_login import current_user
from ..models.user import RoleEnum

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles and current_user.role != RoleEnum.superuser:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator

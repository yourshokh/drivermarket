import os
from flask import Flask
from .config import Config
from .extensions import db, login_manager, csrf
from .models import user as user_models  # noqa
from .models import driver as driver_models  # noqa
from .models import inquiry as inquiry_models  # noqa
from flask_wtf.csrf import generate_csrf


def ensure_instance_dirs(app: Flask):
    # SQLite & uploads live in instance/
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(os.path.join(app.instance_path, "media", "cdl"), exist_ok=True)

def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=True, template_folder="templates", static_folder="static")
    app.config.from_object(Config())

    ensure_instance_dirs(app)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @app.context_processor
    def inject_globals():
        username = app.config.get("ADMIN_TELEGRAM", "@yourshokh")
        telegram_url = f"https://t.me/{username.lstrip('@')}"
        return {
            "csrf_token": generate_csrf,
            "TELEGRAM_USERNAME": username,   # e.g. "@yourshokh"
            "TELEGRAM_URL": telegram_url,    # e.g. "https://t.me/yourshokh"
        }

    # Blueprints
    from .blueprints.public.routes import bp as public_bp
    from .blueprints.auth.routes import bp as auth_bp
    from .blueprints.account.routes import bp as account_bp
    from .blueprints.admin.routes import bp as admin_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(account_bp, url_prefix="/me")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app

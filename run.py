from app import create_app, db
from app.models.user import User, RoleEnum
from werkzeug.security import generate_password_hash
import click

app = create_app()

@app.cli.command("db-init")
def db_init():
    "Create all tables for SQLite dev"
    with app.app_context():
        db.create_all()
        click.echo("DB initialized.")

@app.cli.command("create-superuser")
@click.argument("email")
@click.argument("password")
def create_superuser(email, password):
    "Create a superuser account"
    from uuid import uuid4
    with app.app_context():
        if User.query.filter_by(email=email.lower()).first():
            click.echo("User already exists")
            return
        u = User(email=email.lower(), role=RoleEnum.superuser, password_hash=generate_password_hash(password))
        db.session.add(u); db.session.commit()
        click.echo(f"Created superuser: {email}")

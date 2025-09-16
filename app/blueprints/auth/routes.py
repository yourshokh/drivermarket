from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash
from ...extensions import db, login_manager
from ...forms.auth import LoginForm, RegisterForm
from ...models.user import User, CustomerProfile, RoleEnum

bp = Blueprint("auth", __name__)

from uuid import UUID

@login_manager.user_loader
def load_user(user_id: str):
    # Flask-Login gives us a string; convert to UUID for SQLAlchemy
    try:
        return db.session.get(User, UUID(user_id))
    except Exception:
        return None


@bp.route("/login", methods=["GET","POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if not user or not user.verify_password(form.password.data):
            flash("Invalid credentials", "danger")
            return render_template("auth/login.html", form=form)
        login_user(user)
        return redirect(url_for("account.me"))
    return render_template("auth/login.html", form=form)

@bp.route("/register", methods=["GET","POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data.lower()).first():
            flash("Email already used", "warning")
            return render_template("auth/register.html", form=form)
        user = User(email=form.email.data.lower(), password_hash=generate_password_hash(form.password.data))
        db.session.add(user); db.session.commit()
        # ensure profile exists
        prof = CustomerProfile(user_id=user.id)
        db.session.add(prof); db.session.commit()
        login_user(user)
        return redirect(url_for("account.me"))
    return render_template("auth/register.html", form=form)

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("public.welcome"))

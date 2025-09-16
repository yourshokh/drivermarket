from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...extensions import db
from ...forms.account import ProfileForm
from ...models.user import CustomerProfile

bp = Blueprint("account", __name__)

@bp.route("/", methods=["GET","POST"])
@login_required
def me():
    profile = current_user.profile or CustomerProfile(user_id=current_user.id)
    form = ProfileForm(obj=profile)
    if form.validate_on_submit():
        profile.full_name = form.full_name.data or None
        profile.phone = form.phone.data or None
        profile.company = form.company.data or None
        db.session.add(profile); db.session.commit()
        flash("Profile updated", "success")
        return redirect(url_for("account.me"))
    return render_template("account/me.html", form=form)

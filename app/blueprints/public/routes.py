from flask import Blueprint, render_template, request, current_app, send_from_directory
from sqlalchemy import select, or_
from ...extensions import db
from ...models.driver import Driver
from ...forms.inquiry import InquiryForm
from ...models.inquiry import Inquiry
from flask_login import current_user
import os

bp = Blueprint("public", __name__)

# NEW: real home page
@bp.route("/")
def welcome():
    return render_template("public/welcome.html")

# MOVED: the old home (list) is now at /drivers
@bp.route("/drivers")
def drivers():
    q = request.args.get("q","").strip()
    state = request.args.get("state","").upper().strip()
    min_exp = request.args.get("min_exp","").strip()
    night = request.args.get("night","").strip()   # "1" for true
    amazon = request.args.get("amazon","").strip() # "1" for true
    deposit = request.args.get("deposit","").strip() # "1" for true

    stmt = select(Driver).where(Driver.is_sold == False)  # noqa: E712
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(
            Driver.dr_firstname.ilike(like),
            Driver.dr_lastname.ilike(like),
            Driver.dr_violations.ilike(like),
            Driver.dr_schedule.ilike(like),
        ))
    if state:
        stmt = stmt.where(Driver.dr_state == state[:2])
    if min_exp.isdigit():
        stmt = stmt.where(Driver.dr_experience >= int(min_exp))
    if night == "1":
        stmt = stmt.where(Driver.dr_nighttimedriving.is_(True))
    if amazon == "1":
        stmt = stmt.where(Driver.dr_amazonexperience.is_(True))
    if deposit == "1":
        stmt = stmt.where(Driver.dr_deposit.is_(True))

    drivers = db.session.execute(stmt).scalars().all()
    # If you kept the old template name:
    return render_template("public/drivers.html", drivers=drivers, q=q, state=state, min_exp=min_exp, night=night, amazon=amazon, deposit=deposit)
    # If you renamed the template to drivers.html instead, use:
    # return render_template("public/drivers.html", drivers=drivers, q=q, state=state, min_exp=min_exp, night=night, amazon=amazon, deposit=deposit)

@bp.route("/drivers/<uuid:dr_id>", methods=["GET", "POST"])
def driver_detail(dr_id):
    d = db.session.get(Driver, dr_id)
    if not d:
        return render_template("public/driver_missing.html"), 404

    form = InquiryForm()
    if form.validate_on_submit():
        inquiry = Inquiry(
            driver_id=d.dr_id,
            user_id=(current_user.id if current_user.is_authenticated else None),
            contact_name=form.contact_name.data,
            contact_email=form.contact_email.data,
            contact_phone=form.contact_phone.data or None,
            message=form.message.data or None,
        )
        db.session.add(inquiry); db.session.commit()
        return render_template("public/driver_detail.html", driver=d, form=InquiryForm(), success=True)

    if current_user.is_authenticated and request.method == "GET":
        form.contact_name.data = current_user.profile.full_name if current_user.profile and current_user.profile.full_name else (current_user.email.split("@")[0])
    return render_template("public/driver_detail.html", driver=d, form=form)

# Serve uploaded CDL images (local dev)
@bp.route("/media/cdl/<path:filename>")
def media_cdl(filename):
    base = os.path.join(current_app.instance_path, current_app.config["UPLOAD_BASE"], current_app.config["CDL_SUBDIR"])
    return send_from_directory(base, filename, as_attachment=False)

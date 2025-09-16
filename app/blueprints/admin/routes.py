from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from ...security.decorators import role_required
from ...models.driver import Driver
from ...extensions import db
from datetime import datetime, date as dt_date
from ...services.storage import upload_cdl

bp = Blueprint("admin", __name__)

def _parse_date(val: object) -> dt_date:
    """
    Accepts:
      - datetime.date (returns as-is)
      - 'YYYY-MM-DD' (default browser format)
      - 'MM/DD/YYYY' or 'DD/MM/YYYY' (fallbacks)
    Raises ValueError on failure.
    """
    if isinstance(val, dt_date):
        return val
    s = (val or "").strip()
    # Primary expected format from <input type="date">
    try:
        return dt_date.fromisoformat(s)        # 'YYYY-MM-DD'
    except Exception:
        pass
    # Fallbacks
    for fmt in ("%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue
    raise ValueError(f"Invalid date: {s!r}")

@bp.route("/drivers", methods=["GET", "POST"])
@login_required
@role_required("admin")
def drivers_list():
    # CREATE new driver (top form)
    if request.method == "POST" and request.form.get("_action") == "create":
        form = request.form  # <-- define form
        file = request.files.get("cdl_image")

        # Upload CDL via configured storage (local or S3/MinIO)
        key, public_url = upload_cdl(file)
        cdl_value = public_url or key  # prefer URL if available

        # Parse DOB to a real date object for SQLite
        try:
            dob = _parse_date(form.get("dr_dateofbirth"))
        except ValueError:
            flash("Invalid Date of Birth. Please use YYYY-MM-DD.", "danger")
            return redirect(url_for("admin.drivers_list"))

        # Safe conversions
        try:
            exp = int(form.get("dr_experience") or 0)
        except ValueError:
            exp = 0

        state = (form.get("dr_state") or "").upper().strip()[:2]

        d = Driver(
            dr_firstname=(form.get("dr_firstname") or "").strip(),
            dr_lastname=(form.get("dr_lastname") or "").strip(),
            dr_dateofbirth=dob,
            dr_experience=exp,
            dr_state=state,
            dr_nighttimedriving=("dr_nighttimedriving" in form),
            dr_amazonexperience=("dr_amazonexperience" in form),
            dr_schedule=(form.get("dr_schedule") or None),
            dr_deposit=("dr_deposit" in form),
            dr_violations=(form.get("dr_violations") or None),
            dr_cdl_key=cdl_value,
            is_sold=False,
        )
        db.session.add(d)
        db.session.commit()
        flash("Driver added", "success")
        return redirect(url_for("admin.drivers_list"))

    drivers = Driver.query.order_by(Driver.is_sold.asc(), Driver.dr_lastname.asc()).all()
    return render_template("admin/drivers_list.html", drivers=drivers)

@bp.post("/drivers/<uuid:dr_id>/update")
@login_required
@role_required("admin")
def drivers_update(dr_id):
    """Update an existing driver (called from inline Edit form)."""
    d = db.session.get(Driver, dr_id)
    if not d:
        flash("Driver not found", "warning")
        return redirect(url_for("admin.drivers_list"))

    form = request.form
    file = request.files.get("cdl_image")

    # Optional: replace CDL image if a new file is provided
    if file and file.filename:
        key, public_url = upload_cdl(file)
        d.dr_cdl_key = (public_url or key) or d.dr_cdl_key

    # Parse fields safely
    try:
        dob = _parse_date(form.get("dr_dateofbirth"))
    except ValueError:
        flash("Invalid Date of Birth. Please use YYYY-MM-DD.", "danger")
        return redirect(url_for("admin.drivers_list"))

    try:
        exp = int(form.get("dr_experience") or 0)
    except ValueError:
        exp = 0

    d.dr_firstname = (form.get("dr_firstname") or "").strip()
    d.dr_lastname  = (form.get("dr_lastname") or "").strip()
    d.dr_dateofbirth = dob
    d.dr_experience = exp
    d.dr_state = (form.get("dr_state") or "").upper().strip()[:2]
    d.dr_nighttimedriving = ("dr_nighttimedriving" in form)
    d.dr_amazonexperience = ("dr_amazonexperience" in form)
    d.dr_schedule = (form.get("dr_schedule") or None)
    d.dr_deposit = ("dr_deposit" in form)
    d.dr_violations = (form.get("dr_violations") or None)

    db.session.commit()
    flash("Driver updated", "success")
    return redirect(url_for("admin.drivers_list"))

@bp.post("/drivers/<uuid:dr_id>/sold")
@login_required
@role_required("admin")
def drivers_mark_sold(dr_id):
    d = db.session.get(Driver, dr_id)
    if not d:
        flash("Not found", "warning")
        return redirect(url_for("admin.drivers_list"))
    d.is_sold = True
    db.session.commit()
    flash("Marked as sold", "success")
    return redirect(url_for("admin.drivers_list"))

@bp.post("/drivers/<uuid:dr_id>/delete")
@login_required
@role_required("admin")
def drivers_delete(dr_id):
    d = db.session.get(Driver, dr_id)
    if not d:
        flash("Not found", "warning")
        return redirect(url_for("admin.drivers_list"))
    db.session.delete(d)
    db.session.commit()
    flash("Driver deleted", "success")
    return redirect(url_for("admin.drivers_list"))

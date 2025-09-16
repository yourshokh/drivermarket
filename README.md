# DriverShop (Flask + SQLite)

A minimal three-page shopping-style site for US logistics **drivers** (no buy button, contact-only).

Pages:
1. **Home** (`/`) — List & filter/search drivers (only not sold).
2. **Driver detail** (`/drivers/<id>`) — Full info + "Contact Admin" form.
3. **Customer page** (`/me`) — Edit profile (name, phone, company).

Roles:
- **superuser**: everything
- **admin**: manage drivers (add/mark-sold/delete)
- **customer**: browse/search + send inquiries

CDL images:
- Stored locally under `instance/media/cdl/` by default.
- DB stores the **object key/path** in `drivers.dr_cdl_key`.

## Quickstart (dev)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
flask --app run.py db-init   # creates the SQLite DB/tables
flask --app run.py create-superuser admin@example.com admin123

flask --app run.py run
# http://127.0.0.1:5000/
```

## Configuration

See `.env.example`. Uses SQLite file in `instance/drivershop.db` by default.

## Deployment

- For a single-node deployment, you can keep SQLite + local media.
- For scaling, move images to S3/Cloudinary and switch to Postgres; code is structured to allow that later.

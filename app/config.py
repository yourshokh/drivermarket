import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-key")
    # SQLite in instance/
    _db_url = os.getenv("DATABASE_URL", "sqlite:///drivershop.db")
    if _db_url.startswith("sqlite:///") and not _db_url.startswith("sqlite:////"):
        # ensure sqlite path uses instance folder (relative path)
        DB_PATH = Path(os.getenv("FLASK_INSTANCE_PATH", "")) / _db_url.replace("sqlite:///", "")
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"
    else:
        SQLALCHEMY_DATABASE_URI = _db_url

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Uploads
    UPLOAD_BASE = "media"
    CDL_SUBDIR = "cdl"  # stored under instance/media/cdl/
    ADMIN_TELEGRAM = os.getenv("ADMIN_TELEGRAM", "@yourshokh")

        # storage selector and S3 info
    STORAGE_PROVIDER = os.getenv("STORAGE_PROVIDER", "local")  # "local" or "s3"
    S3_ENDPOINT = os.getenv("S3_ENDPOINT")                     # e.g. http://127.0.0.1:9000
    S3_REGION = os.getenv("S3_REGION", "us-east-1")
    S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY")
    S3_SECRET_KEY = os.getenv("S3_SECRET_KEY")
    S3_BUCKET = os.getenv("S3_BUCKET")
    S3_SECURE = os.getenv("S3_SECURE", "true").lower() in ("1","true","yes","on")


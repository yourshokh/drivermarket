# app/services/storage.py
from __future__ import annotations
import os
from typing import Optional, Tuple
from flask import current_app
from werkzeug.datastructures import FileStorage

def upload_cdl(file: FileStorage) -> Tuple[Optional[str], Optional[str]]:
    """
    Returns (key_or_filename, public_url_or_None).
    - local  -> ("2025..._name.jpg", None)
    - s3/minio -> ("cdl/2025..._name.jpg", "http(s)://.../bucket/cdl/2025..._name.jpg")
    """
    if not file or file.filename == "":
        return (None, None)
    provider = (current_app.config.get("STORAGE_PROVIDER") or "local").lower()
    if provider == "s3":
        return _upload_s3(file)
    return _upload_local(file)

def _upload_local(file: FileStorage) -> Tuple[str, None]:
    from datetime import datetime
    from werkzeug.utils import secure_filename
    base_dir = os.path.join(
        current_app.instance_path,
        current_app.config["UPLOAD_BASE"],
        current_app.config["CDL_SUBDIR"],
    )
    os.makedirs(base_dir, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    fname = f"{ts}_{secure_filename(file.filename)}"
    file.save(os.path.join(base_dir, fname))
    return (fname, None)

def _upload_s3(file: FileStorage) -> Tuple[str, str]:
    import boto3
    from botocore.client import Config as BotoConfig
    from datetime import datetime
    from werkzeug.utils import secure_filename

    bucket   = current_app.config["S3_BUCKET"]
    endpoint = current_app.config.get("S3_ENDPOINT")  # http://127.0.0.1:9000 for MinIO
    region   = current_app.config.get("S3_REGION") or "us-east-1"
    access   = current_app.config["S3_ACCESS_KEY"]
    secret   = current_app.config["S3_SECRET_KEY"]
    secure   = current_app.config.get("S3_SECURE", True)

    sess = boto3.session.Session(
        aws_access_key_id=access,
        aws_secret_access_key=secret,
        region_name=region,
    )
    s3 = sess.client(
        "s3",
        endpoint_url=endpoint,  # works for MinIO; omit for AWS
        config=BotoConfig(signature_version="s3v4", s3={"addressing_style": "path"}),
        verify=True if secure else False,
    )

    key = f"cdl/{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}_{secure_filename(file.filename)}"
    s3.upload_fileobj(
        Fileobj=file.stream,
        Bucket=bucket,
        Key=key,
        ExtraArgs={"ACL": "public-read", "ContentType": file.mimetype or "application/octet-stream"},
    )

    # Build a public URL
    if endpoint:
        url = f"{endpoint.rstrip('/')}/{bucket}/{key}"
    else:
        url = f"https://{bucket}.s3.{region}.amazonaws.com/{key}"
    return (key, url)

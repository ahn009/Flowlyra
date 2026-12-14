import asyncio
import re
import uuid

import boto3
from fastapi import HTTPException, UploadFile, status

from app.config import get_settings

ALLOWED_MIME = {"image/png", "image/jpeg", "image/gif", "application/pdf", "text/plain"}
MAX_SIZE = 10 * 1024 * 1024
_CHUNK = 1024 * 1024


def _sniff_mime(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    try:
        data[:4096].decode("utf-8")
        if b"\x00" not in data[:4096]:
            return "text/plain"
    except UnicodeDecodeError:
        pass
    return None


def _safe_filename(name: str | None) -> str:
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", (name or "upload").split("/")[-1].split("\\")[-1]).strip(".-")
    return (base or "upload")[:120]


async def upload_file(file: UploadFile, organization_id: uuid.UUID) -> dict:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(_CHUNK)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_SIZE:
            raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File exceeds 10MB")
        chunks.append(chunk)
    data = b"".join(chunks)
    mime = _sniff_mime(data)
    if mime not in ALLOWED_MIME:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")
    settings = get_settings()
    filename = _safe_filename(file.filename)
    key = f"{organization_id}/{uuid.uuid4()}-{filename}"
    if not settings.aws_access_key_id:
        return {"file_url": f"https://example.invalid/uploads/{key}", "file_name": filename, "file_size": len(data), "file_mime": mime}
    client = boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )
    await asyncio.to_thread(
        client.put_object,
        Bucket=settings.aws_s3_bucket,
        Key=key,
        Body=data,
        ContentType=mime,
        ContentDisposition=f'attachment; filename="{filename}"',
    )
    url = client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.aws_s3_bucket,
            "Key": key,
            "ResponseContentDisposition": f'attachment; filename="{filename}"',
        },
        ExpiresIn=3600,
    )
    return {"file_url": url, "file_name": filename, "file_size": len(data), "file_mime": mime}


async def upload_bytes(key: str, data: bytes, *, content_type: str, organization_id: uuid.UUID) -> str:
    """Direct byte upload used by data-export and other internal flows.

    Returns a presigned GET URL (1d expiry) when S3 is configured; otherwise a
    deterministic stub URL so development environments still receive a value.
    """

    settings = get_settings()
    if not settings.aws_access_key_id:
        return f"https://example.invalid/{key}"
    client = boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )
    client.put_object(Bucket=settings.aws_s3_bucket, Key=key, Body=data, ContentType=content_type)
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.aws_s3_bucket, "Key": key},
        ExpiresIn=settings.data_export_signed_url_ttl_seconds,
    )

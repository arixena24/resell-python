from __future__ import annotations

import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException
from ..config import settings

def presign_put_object(filename: str) -> tuple[str, str]:
    if not settings.s3_bucket:
        raise HTTPException(status_code=400, detail="S3_BUCKET not configured")

    key = f"uploads/{filename}"
    s3 = boto3.client("s3", region_name=settings.aws_region)

    try:
        upload_url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": settings.s3_bucket, "Key": key},
            ExpiresIn=3600,
        )
    except (BotoCoreError, ClientError) as e:
        raise HTTPException(status_code=500, detail=f"Failed to presign URL: {e}")

    public_url = f"https://{settings.s3_bucket}.s3.{settings.aws_region}.amazonaws.com/{key}"
    return upload_url, public_url

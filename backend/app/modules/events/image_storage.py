from typing import Protocol

import boto3
from botocore.config import Config

from app.core.config import Settings

BUCKET = "uploads"


class EventImageStore(Protocol):
    def upload(self, key: str, content: bytes, content_type: str) -> None: ...

    def signed_url(self, key: str) -> str: ...

    def delete(self, key: str) -> None: ...


class NeonEventImageStore:
    """Keep object-storage credentials and private keys on the backend."""

    def __init__(self, settings: Settings) -> None:
        assert settings.aws_access_key_id is not None
        assert settings.aws_secret_access_key is not None
        assert settings.aws_endpoint_url_s3 is not None
        assert settings.aws_region is not None
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.aws_endpoint_url_s3,
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id.get_secret_value(),
            aws_secret_access_key=settings.aws_secret_access_key.get_secret_value(),
            config=Config(s3={"addressing_style": "path"}, signature_version="s3v4"),
        )

    def upload(self, key: str, content: bytes, content_type: str) -> None:
        self._client.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=content,
            ContentType=content_type,
            CacheControl="private, max-age=900",
        )

    def signed_url(self, key: str) -> str:
        return self._client.generate_presigned_url(
            "get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=900
        )

    def delete(self, key: str) -> None:
        self._client.delete_object(Bucket=BUCKET, Key=key)

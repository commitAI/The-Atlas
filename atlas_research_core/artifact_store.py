"""Pluggable content-addressed artifact storage for remote Atlas experiments.

The filesystem backend is for development. S3-compatible object storage is the
intended shared deployment backend. Objects are addressed by SHA-256 so retries
are idempotent and stored evidence is immutable by convention.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Protocol


class ArtifactStore(Protocol):
    def put(self, data: bytes, *, content_type: str = "application/octet-stream") -> dict[str, str]: ...
    def get(self, digest: str) -> bytes: ...


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class FileArtifactStore:
    """Local development store; not shared across machines."""
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, data: bytes, *, content_type: str = "application/octet-stream") -> dict[str, str]:
        digest = _digest(data)
        path = self.root / digest[:2] / digest
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(data)
        return {"sha256": digest, "uri": f"file://{path.resolve()}", "content_type": content_type, "size": str(len(data))}

    def get(self, digest: str) -> bytes:
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("invalid SHA-256 artifact identifier")
        data = (self.root / digest[:2] / digest).read_bytes()
        if _digest(data) != digest:
            raise ValueError("artifact integrity check failed")
        return data


class S3ArtifactStore:
    """S3 and S3-compatible backend (AWS S3, R2, MinIO, etc.)."""
    def __init__(self, bucket: str, *, endpoint_url: str | None = None,
                 region_name: str | None = None, prefix: str = "atlas/artifacts"):
        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("S3 storage requires the optional 'cloud' dependency: pip install '.[cloud]'") from exc
        self.bucket = bucket
        self.prefix = prefix.strip("/")
        self.client = boto3.client("s3", endpoint_url=endpoint_url, region_name=region_name)

    def put(self, data: bytes, *, content_type: str = "application/octet-stream") -> dict[str, str]:
        digest = _digest(data)
        key = f"{self.prefix}/{digest[:2]}/{digest}"
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data,
                               ContentType=content_type, Metadata={"sha256": digest})
        return {"sha256": digest, "uri": f"s3://{self.bucket}/{key}", "content_type": content_type, "size": str(len(data))}

    def get(self, digest: str) -> bytes:
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("invalid SHA-256 artifact identifier")
        key = f"{self.prefix}/{digest[:2]}/{digest}"
        data = self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read()
        if _digest(data) != digest:
            raise ValueError("artifact integrity check failed")
        return data


def artifact_store_from_env() -> ArtifactStore:
    """Select S3 when ATLAS_S3_BUCKET is configured; otherwise use local dev storage."""
    bucket = os.getenv("ATLAS_S3_BUCKET")
    if bucket:
        return S3ArtifactStore(bucket,
            endpoint_url=os.getenv("ATLAS_S3_ENDPOINT_URL"),
            region_name=os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION"),
            prefix=os.getenv("ATLAS_S3_PREFIX", "atlas/artifacts"))
    return FileArtifactStore(os.getenv("ATLAS_ARTIFACT_DIR", "./atlas-artifacts"))

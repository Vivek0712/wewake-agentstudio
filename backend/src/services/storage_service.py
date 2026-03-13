"""
Storage service for persisting large workflow artifacts in S3.
"""

import json
import boto3
from botocore.exceptions import ClientError
from botocore.config import Config


class StorageService:
    """Thin wrapper around S3 for storing workflow configuration blobs."""

    def __init__(self, bucket_name: str, region_name: str = "us-east-1"):
        if not bucket_name:
            raise ValueError("S3 bucket name is required for StorageService")
        self.bucket = bucket_name
        # Configure S3 client with timeout settings
        config = Config(
            connect_timeout=5,
            read_timeout=10,
            retries={'max_attempts': 2}
        )
        self.s3 = boto3.client("s3", region_name=region_name, config=config)

    def save_json(self, key: str, data) -> str:
        """Upload JSON data to S3 and return the key."""
        body = json.dumps(data).encode("utf-8")
        self.s3.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=body,
            ContentType="application/json",
        )
        return key

    def load_json(self, key: str):
        """Read JSON data from S3."""
        try:
            print(f"[STORAGE] 📥 Fetching S3 object: s3://{self.bucket}/{key}")
            obj = self.s3.get_object(Bucket=self.bucket, Key=key)
            print(f"[STORAGE] ✅ S3 object retrieved, reading content...")
            content = obj["Body"].read()
            print(f"[STORAGE] ✅ Content read ({len(content)} bytes), parsing JSON...")
            parsed = json.loads(content)
            print(f"[STORAGE] ✅ JSON parsed successfully")
            return parsed
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            if error_code == 'NoSuchKey':
                print(f"[STORAGE] ⚠️ S3 key not found: s3://{self.bucket}/{key}")
            else:
                print(f"[STORAGE] ❌ S3 ClientError loading s3://{self.bucket}/{key}: {e}")
            raise
        except Exception as e:
            print(f"[STORAGE] ❌ Unexpected error loading s3://{self.bucket}/{key}: {e}")
            import traceback
            traceback.print_exc()
            raise

    def delete_object(self, key: str):
        """Delete an object from S3."""
        try:
            self.s3.delete_object(Bucket=self.bucket, Key=key)
        except ClientError as exc:
            # Log and continue – missing objects should not block workflow deletion
            print(f"⚠️  Failed to delete S3 object {key}: {exc}")


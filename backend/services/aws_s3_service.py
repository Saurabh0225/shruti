import boto3
import os
import mimetypes
from botocore.exceptions import NoCredentialsError
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET_NAME = os.getenv("AWS_S3_BUCKET")
AWS_REGION = os.getenv("AWS_S3_REGION")

s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

def upload_file_to_s3(file, s3_path):
    """
    Upload file object to AWS S3
    Supports:
    - Flask uploaded files
    - Local generated files
    """

    try:

        # Detect content type
        content_type = mimetypes.guess_type(s3_path)[0]

        if not content_type:
            content_type = "application/octet-stream"

        s3.upload_fileobj(
            file,
            AWS_BUCKET_NAME,
            s3_path,
            ExtraArgs={
                "ContentType": content_type
            }
        )

        file_url = (
            f"https://{AWS_BUCKET_NAME}.s3."
            f"{AWS_REGION}.amazonaws.com/{s3_path}"
        )

        return {
            "success": True,
            "file_url": file_url,
            "s3_path": s3_path
        }

    except NoCredentialsError:

        return {
            "success": False,
            "error": "AWS credentials not found"
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def generate_presigned_url(s3_path, expiration=3600):
    """
    Generate temporary secure download URL
    """

    try:

        url = s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": AWS_BUCKET_NAME,
                "Key": s3_path
            },
            ExpiresIn=expiration
        )

        return url

    except Exception as e:

        return None


def delete_file_from_s3(s3_path):
    """
    Delete file from S3
    """

    try:

        s3.delete_object(
            Bucket=AWS_BUCKET_NAME,
            Key=s3_path
        )

        return True

    except Exception:

        return False
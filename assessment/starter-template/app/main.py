"""
Simple Document Service
A REST API service for storing and retrieving documents with caching.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import status
from pydantic import BaseModel, Field, ValidationError
import logging
import os
from typing import Optional
import boto3
import redis
from datetime import datetime
from botocore.exceptions import ClientError, NoCredentialsError

# ------------------------------------------------------------------------------
# Logging
# ------------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","message":"%(message)s","module":"%(name)s"}'
)
logger = logging.getLogger(__name__)

# ------------------------------------------------------------------------------
# App
# ------------------------------------------------------------------------------
app = FastAPI(title="Document Service", version="1.0.0")

# ------------------------------------------------------------------------------
# Exception Handlers
# ------------------------------------------------------------------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed messages"""
    logger.error(f"Validation error on {request.method} {request.url.path}: {exc.errors()}")
    errors = exc.errors()
    error_details = []
    for error in errors:
        error_details.append({
            "field": " -> ".join(str(loc) for loc in error.get("loc", [])),
            "message": error.get("msg"),
            "type": error.get("type")
        })
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": error_details,
            "message": "Request validation failed. Please check that your request body is valid JSON with a 'content' field."
        },
    )

# ------------------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------------------
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
STORAGE_BUCKET = os.getenv("STORAGE_BUCKET", "document-service-storage")
MAX_CONTENT_SIZE = 100 * 1024  # 100 KB

CACHE_HOST = os.getenv("CACHE_HOST", "localhost")
CACHE_PORT = int(os.getenv("CACHE_PORT", "6379"))
CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))

# ------------------------------------------------------------------------------
# AWS Clients
# ------------------------------------------------------------------------------
# Initialize S3 client with credentials from environment or default credentials chain
# For local development: AWS credentials can come from:
# 1. Environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
# 2. AWS credentials file (~/.aws/credentials) 
# 3. IAM role (when running on EC2/EKS)
env = os.getenv("ENV", "development")
if env == "development": 
   aws_access_key = os.getenv("ACCESS_KEY_ID")
   aws_secret_key = os.getenv("SECRET_ACCESS_KEY")
else:
   aws_access_key = None
   aws_secret_key = None

if aws_access_key is not None and aws_secret_key is not None:
    # Use explicit credentials from environment variables
    s3_client = boto3.client(
        "s3",
        region_name=AWS_REGION,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key,
    )
    logger.info("S3 client initialized with explicit credentials")
else:
    # Use default credential chain (credentials file, IAM role, etc.)
    s3_client = boto3.client("s3", region_name=AWS_REGION)
    logger.info("S3 client initialized using default credential chain")

# ------------------------------------------------------------------------------
# Redis Cache
# ------------------------------------------------------------------------------
cache_client = redis.Redis(
    host=CACHE_HOST,
    port=CACHE_PORT,
    ssl=True,
    ssl_cert_reqs=None,
    decode_responses=True,
    socket_connect_timeout=10,
    socket_timeout=10
)

# ------------------------------------------------------------------------------
# Models
# ------------------------------------------------------------------------------
class DocumentRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=MAX_CONTENT_SIZE)

class DocumentResponse(BaseModel):
    id: str
    content: str
    created_at: Optional[str]

# ------------------------------------------------------------------------------
# Storage Functions (S3)
# ------------------------------------------------------------------------------
def store_document(document_id: str, content: str) -> None:
    try:
        s3_client.put_object(
            Bucket=STORAGE_BUCKET,
            Key=f"documents/{document_id}",
            Body=content.encode("utf-8"),
            ContentType="text/plain"
        )
        logger.info(f"Stored document {document_id} in S3")
    except NoCredentialsError:
        logger.error("AWS credentials not configured. Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables.")
        raise HTTPException(
            status_code=500,
            detail="AWS credentials not configured. Cannot store document."
        )
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "Unknown")
        error_message = e.response.get("Error", {}).get("Message", str(e))
        logger.error(f"S3 put_object failed: {error_code} - {error_message}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store document: {error_code} - {error_message}"
        )
    except Exception as e:
        logger.error("Unexpected error storing document", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store document: {str(e)}"
        )

def retrieve_document(document_id: str) -> Optional[str]:
    try:
        response = s3_client.get_object(
            Bucket=STORAGE_BUCKET,
            Key=f"documents/{document_id}"
        )
        return response["Body"].read().decode("utf-8")
    except s3_client.exceptions.NoSuchKey:
        return None
    except NoCredentialsError:
        logger.error("AWS credentials not configured. Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables.")
        raise HTTPException(
            status_code=500,
            detail="AWS credentials not configured. Cannot retrieve document."
        )
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "Unknown")
        error_message = e.response.get("Error", {}).get("Message", str(e))
        logger.error(f"S3 get_object failed: {error_code} - {error_message}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve document: {error_code} - {error_message}"
        )
    except Exception as e:
        logger.error("Unexpected error retrieving document", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve document: {str(e)}"
        )

# ------------------------------------------------------------------------------
# Cache Functions (Redis)
# ------------------------------------------------------------------------------
def get_from_cache(document_id: str) -> Optional[str]:
    try:
        value = cache_client.get(f"document:{document_id}")
        if value:
            logger.info(f"Cache HIT for {document_id}")
        else:
            logger.info(f"Cache MISS for {document_id}")
        return value
    except Exception:
        logger.warning("Redis GET failed", exc_info=True)
        return None

def set_in_cache(document_id: str, content: str) -> None:
    try:
        cache_client.setex(
            f"document:{document_id}",
            CACHE_TTL,
            content
        )
        logger.info(f"Cached document {document_id}")
    except Exception:
        logger.warning("Redis SET failed", exc_info=True)

def invalidate_cache(document_id: str) -> None:
    try:
        cache_client.delete(f"document:{document_id}")
        logger.info(f"Invalidated cache {document_id}")
    except Exception:
        logger.warning("Redis DELETE failed", exc_info=True)

# ------------------------------------------------------------------------------
# Health Check
# ------------------------------------------------------------------------------
@app.get("/health")
async def health_check():
    health_status = {"status": "healthy"}

    # S3 check
    try:
        s3_client.head_bucket(Bucket=STORAGE_BUCKET)
        health_status["storage"] = "ok"
    except NoCredentialsError:
        health_status["storage"] = "no_credentials"
        health_status["storage_error"] = "AWS credentials not configured"
        health_status["status"] = "degraded"
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "Unknown")
        error_message = e.response.get("Error", {}).get("Message", "Unknown error")
        if error_code == "403" or error_code == "AccessDenied":
            health_status["storage"] = "access_denied"
            health_status["storage_error"] = f"AWS access denied: {error_message}"
            health_status["status"] = "degraded"
        elif error_code == "404" or error_code == "NoSuchBucket":
            health_status["storage"] = "bucket_not_found"
            health_status["storage_error"] = f"Bucket {STORAGE_BUCKET} not found"
            health_status["status"] = "degraded"
        else:
            health_status["storage"] = "down"
            health_status["storage_error"] = f"{error_code}: {error_message}"
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["storage"] = "down"
        health_status["storage_error"] = str(e)
        health_status["status"] = "degraded"

    # Redis check
    try:
        cache_client.ping()
        health_status["cache"] = "ok"
    except Exception as e:
        health_status["cache"] = "down"
        health_status["cache_error"] = str(e)
        health_status["status"] = "degraded"

    return health_status

# ------------------------------------------------------------------------------
# APIs
# ------------------------------------------------------------------------------
@app.put("/documents/{document_id}")
async def put_document(document_id: str, request: DocumentRequest):
    """
    Store a document with the given ID.
    
    Request body must be JSON with a 'content' field:
    {
        "content": "Your document content here"
    }
    """
    logger.info(f"PUT /documents/{document_id} - Content length: {len(request.content)}")
    
    if len(request.content) > MAX_CONTENT_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Document too large. Maximum size is {MAX_CONTENT_SIZE} bytes"
        )

    try:
        store_document(document_id, request.content)
        invalidate_cache(document_id)
        
        logger.info(f"Successfully stored document {document_id}")
        return {
            "id": document_id,
            "status": "stored",
            "size": len(request.content)
        }
    except Exception as e:
        logger.error(f"Failed to store document {document_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to store document"
        )

@app.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    cached = get_from_cache(document_id)
    if cached:
        return DocumentResponse(
            id=document_id,
            content=cached,
            created_at=datetime.utcnow().isoformat()
        )

    content = retrieve_document(document_id)
    if content is None:
        raise HTTPException(404, "Document not found")

    set_in_cache(document_id, content)

    return DocumentResponse(
        id=document_id,
        content=content,
        created_at=datetime.utcnow().isoformat()
    )

# ------------------------------------------------------------------------------
# Local Run
# ------------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

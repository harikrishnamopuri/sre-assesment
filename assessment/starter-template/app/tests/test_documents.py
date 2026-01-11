from botocore.exceptions import ClientError
import app


def test_health_check_ok(client, mock_s3, mock_redis):
    mock_s3.head_bucket.return_value = {}
    mock_redis.ping.return_value = True

    response = client.get("/health")
    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "healthy"
    assert data["storage"] == "ok"
    assert data["cache"] == "ok"


def test_put_document_success(client, mock_s3, mock_redis):
    payload = {"content": "hello world"}

    response = client.put("/documents/doc1", json=payload)

    assert response.status_code == 200
    assert response.json()["status"] == "stored"

    mock_s3.put_object.assert_called_once()
    mock_redis.delete.assert_called_once_with("document:doc1")


def test_put_document_validation_error(client):
    response = client.put("/documents/doc1", json={})

    assert response.status_code == 422
    assert "Request validation failed" in response.json()["message"]


def test_get_document_cache_hit(client, mock_redis):
    mock_redis.get.return_value = "cached content"

    response = client.get("/documents/doc1")

    assert response.status_code == 200
    assert response.json()["content"] == "cached content"


def test_get_document_cache_miss_s3_hit(client, mock_s3, mock_redis):
    mock_redis.get.return_value = None
    mock_s3.get_object.return_value = {
        "Body": MagicMock(read=lambda: b"s3 content")
    }

    response = client.get("/documents/doc1")

    assert response.status_code == 200
    assert response.json()["content"] == "s3 content"

    mock_redis.setex.assert_called_once()


def test_get_document_not_found(client, mock_s3, mock_redis):
    mock_redis.get.return_value = None

    mock_s3.get_object.side_effect = app.s3_client.exceptions.NoSuchKey(
        {}, "GetObject"
    )

    response = client.get("/documents/missing")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_s3_put_failure(client, mock_s3):
    mock_s3.put_object.side_effect = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "Denied"}},
        "PutObject"
    )

    response = client.put("/documents/doc1", json={"content": "fail"})

    assert response.status_code == 500
    assert "Failed to store document" in response.json()["detail"]

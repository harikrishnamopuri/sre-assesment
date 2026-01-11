import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
import app


@pytest.fixture
def client():
    return TestClient(app.app)


@pytest.fixture(autouse=True)
def mock_s3(mocker):
    mock_s3_client = MagicMock()
    mocker.patch.object(app, "s3_client", mock_s3_client)
    return mock_s3_client


@pytest.fixture(autouse=True)
def mock_redis(mocker):
    mock_redis_client = MagicMock()
    mocker.patch.object(app, "cache_client", mock_redis_client)
    return mock_redis_client

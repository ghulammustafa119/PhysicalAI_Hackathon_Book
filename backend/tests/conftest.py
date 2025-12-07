
import pytest
from fastapi.testclient import TestClient
from backend.src.api.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

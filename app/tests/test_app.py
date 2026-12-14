from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)
Base.metadata.create_all(bind=TEST_ENGINE)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "connected"}


def test_create_and_list_deployments():
    payload = {
        "service_name": "infrapulse-api",
        "version": "v1.0.0",
        "environment": "production",
        "status": "success",
        "commit_sha": "abc1234",
    }
    create_resp = client.post("/api/v1/deployments", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["service_name"] == "infrapulse-api"
    assert created["version"] == "v1.0.0"

    list_resp = client.get("/api/v1/deployments")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) >= 1
    assert items[0]["commit_sha"] == "abc1234"

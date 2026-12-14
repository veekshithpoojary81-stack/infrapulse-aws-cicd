from contextlib import asynccontextmanager
from typing import List
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import DeploymentRecord
from app.schemas import DeploymentCreate, DeploymentResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="InfraPulse Deployment Tracker",
    description="CI/CD-automated FastAPI service behind Nginx on Ubuntu EC2 with AWS RDS MySQL.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {exc}",
        )


@app.post(
    "/api/v1/deployments",
    response_model=DeploymentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Deployments"],
)
def create_deployment(payload: DeploymentCreate, db: Session = Depends(get_db)):
    record = DeploymentRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get(
    "/api/v1/deployments",
    response_model=List[DeploymentResponse],
    tags=["Deployments"],
)
def list_deployments(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(DeploymentRecord)
        .order_by(DeploymentRecord.deployed_at.desc())
        .limit(limit)
        .all()
    )

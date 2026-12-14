from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class DeploymentCreate(BaseModel):
    service_name: str = Field(..., min_length=2, max_length=100, examples=["auth-api"])
    version: str = Field(..., min_length=1, max_length=50, examples=["v1.4.2"])
    environment: str = Field(default="production", max_length=30)
    status: str = Field(default="success", max_length=30)
    commit_sha: Optional[str] = Field(default=None, max_length=40)


class DeploymentResponse(DeploymentCreate):
    id: int
    deployed_at: datetime

    model_config = ConfigDict(from_attributes=True)

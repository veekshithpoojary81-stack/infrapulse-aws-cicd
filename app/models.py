from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String
from app.database import Base


class DeploymentRecord(Base):
    __tablename__ = "deployments"

    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String(100), nullable=False, index=True)
    version = Column(String(50), nullable=False)
    environment = Column(String(30), nullable=False, default="production")
    status = Column(String(30), nullable=False, default="success")
    commit_sha = Column(String(40), nullable=True)
    deployed_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

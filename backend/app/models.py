from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RequestLog(Base):
    __tablename__ = "request_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    pod_name: Mapped[str] = mapped_column(String(255), index=True)
    node_name: Mapped[str] = mapped_column(String(255), default="unknown")
    namespace: Mapped[str] = mapped_column(String(255), default="default")
    cloud_provider: Mapped[str] = mapped_column(String(100), default="local-minikube")
    cloud_region: Mapped[str] = mapped_column(String(100), default="local")
    app_instance_id: Mapped[str] = mapped_column(String(255), index=True)
    app_version: Mapped[str] = mapped_column(String(50), default="1.0.0")
    client_host: Mapped[str] = mapped_column(String(255), default="unknown")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

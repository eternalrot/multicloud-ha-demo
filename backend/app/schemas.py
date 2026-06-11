from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WhoAmIResponse(BaseModel):
    status: str
    database_write_status: str
    request_log_id: int | None
    app_instance_id: str
    pod_name: str
    node_name: str
    namespace: str
    cloud_provider: str
    cloud_region: str
    app_version: str
    hostname: str
    uptime_seconds: int
    timestamp: datetime


class RequestLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pod_name: str
    node_name: str
    namespace: str
    cloud_provider: str
    cloud_region: str
    app_instance_id: str
    app_version: str
    client_host: str
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: datetime

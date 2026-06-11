import os
import socket
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Depends, FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import Base, check_database_connection, engine, get_db
from app.models import RequestLog
from app.schemas import HealthResponse, RequestLogResponse, WhoAmIResponse

APP_INSTANCE_ID = str(uuid4())
START_TIME = time.time()


def get_env(name: str, default: str = "unknown") -> str:
    return os.getenv(name, default)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # For a small educational demo this is acceptable.
    # In production, database migrations should be handled by Alembic or a migration job.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Multicloud HA Demo Backend",
    description="FastAPI backend for demonstrating Kubernetes replicas, load balancing and shared PostgreSQL storage.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["root"])
def root():
    return {
        "service": "multicloud-ha-demo-backend",
        "docs": "/docs",
        "health": "/api/health",
        "whoami": "/api/whoami",
        "requests": "/api/requests",
    }


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health():
    return HealthResponse(
        status="ok",
        service="backend",
        timestamp=datetime.now(timezone.utc),
    )


@app.get("/api/db-health", tags=["health"])
def db_health():
    try:
        check_database_connection()
        return {
            "status": "ok",
            "database": "reachable",
            "timestamp": datetime.now(timezone.utc),
        }
    except Exception as exc:
        return {
            "status": "error",
            "database": "unreachable",
            "error": str(exc),
            "timestamp": datetime.now(timezone.utc),
        }


@app.get("/api/whoami", response_model=WhoAmIResponse, tags=["demo"])
def whoami(request: Request, db: Session = Depends(get_db)):
    pod_name = get_env("POD_NAME", socket.gethostname())
    node_name = get_env("NODE_NAME", "local-machine")
    namespace = get_env("POD_NAMESPACE", "local")
    cloud_provider = get_env("CLOUD_PROVIDER", "local-minikube")
    cloud_region = get_env("CLOUD_REGION", "local")
    app_version = get_env("APP_VERSION", "1.0.0")
    client_host = request.client.host if request.client else "unknown"

    request_log_id: int | None = None
    database_write_status = "not_attempted"

    try:
        log = RequestLog(
            pod_name=pod_name,
            node_name=node_name,
            namespace=namespace,
            cloud_provider=cloud_provider,
            cloud_region=cloud_region,
            app_instance_id=APP_INSTANCE_ID,
            app_version=app_version,
            client_host=client_host,
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        request_log_id = log.id
        database_write_status = "ok"
    except Exception:
        db.rollback()
        database_write_status = "failed"

    return WhoAmIResponse(
        status="ok",
        database_write_status=database_write_status,
        request_log_id=request_log_id,
        app_instance_id=APP_INSTANCE_ID,
        pod_name=pod_name,
        node_name=node_name,
        namespace=namespace,
        cloud_provider=cloud_provider,
        cloud_region=cloud_region,
        app_version=app_version,
        hostname=socket.gethostname(),
        uptime_seconds=int(time.time() - START_TIME),
        timestamp=datetime.now(timezone.utc),
    )


@app.get("/api/requests", response_model=list[RequestLogResponse], tags=["demo"])
def get_recent_requests(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return (
        db.query(RequestLog)
        .order_by(desc(RequestLog.created_at))
        .limit(limit)
        .all()
    )


@app.delete("/api/requests", tags=["demo"])
def clear_requests(db: Session = Depends(get_db)):
    deleted_count = db.query(RequestLog).delete()
    db.commit()
    return {
        "status": "ok",
        "deleted_count": deleted_count,
    }


@app.get("/api/database-info", tags=["demo"])
def database_info():
    return {
        "database": "PostgreSQL",
        "demo_mode": "single-instance database",
        "implemented": [
            "shared database for multiple backend replicas",
            "persistent volume in Kubernetes",
            "request logging",
        ],
        "not_implemented_in_code": [
            "database replication",
            "automatic database failover",
            "database sharding",
        ],
        "production_note": "In production, database high availability should use replication, backups, failover automation and possibly managed database services.",
    }

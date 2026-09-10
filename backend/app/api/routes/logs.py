"""Log ingestion and querying routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.models import LogEntry, User
from app.models.schemas import LogEntryCreate, LogEntryResponse
from app.services.log_processor import process_log_entry

router = APIRouter()


@router.post("/", response_model=LogEntryResponse, status_code=201)
async def ingest_log(
    log_data: LogEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log_entry = await process_log_entry(db, log_data)
    return log_entry


@router.post("/bulk", status_code=201)
async def ingest_logs_bulk(
    logs: list[LogEntryCreate],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if len(logs) > settings.MAX_BULK_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Batch size exceeds maximum of {settings.MAX_BULK_SIZE}",
        )
    results = []
    for log_data in logs:
        entry = await process_log_entry(db, log_data)
        results.append(entry)
    return {"processed": len(results)}


@router.get("/", response_model=list[LogEntryResponse])
async def list_logs(
    source_ip: str | None = None,
    event_type: str | None = None,
    is_suspicious: bool | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(LogEntry).order_by(LogEntry.timestamp.desc())

    if source_ip:
        query = query.where(LogEntry.source_ip == source_ip)
    if event_type:
        query = query.where(LogEntry.event_type == event_type)
    if is_suspicious is not None:
        query = query.where(LogEntry.is_suspicious == is_suspicious)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/stats")
async def log_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total = await db.execute(select(func.count(LogEntry.id)))
    suspicious = await db.execute(select(func.count(LogEntry.id)).where(LogEntry.is_suspicious == True))
    return {"total": total.scalar(), "suspicious": suspicious.scalar()}

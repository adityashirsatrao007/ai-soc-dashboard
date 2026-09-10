"""Alert management routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Alert, AlertStatus, Severity, User
from app.models.schemas import AlertResponse, AlertUpdate

router = APIRouter()


@router.get("/", response_model=list[AlertResponse])
async def list_alerts(
    status: str | None = None,
    severity: str | None = None,
    threat_type: str | None = None,
    source_ip: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Alert).order_by(Alert.created_at.desc())

    if status:
        query = query.where(Alert.status == AlertStatus(status))
    if severity:
        query = query.where(Alert.severity == Severity(severity))
    if threat_type:
        query = query.where(Alert.threat_type.ilike(f"%{threat_type}%"))
    if source_ip:
        query = query.where(Alert.source_ip == source_ip)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/stats/summary")
async def alert_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total = await db.execute(select(func.count(Alert.id)))
    critical = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.CRITICAL))
    high = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.HIGH))
    medium = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.MEDIUM))
    low = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.LOW))
    open_count = await db.execute(select(func.count(Alert.id)).where(Alert.status == AlertStatus.OPEN))

    return {
        "total": total.scalar(),
        "critical": critical.scalar(),
        "high": high.scalar(),
        "medium": medium.scalar(),
        "low": low.scalar(),
        "open": open_count.scalar(),
    }


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    update: AlertUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if update.status is not None:
        alert.status = AlertStatus(update.status)
    if update.assignee_id is not None:
        alert.assignee_id = update.assignee_id

    await db.flush()
    await db.refresh(alert)
    return alert

"""Dashboard statistics routes."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Alert, AlertStatus, LogEntry, Severity, User
from app.models.schemas import DashboardStats

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    thirty_days_ago = now - timedelta(days=30)

    total_alerts = await db.execute(select(func.count(Alert.id)))
    critical = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.CRITICAL))
    high = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.HIGH))
    medium = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.MEDIUM))
    low = await db.execute(select(func.count(Alert.id)).where(Alert.severity == Severity.LOW))
    open_count = await db.execute(select(func.count(Alert.id)).where(Alert.status == AlertStatus.OPEN))
    investigating = await db.execute(
        select(func.count(Alert.id)).where(Alert.status == AlertStatus.INVESTIGATING)
    )
    resolved = await db.execute(select(func.count(Alert.id)).where(Alert.status == AlertStatus.RESOLVED))
    total_logs = await db.execute(select(func.count(LogEntry.id)))
    blocked = await db.execute(
        select(func.count(Alert.id)).where(Alert.status == AlertStatus.RESOLVED, Alert.severity.in_([Severity.CRITICAL, Severity.HIGH]))
    )

    # Alert trend (last 30 days)
    trend_result = await db.execute(
        select(
            func.date(Alert.created_at).label("date"),
            func.count(Alert.id).label("count"),
        )
        .where(Alert.created_at >= thirty_days_ago)
        .group_by(func.date(Alert.created_at))
        .order_by(func.date(Alert.created_at))
    )
    alerts_trend = [{"date": str(row.date), "count": row.count} for row in trend_result.all()]

    # Severity distribution
    severity_dist = await db.execute(
        select(Alert.severity, func.count(Alert.id)).group_by(Alert.severity)
    )
    severity_distribution = {row[0].value: row[1] for row in severity_dist.all()}

    # Top threat types
    top_threats = await db.execute(
        select(Alert.threat_type, func.count(Alert.id).label("count"))
        .group_by(Alert.threat_type)
        .order_by(func.count(Alert.id).desc())
        .limit(10)
    )
    top_threat_types = [{"type": row.threat_type, "count": row.count} for row in top_threats.all()]

    # Top source countries
    top_countries = await db.execute(
        select(Alert.source_country, func.count(Alert.id).label("count"))
        .where(Alert.source_country.isnot(None))
        .group_by(Alert.source_country)
        .order_by(func.count(Alert.id).desc())
        .limit(10)
    )
    top_source_countries = [{"country": row.source_country, "count": row.count} for row in top_countries.all()]

    return DashboardStats(
        total_alerts=total_alerts.scalar() or 0,
        critical_alerts=critical.scalar() or 0,
        high_alerts=high.scalar() or 0,
        medium_alerts=medium.scalar() or 0,
        low_alerts=low.scalar() or 0,
        open_alerts=open_count.scalar() or 0,
        investigating_alerts=investigating.scalar() or 0,
        resolved_alerts=resolved.scalar() or 0,
        total_logs_processed=total_logs.scalar() or 0,
        threats_blocked=blocked.scalar() or 0,
        avg_response_time_minutes=0.0,
        alerts_trend=alerts_trend,
        severity_distribution=severity_distribution,
        top_threat_types=top_threat_types,
        top_source_countries=top_source_countries,
    )

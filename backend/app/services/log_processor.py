"""Log processing service with AI threat detection."""

import asyncio
import json
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import LogEntry, Severity
from app.models.schemas import LogEntryCreate
from app.ai_engine.threat_detector import ThreatDetector

threat_detector = ThreatDetector()


async def process_log_entry(db: AsyncSession, log_data: LogEntryCreate) -> LogEntry:
    timestamp = log_data.timestamp or datetime.now(timezone.utc)

    # Run threat detection in thread pool to avoid blocking event loop
    threat_analysis = await asyncio.to_thread(
        threat_detector.analyze,
        source_ip=log_data.source_ip,
        destination_ip=log_data.destination_ip,
        event_type=log_data.event_type,
        message=log_data.message,
    )

    severity = Severity.INFO
    if threat_analysis["risk_score"] >= 0.8:
        severity = Severity.CRITICAL
    elif threat_analysis["risk_score"] >= 0.6:
        severity = Severity.HIGH
    elif threat_analysis["risk_score"] >= 0.4:
        severity = Severity.MEDIUM
    elif threat_analysis["risk_score"] >= 0.2:
        severity = Severity.LOW

    log_entry = LogEntry(
        timestamp=timestamp,
        source_ip=log_data.source_ip,
        destination_ip=log_data.destination_ip,
        source_port=log_data.source_port,
        destination_port=log_data.destination_port,
        protocol=log_data.protocol,
        event_type=log_data.event_type,
        message=log_data.message,
        raw_log=log_data.raw_log,
        severity=severity,
        is_suspicious=threat_analysis["is_suspicious"],
        threat_score=threat_analysis["risk_score"],
        metadata_json=json.dumps(threat_analysis) if threat_analysis["threats"] else None,
    )

    db.add(log_entry)
    await db.flush()
    return log_entry

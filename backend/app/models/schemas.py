"""Pydantic schemas for API requests and responses."""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# Auth schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8)
    user_type: str = "analyst"


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    user_type: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class LoginRequest(BaseModel):
    username: str
    password: str


# Alert schemas
class AlertResponse(BaseModel):
    id: int
    title: str
    description: str
    severity: str
    status: str
    source_ip: str | None
    source_country: str | None
    source_city: str | None
    source_lat: float | None
    source_lon: float | None
    destination_ip: str | None
    threat_type: str
    risk_score: float
    evidence: str | None
    recommendation: str | None
    assignee_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AlertUpdate(BaseModel):
    status: str | None = None
    assignee_id: int | None = None


# Log schemas
class LogEntryResponse(BaseModel):
    id: int
    timestamp: datetime
    source_ip: str
    destination_ip: str | None
    source_port: int | None
    destination_port: int | None
    protocol: str | None
    event_type: str
    message: str
    severity: str
    is_suspicious: bool
    threat_score: float
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class LogEntryCreate(BaseModel):
    timestamp: datetime | None = None
    source_ip: str
    destination_ip: str | None = None
    source_port: int | None = None
    destination_port: int | None = None
    protocol: str | None = None
    event_type: str
    message: str
    raw_log: str | None = None
    metadata_json: str | None = None


# Stats schemas
class DashboardStats(BaseModel):
    total_alerts: int
    critical_alerts: int
    high_alerts: int
    medium_alerts: int
    low_alerts: int
    open_alerts: int
    investigating_alerts: int
    resolved_alerts: int
    total_logs_processed: int
    threats_blocked: int
    avg_response_time_minutes: float
    alerts_trend: list[dict]
    severity_distribution: dict
    top_threat_types: list[dict]
    top_source_countries: list[dict]


class AlertTrend(BaseModel):
    date: str
    count: int
    severity: str

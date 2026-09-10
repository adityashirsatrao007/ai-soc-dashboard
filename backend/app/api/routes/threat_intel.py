"""Threat intelligence API routes with Firecrawl."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import get_current_user
from app.models.models import User
from app.services.threat_intel import threat_intel

router = APIRouter()


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)


class URLRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2000)


@router.post("/search")
async def search_threats(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
):
    result = await threat_intel.search_threats(request.query, request.limit)
    return result


@router.post("/scrape")
async def scrape_url(
    request: URLRequest,
    current_user: User = Depends(get_current_user),
):
    result = await threat_intel.scrape_url(request.url)
    return result


@router.post("/iocs")
async def extract_iocs(
    request: URLRequest,
    current_user: User = Depends(get_current_user),
):
    iocs = await threat_intel.get_ioc_from_url(request.url)
    return {"iocs": iocs, "count": len(iocs)}


@router.get("/trends")
async def threat_trends(current_user: User = Depends(get_current_user)):
    return await threat_intel.search_threat_trends()

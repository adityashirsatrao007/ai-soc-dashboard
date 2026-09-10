"""Threat intelligence gathering service with Firecrawl integration."""

import ipaddress
import os
import re
from urllib.parse import urlparse

FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "")

BLOCKED_IP_RANGES = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fd00::/8"),
]


def is_safe_url(url: str) -> bool:
    """Validate URL to prevent SSRF attacks."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        hostname = parsed.hostname
        if not hostname:
            return False
        try:
            ip = ipaddress.ip_address(hostname)
            for blocked in BLOCKED_IP_RANGES:
                if ip in blocked:
                    return False
        except ValueError:
            blocked_domains = ["localhost", "127.0.0.1", "0.0.0.0", "metadata.google.internal"]
            if hostname.lower() in blocked_domains:
                return False
        return True
    except Exception:
        return False


class ThreatIntelligenceService:
    """Gather threat intelligence using Firecrawl API."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or FIRECRAWL_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None:
            from firecrawl import FirecrawlApp
            self._client = FirecrawlApp(api_key=self.api_key)
        return self._client

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    async def search_threats(self, query: str, limit: int = 5) -> dict:
        """Search for threat intelligence using Firecrawl."""
        if not self.is_configured:
            return {"data": [], "error": "Firecrawl API key not configured"}
        try:
            result = self.client.search(query, limit=min(limit, 20))
            data = []
            if hasattr(result, "web") and result.web:
                for item in result.web[:limit]:
                    data.append({
                        "title": item.title if hasattr(item, "title") else "",
                        "url": item.url if hasattr(item, "url") else "",
                        "description": item.description if hasattr(item, "description") else "",
                    })
            return {"data": data}
        except Exception as e:
            return {"data": [], "error": str(e)}

    async def scrape_url(self, url: str) -> dict:
        """Scrape a URL using Firecrawl with SSRF protection."""
        if not self.is_configured:
            return {"success": False, "error": "Firecrawl API key not configured"}
        if not is_safe_url(url):
            return {"success": False, "error": "URL not allowed (SSRF protection)"}
        try:
            result = self.client.scrape_url(url)
            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_ioc_from_url(self, url: str) -> list[str]:
        """Extract Indicators of Compromise from a URL."""
        result = await self.scrape_url(url)
        if not result.get("success"):
            return []
        content = str(result.get("data", ""))
        return self._extract_iocs(content)

    def _extract_iocs(self, content: str) -> list[str]:
        """Extract IOCs from text content."""
        iocs = []
        iocs.extend(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", content))
        iocs.extend(re.findall(r"\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}\b", content))
        iocs.extend(re.findall(r"https?://[^\s<>\"']+", content))
        iocs.extend(re.findall(r"\b[a-fA-F0-9]{32}\b|\b[a-fA-F0-9]{40}\b|\b[a-fA-F0-9]{64}\b", content))
        return list(set(iocs))

    async def search_known_threat_actors(self, actor_name: str) -> dict:
        return await self.search_threats(f"threat actor {actor_name} MITRE ATT&CK", limit=5)

    async def search_cve(self, cve_id: str) -> dict:
        return await self.search_threats(f"{cve_id} vulnerability exploit", limit=5)

    async def search_threat_trends(self) -> dict:
        return await self.search_threats("latest cybersecurity threats attack trends 2026", limit=5)


threat_intel = ThreatIntelligenceService()

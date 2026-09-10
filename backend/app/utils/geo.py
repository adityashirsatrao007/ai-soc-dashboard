"""GeoIP utilities for IP geolocation."""

import structlog

logger = structlog.get_logger()

# Fallback country mapping for common IP ranges
IP_COUNTRY_FALLBACK = {
    "10.": "Internal",
    "192.168.": "Internal",
    "172.": "Internal",
    "127.": "Localhost",
}


def get_geo_from_ip(ip: str) -> dict:
    """Get geolocation data from IP address.

    In production, use MaxMind GeoIP2 database.
    This is a fallback for development.
    """
    if ip.startswith(("10.", "192.168.", "172.", "127.")):
        return {"country": "Internal", "city": "Local Network", "lat": 0.0, "lon": 0.0}

    try:
        import geoip2.database
        import geoip2.errors

        reader = geoip2.database.Reader("GeoLite2-City.mmdb")
        response = reader.city(ip)
        return {
            "country": response.country.name or "Unknown",
            "city": response.city.name or "Unknown",
            "lat": response.location.latitude or 0.0,
            "lon": response.location.longitude or 0.0,
        }
    except Exception:
        pass

    return {"country": "Unknown", "city": "Unknown", "lat": 0.0, "lon": 0.0}

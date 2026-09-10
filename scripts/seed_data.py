#!/usr/bin/env python3
"""Seed database with sample data for development and demo."""

import asyncio
import random
from datetime import datetime, timedelta, timezone

import httpx

API_BASE = "http://localhost:8000/api/v1"


async def seed():
    async with httpx.AsyncClient(base_url=API_BASE, timeout=30.0) as client:
        # Register user
        print("Creating demo user...")
        try:
            await client.post("/auth/register", json={
                "email": "analyst@soc.local",
                "username": "analyst",
                "password": "password123",
                "user_type": "analyst",
            })
        except Exception:
            pass

        # Login
        resp = await client.post("/auth/login", json={"username": "analyst", "password": "password123"})
        token = resp.json()["access_token"]
        client.headers["Authorization"] = f"Bearer {token}"
        print(f"Logged in as analyst")

        # Generate sample logs
        print("Generating sample log data...")
        attack_ips = [
            "185.220.101.34", "45.33.32.156", "198.51.100.42",
            "203.0.113.195", "91.189.88.142", "104.244.72.115",
            "77.88.55.77", "185.100.87.206", "194.5.249.125",
        ]
        benign_ips = ["192.168.1.100", "10.0.0.50", "172.16.0.25"]

        events = [
            ("login_attempt", "User login attempt"),
            ("login_failure", "Failed login attempt"),
            ("firewall_block", "Firewall blocked connection"),
            ("intrusion_attempt", "IDS alert: Suspicious activity"),
            ("malware_detection", "Malware detected in file"),
            ("file_access", "File accessed"),
            ("network_connection", "Outbound connection"),
        ]

        malicious_messages = [
            "SQL injection: ' OR 1=1 --",
            "XSS: <script>alert(1)</script>",
            "Brute force: 50 attempts in 5min",
            "Command injection: ; cat /etc/passwd",
            "Port scan: 1000 ports in 30s",
            "Reverse shell to 185.220.101.34:4444",
            "Unauthorized access to /etc/shadow",
        ]

        logs = []
        now = datetime.now(timezone.utc)

        for i in range(200):
            is_attack = random.random() < 0.35
            source_ip = random.choice(attack_ips if is_attack else benign_ips)
            event_type, base_msg = random.choice(events)

            if is_attack and random.random() < 0.5:
                message = random.choice(malicious_messages)
            else:
                message = f"{base_msg} from {source_ip}"

            timestamp = now - timedelta(seconds=random.randint(0, 86400 * 7))

            logs.append({
                "timestamp": timestamp.isoformat(),
                "source_ip": source_ip,
                "destination_ip": f"10.0.{random.randint(0, 255)}.{random.randint(1, 254)}",
                "source_port": random.randint(1024, 65535),
                "destination_port": random.choice([22, 80, 443, 3306, 5432]),
                "protocol": "TCP",
                "event_type": event_type,
                "message": message,
            })

        # Ingest in batches
        batch_size = 50
        for i in range(0, len(logs), batch_size):
            batch = logs[i:i + batch_size]
            resp = await client.post("/logs/bulk", json=batch)
            print(f"  Ingested batch {i // batch_size + 1}: {resp.json()}")

        # Get stats
        resp = await client.get("/stats/dashboard")
        stats = resp.json()
        print(f"\nDashboard Stats:")
        print(f"  Total Alerts: {stats['total_alerts']}")
        print(f"  Critical: {stats['critical_alerts']}")
        print(f"  High: {stats['high_alerts']}")
        print(f"  Medium: {stats['medium_alerts']}")
        print(f"  Open: {stats['open_alerts']}")
        print(f"  Logs Processed: {stats['total_logs_processed']}")
        print(f"\nTop Threat Types: {stats['top_threat_types'][:5]}")
        print(f"Top Countries: {stats['top_source_countries'][:5]}")

        print("\nSeeding complete!")
        print("Login: analyst / password123")
        print("Dashboard: http://localhost:5173")


if __name__ == "__main__":
    asyncio.run(seed())

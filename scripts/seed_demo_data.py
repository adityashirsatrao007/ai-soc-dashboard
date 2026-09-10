"""Seed the database with realistic sample data."""
import asyncio
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.models import User, Alert, LogEntry, ThreatFeed, UserType, AlertStatus, Severity

DATABASE_URL = settings.DATABASE_URL or "sqlite+aiosqlite:///./soc.db"
engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

TITLES = {
    "critical": [
        "Brute Force Attack on Admin Portal",
        "Ransomware Encryption Detected",
        "Active Data Exfiltration in Progress",
        "Zero-Day Exploit Attempt Detected",
        "C2 Server Communication Established",
        "Privilege Escalation to Root",
        "APT Lateral Movement Detected",
        "Database Breach Confirmed",
    ],
    "high": [
        "SQL Injection Attack Detected",
        "Malware Binary Downloaded",
        "DDoS Attack in Progress",
        "Phishing Campaign Infrastructure",
        "Unauthorized VPN Access Detected",
        "Encrypted C2 Channel Active",
        "Suspicious PowerShell Execution",
        "Credential Dump Detected",
    ],
    "medium": [
        "Port Scan from External IP",
        "DNS Tunneling Activity",
        "Suspicious Cron Job Created",
        "Unusual Login Time Detected",
        "Failed MFA Attempts",
        "Web Shell Upload Attempt",
        "Credential Stuffing Attack",
        "Anomalous DNS Query Volume",
    ],
    "low": [
        "Outdated Software Detected",
        "Weak Password Policy Violation",
        "Missing Security Patch",
        "Unusual User Agent String",
        "API Key Rotation Due",
        "Certificate Expiring Soon",
        "Information Disclosure Risk",
        "Non-Critical Vulnerability Found",
    ],
}

EVENT_TYPES = ["firewall", "ids", "authentication", "web_access", "system", "dns", "email", "malware"]

EVENT_DESCRIPTIONS = [
    "GET /api/users 200 OK",
    "POST /api/auth/login 200 OK",
    "GET /dashboard 200 OK",
    "PUT /api/profile 200 OK",
    "GET /static/js/main.js 200 OK",
    "POST /api/alerts 201 Created",
    "GET /api/logs 200 OK",
    "DELETE /api/sessions/expired 200 OK",
    "GET /api/health 200 OK",
    "POST /api/webhooks 201 Created",
]

SUSPICIOUS_DESCRIPTIONS = [
    "GET /admin/config 403 Forbidden",
    "POST /login' OR '1'='1 400 Bad Request",
    "GET /../../etc/passwd 400 Bad Request",
    "POST /api/exec 401 Unauthorized",
    "GET /wp-admin/install.php 404 Not Found",
    "POST /api/upload.exe 403 Forbidden",
    "GET /debug/vars 403 Forbidden",
]

ATTACK_DESCRIPTIONS = [
    "SQL Injection: ' UNION SELECT username,password FROM users --",
    "XSS: <script>document.cookie='stolen'</script>",
    "Command Injection: ; cat /etc/shadow",
    "Path Traversal: ../../../../etc/shadow",
    "C2 Beacon: outbound to 192.0.2.100:4444",
    "Data Exfiltration: 2.5GB upload to pastebin.com",
    "Ransomware: encrypting files in /home",
    "Webshell: /uploads/shell.php executed",
]

PROTOCOLS = ["TCP", "UDP", "HTTP", "HTTPS", "DNS", "SMTP", "SSH", "RDP", "ICMP"]

IPS = [
    "203.0.113.45", "198.51.100.23", "192.0.2.50", "203.0.113.99",
    "10.0.2.34", "10.0.3.12", "198.51.100.77", "10.0.1.88",
    "203.0.113.22", "192.0.2.150", "10.0.1.20", "10.0.2.55",
    "10.0.4.10", "203.0.113.88", "172.16.0.55", "10.0.0.99",
]

ALERT_TYPES = [
    "brute_force", "sql_injection", "malware", "xss", "port_scan",
    "privilege_escalation", "ddos", "phishing", "data_exfiltration",
    "malware_c2", "dns_anomaly", "insider_threat", "ransomware",
    "vulnerability", "anomalous_access",
]

COUNTRIES = [
    ("United States", 37.7749, -122.4194),
    ("China", 39.9042, 116.4074),
    ("Russia", 55.7558, 37.6173),
    ("Brazil", -15.7975, -47.8919),
    ("Germany", 52.5200, 13.4050),
    ("India", 28.6139, 77.2090),
    ("Ukraine", 50.4501, 30.5234),
    ("North Korea", 39.0392, 125.7625),
]

SOFTWARES = ["Apache 2.4.51", "Nginx 1.21.0", "OpenSSL 1.1.1k", "WordPress 5.8", "Drupal 9.2", "Jenkins 2.300"]

def gen_alert_description(alert_type: str, ip: str) -> str:
    templates = {
        "brute_force": f"Multiple failed login attempts from {ip}. {random.randint(50,500)} attempts in {random.randint(1,30)} minutes targeting admin account.",
        "sql_injection": f"SQL injection payload detected in request from {ip}: ' OR 1=1 --",
        "malware": f"Known malware signature {random.randint(1000,9999)}a1b2c3d4 detected in file from {ip}.",
        "xss": f"Cross-site scripting attempt from {ip}: <script>alert('XSS')</script>",
        "port_scan": f"Sequential port scan from {ip}: {random.randint(10,1000)} ports scanned in {random.randint(1,10)} minutes.",
        "privilege_escalation": f"User attempted admin access from {ip} without authorization.",
        "ddos": f"DDoS attack: {random.randint(1000,50000)} requests/sec from {random.randint(10,100)} IPs.",
        "phishing": f"Phishing email with malicious link detected from {ip}.",
        "data_exfiltration": f"Large data transfer: {round(random.uniform(0.5,50),1)}GB sent to external host from {ip}.",
        "malware_c2": f"C2 communication detected: {ip} -> 192.0.2.{random.randint(1,254)}:{random.choice([4444,8443])}",
        "dns_anomaly": f"High DNS query volume: {random.randint(100,10000)} requests to suspicious TLD from {ip}.",
        "insider_threat": f"User accessed {random.randint(5,50)} sensitive files outside business hours from {ip}.",
        "ransomware": f"File encryption detected: {random.randint(100,10000)} files affected from {ip}.",
        "vulnerability": f"Critical CVE-2024-{random.randint(1000,9999)} found on {random.choice(SOFTWARES)}.",
        "anomalous_access": f"API access from unusual location: {random.choice(COUNTRIES)[0]} instead of US.",
    }
    return templates.get(alert_type, f"Suspicious activity from {ip}.")


async def seed():
    async with SessionLocal() as session:
        # Create users
        users_data = [
            {"email": "analyst@soc.com", "username": "analyst", "password": "password123", "type": UserType.ANALYST},
            {"email": "admin@soc.com", "username": "admin", "password": "admin123", "type": UserType.ADMIN},
            {"email": "jdoe@soc.com", "username": "jdoe", "password": "pass123", "type": UserType.ANALYST},
            {"email": "asmith@soc.com", "username": "asmith", "password": "pass123", "type": UserType.ANALYST},
        ]
        
        users = []
        for u in users_data:
            user = User(
                email=u["email"],
                username=u["username"],
                hashed_password=get_password_hash(u["password"]),
                user_type=u["type"],
            )
            session.add(user)
            users.append(user)
        await session.flush()
        print(f"Created {len(users)} users")

        # Create alerts
        now = datetime.now(timezone.utc)
        alerts = []
        for i in range(45):
            severity = random.choices(
                ["critical", "high", "medium", "low"],
                weights=[15, 30, 35, 20],
                k=1
            )[0]
            alert_type = random.choice(ALERT_TYPES)
            ip = random.choice(IPS)
            country = random.choice(COUNTRIES)
            
            alert = Alert(
                title=random.choice(TITLES[severity]),
                description=gen_alert_description(alert_type, ip),
                severity=Severity(severity),
                source_ip=ip,
                source_country=country[0],
                source_lat=country[1] + random.uniform(-0.5, 0.5),
                source_lon=country[2] + random.uniform(-0.5, 0.5),
                threat_type=alert_type,
                risk_score=round(random.uniform(0.3, 1.0), 2),
                status=random.choices(
                    ["open", "investigating", "resolved"],
                    weights=[50, 25, 25],
                    k=1
                )[0],
                assignee_id=random.choice(users).id if random.random() > 0.3 else None,
                created_at=now - timedelta(
                    hours=random.randint(0, 168),
                    minutes=random.randint(0, 59),
                ),
            )
            session.add(alert)
            alerts.append(alert)
        await session.flush()
        print(f"Created {len(alerts)} alerts")

        # Create log entries
        logs = []
        for i in range(300):
            is_suspicious = random.random() < 0.25
            is_attack = is_suspicious and random.random() < 0.35
            
            if is_attack:
                msg = random.choice(ATTACK_DESCRIPTIONS)
                risk = round(random.uniform(0.7, 1.0), 2)
                severity = Severity.HIGH if random.random() > 0.5 else Severity.CRITICAL
            elif is_suspicious:
                msg = random.choice(SUSPICIOUS_DESCRIPTIONS)
                risk = round(random.uniform(0.4, 0.7), 2)
                severity = Severity.MEDIUM
            else:
                msg = random.choice(EVENT_DESCRIPTIONS)
                risk = round(random.uniform(0.0, 0.2), 2)
                severity = Severity.INFO

            src_port = random.choice([80, 443, 22, 53, 8080, 3389, 445, 139, 21, 25, 110, 143, 993, 995])
            dst_port = random.choice([80, 443, 22, 53, 8080, 3389, 445, 139, 3306, 5432, 6379, 27017])

            log = LogEntry(
                timestamp=now - timedelta(
                    hours=random.randint(0, 48),
                    minutes=random.randint(0, 59),
                    seconds=random.randint(0, 59),
                ),
                source_ip=random.choice(IPS),
                destination_ip=f"10.0.{random.randint(1,10)}.{random.randint(1,254)}",
                source_port=src_port,
                destination_port=dst_port,
                protocol=random.choice(PROTOCOLS),
                event_type=random.choice(EVENT_TYPES),
                message=msg,
                raw_log=f'{{"src_ip":"{random.choice(IPS)}","dst_port":{dst_port},"proto":"{random.choice(PROTOCOLS)}","msg":"{msg}"}}',
                severity=severity,
                is_suspicious=is_suspicious or is_attack,
                threat_score=risk,
            )
            session.add(log)
            logs.append(log)
        await session.flush()
        print(f"Created {len(logs)} log entries")

        # Create threat feed entries
        threat_ips = [
            ("203.0.113.45", "botnet", 0.95, "AbuseIPDB"),
            ("198.51.100.23", "scanner", 0.88, "Shodan"),
            ("192.0.2.50", "malware", 0.92, "VirusTotal"),
            ("203.0.113.99", "c2", 0.85, "AlienVault OTX"),
            ("10.0.2.34", "insider", 0.70, "Internal"),
            ("10.0.3.12", "recon", 0.65, "Internal"),
            ("198.51.100.77", "ddos", 0.90, "Cloudflare"),
            ("203.0.113.88", "phishing", 0.78, "PhishTank"),
        ]
        
        feeds = []
        for ip, ttype, conf, source in threat_ips:
            feed = ThreatFeed(
                ip_address=ip,
                threat_type=ttype,
                confidence=conf,
                source=source,
                first_seen=now - timedelta(days=random.randint(1, 30)),
                last_seen=now - timedelta(hours=random.randint(1, 24)),
                is_active=True,
            )
            session.add(feed)
            feeds.append(feed)
        await session.flush()
        print(f"Created {len(feeds)} threat feed entries")

        await session.commit()
        print("\n✓ Database seeded successfully!")
        print("  Users: analyst/password123, admin/admin123")
        print(f"  Alerts: {len(alerts)}")
        print(f"  Logs: {len(logs)}")
        print(f"  Threat Feeds: {len(feeds)}")

if __name__ == "__main__":
    asyncio.run(seed())

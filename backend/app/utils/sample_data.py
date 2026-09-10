"""Log sample generator for testing and demo purposes."""

import random
from datetime import datetime, timedelta, timezone

ATTACK_IPS = [
    "185.220.101.34",
    "45.33.32.156",
    "198.51.100.42",
    "203.0.113.195",
    "91.189.88.142",
    "104.244.72.115",
    "77.88.55.77",
    "185.100.87.206",
    "194.5.249.125",
    "62.210.105.116",
]

BENIGN_IPS = [
    "192.168.1.100",
    "10.0.0.50",
    "172.16.0.25",
    "192.168.1.200",
    "10.0.1.75",
]

EVENT_TYPES = [
    ("login_attempt", "User login attempt from {ip}", 0.3),
    ("login_success", "Successful login from {ip}", 0.1),
    ("login_failure", "Failed login attempt from {ip}", 0.5),
    ("file_access", "File accessed: /var/log/{file}", 0.2),
    ("network_connection", "Outbound connection to {ip}:{port}", 0.4),
    ("firewall_block", "Firewall blocked connection from {ip}", 0.7),
    ("intrusion_attempt", "IDS alert: Suspicious activity from {ip}", 0.85),
    ("malware_detection", "Malware detected in file: {file}", 0.9),
    ("privilege_escalation", "sudo: user={user} : TTY=pts/0 ; PWD=/root ; USER=root ; COMMAND=/bin/bash", 0.95),
    ("data_exfiltration", "Large data transfer detected: 2.3GB to external IP", 0.88),
]

MALICIOUS_MESSAGES = [
    "SQL injection attempt: ' OR 1=1 --",
    "XSS payload detected: <script>alert('xss')</script>",
    "Brute force detected: 50 failed attempts in 5 minutes",
    "Command injection: ; cat /etc/passwd",
    "Port scan detected: 1000 ports scanned in 30 seconds",
    "Reverse shell connection to 185.220.101.34:4444",
    "Unauthorized access to /etc/shadow",
    "Suspicious PowerShell execution: Invoke-WebRequest",
    "Credential stuffing attempt with 10000 passwords",
    "Lateral movement detected: SMB connection to 5 hosts",
]

LOG_FILES = ["auth.log", "syslog", "access.log", "error.log", "security.log"]


def generate_log_batch(count: int = 100) -> list[dict]:
    logs = []
    now = datetime.now(timezone.utc)

    for _ in range(count):
        is_attack = random.random() < 0.3
        source_ip = random.choice(ATTACK_IPS if is_attack else BENIGN_IPS)

        event_type, message_template, base_score = random.choice(EVENT_TYPES)
        message = message_template.format(
            ip=source_ip,
            port=random.randint(1024, 65535),
            file=random.choice(LOG_FILES),
            user=random.choice(["root", "admin", "www-data", "postgres"]),
        )

        if is_attack and random.random() < 0.4:
            message = random.choice(MALICIOUS_MESSAGES)

        timestamp = now - timedelta(seconds=random.randint(0, 86400))

        logs.append({
            "timestamp": timestamp.isoformat(),
            "source_ip": source_ip,
            "destination_ip": f"10.0.{random.randint(0, 255)}.{random.randint(1, 254)}",
            "source_port": random.randint(1024, 65535),
            "destination_port": random.choice([22, 80, 443, 3306, 5432, 8080, 8443]),
            "protocol": random.choice(["TCP", "UDP", "ICMP"]),
            "event_type": event_type,
            "message": message,
            "raw_log": f"{timestamp.strftime('%b %d %H:%M:%S')} hostname {event_type}: {message}",
        })

    return logs

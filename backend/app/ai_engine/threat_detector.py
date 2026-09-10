"""AI-powered threat detection engine."""

import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone


class ThreatDetector:
    def __init__(self):
        self.brute_force_tracker: dict[str, list[datetime]] = defaultdict(list)
        self.brute_force_threshold = 10
        self.brute_force_window = timedelta(minutes=5)

        self.known_attack_patterns = [
            (r"(?i)(sql\s*injection|union\s+select|drop\s+table|insert\s+into)", "sql_injection", 0.9),
            (r"(?i)(<script|javascript:|onerror|onload|eval\s*\()", "xss_attack", 0.85),
            (r"(?i)(\/etc\/passwd|\/etc\/shadow|cmd\.exe|powershell)", "command_injection", 0.9),
            (r"(?i)(brute\s*force|too\s+many\s+attempts|account\s+locked)", "brute_force", 0.8),
            (r"(?i)(malware|trojan|virus|ransomware|worm)", "malware", 0.85),
            (r"(?i)(phishing|social\s+engineering|credential\s+harvest)", "phishing", 0.8),
            (r"(?i)(ddos|denial\s+of\s+service|flood|amplification)", "ddos", 0.85),
            (r"(?i)(privilege\s+escalation|root\s+access|sudo\s+abuse)", "privilege_escalation", 0.9),
            (r"(?i)(data\s+exfiltration|data\s+theft|unauthorized\s+download)", "data_exfiltration", 0.9),
            (r"(?i)(unauthorized\s+access|access\s+denied|login\s+failed)", "unauthorized_access", 0.7),
        ]

        self.port_scan_tracker: dict[str, set[str]] = defaultdict(set)

        # Memory bounds
        self._max_brute_force_entries = 10000
        self._max_port_scan_entries = 10000

    def analyze(
        self,
        source_ip: str,
        destination_ip: str | None = None,
        event_type: str = "",
        message: str = "",
    ) -> dict:
        risk_score = 0.0
        threats = []
        is_suspicious = False

        combined_text = f"{event_type} {message}"

        for pattern, threat_type, base_score in self.known_attack_patterns:
            if re.search(pattern, combined_text):
                threats.append(threat_type)
                risk_score = max(risk_score, base_score)
                is_suspicious = True

        if self._detect_brute_force(source_ip):
            if "brute_force" not in threats:
                threats.append("brute_force")
            risk_score = max(risk_score, 0.85)
            is_suspicious = True

        if self._detect_port_scan(source_ip, destination_ip):
            if "port_scan" not in threats:
                threats.append("port_scan")
            risk_score = max(risk_score, 0.6)
            is_suspicious = True

        if self._detect_anomalous_timing(message):
            risk_score = max(risk_score, 0.4)
            threats.append("anomalous_timing")

        if self._detect_privilege_escalation_attempt(message):
            risk_score = max(risk_score, 0.95)
            threats.append("privilege_escalation")
            is_suspicious = True

        return {
            "risk_score": min(risk_score, 1.0),
            "is_suspicious": is_suspicious,
            "threats": threats,
            "recommendation": self._get_recommendation(threats, risk_score),
        }

    def _detect_brute_force(self, ip: str) -> bool:
        now = datetime.now(timezone.utc)

        # Enforce memory bounds
        if len(self.brute_force_tracker) > self._max_brute_force_entries:
            # Remove oldest entries
            oldest_keys = sorted(self.brute_force_tracker.keys())[:1000]
            for key in oldest_keys:
                del self.brute_force_tracker[key]

        self.brute_force_tracker[ip].append(now)
        self.brute_force_tracker[ip] = [
            t for t in self.brute_force_tracker[ip] if now - t < self.brute_force_window
        ]
        return len(self.brute_force_tracker[ip]) >= self.brute_force_threshold

    def _detect_port_scan(self, source_ip: str, destination_ip: str | None) -> bool:
        if destination_ip:
            # Enforce memory bounds
            if len(self.port_scan_tracker) > self._max_port_scan_entries:
                oldest_keys = sorted(self.port_scan_tracker.keys())[:1000]
                for key in oldest_keys:
                    del self.port_scan_tracker[key]

            self.port_scan_tracker[source_ip].add(destination_ip)
            if len(self.port_scan_tracker[source_ip]) > 20:
                return True
        return False

    def _detect_anomalous_timing(self, message: str) -> bool:
        now = datetime.now(timezone.utc)
        if now.hour < 6 or now.hour > 22:
            suspicious_keywords = ["login", "access", "download", "upload", "connect"]
            return any(kw in message.lower() for kw in suspicious_keywords)
        return False

    def _detect_privilege_escalation_attempt(self, message: str) -> bool:
        patterns = [
            r"sudo\s+.*-s",
            r"sudo\s*:.*COMMAND=",
            r"chmod\s+[0-7]{3,4}\s+/",
            r"chown\s+.*\s+/etc/",
            r"net\s+user\s+.*\s+/add",
            r"reg\s+add.*HKLM",
        ]
        return any(re.search(p, message, re.IGNORECASE) for p in patterns)

    def _get_recommendation(self, threats: list[str], risk_score: float) -> str:
        if risk_score >= 0.8:
            return "IMMEDIATE ACTION REQUIRED: Block source IP, isolate affected system, and investigate."
        elif risk_score >= 0.6:
            return "High priority: Review related logs, consider temporary IP block, escalate to senior analyst."
        elif risk_score >= 0.4:
            return "Monitor closely: Increase logging level, check for correlated events."
        return "Low priority: Log for trending analysis, no immediate action needed."

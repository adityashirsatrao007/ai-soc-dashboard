"""Test threat detection engine."""

from app.ai_engine.threat_detector import ThreatDetector


def test_sql_injection_detection():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="185.220.101.34",
        event_type="login_attempt",
        message="SQL injection attempt: ' OR 1=1 --",
    )
    assert result["is_suspicious"] is True
    assert result["risk_score"] >= 0.8
    assert "sql_injection" in result["threats"]


def test_xss_detection():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="45.33.32.156",
        event_type="web_request",
        message="XSS payload detected: <script>alert('xss')</script>",
    )
    assert result["is_suspicious"] is True
    assert "xss_attack" in result["threats"]


def test_brute_force_detection():
    detector = ThreatDetector()
    ip = "198.51.100.42"
    for _ in range(15):
        detector.analyze(source_ip=ip, event_type="login_failure", message="Failed login attempt")
    result = detector.analyze(source_ip=ip, event_type="login_failure", message="Failed login attempt")
    assert "brute_force" in result["threats"]


def test_malware_detection():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="203.0.113.195",
        event_type="file_scan",
        message="Malware detected in file: suspicious.exe",
    )
    assert result["is_suspicious"] is True
    assert "malware" in result["threats"]


def test_clean_log():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="192.168.1.100",
        event_type="file_access",
        message="File accessed: /var/log/auth.log",
    )
    assert result["is_suspicious"] is False
    assert result["risk_score"] < 0.3


def test_privilege_escalation_detection():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="77.88.55.77",
        event_type="command",
        message="sudo: user=www-data : COMMAND=/bin/bash",
    )
    assert result["is_suspicious"] is True
    assert result["risk_score"] >= 0.9


def test_risk_score_cap():
    detector = ThreatDetector()
    result = detector.analyze(
        source_ip="185.220.101.34",
        event_type="intrusion",
        message="SQL injection: '; DROP TABLE users; -- <script>alert(1)</script>",
    )
    assert result["risk_score"] <= 1.0

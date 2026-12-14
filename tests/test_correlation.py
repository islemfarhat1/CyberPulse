import pytest
from app.correlation import prioritize


@pytest.mark.parametrize("cvss,exploited,expected", [
    (9.8, False, "CRITICAL"),
    (8.7, False, "HIGH"),
    (5.3, False, "MEDIUM"),
    (2.5, False, "LOW"),
    (5.3, True, "CRITICAL"),
    (None, False, "UNKNOWN"),
    (None, True, "CRITICAL"),
    (9.0, False, "CRITICAL"),
    (7.0, False, "HIGH"),
    (4.0, False, "MEDIUM"),
])
def test_prioritize(cvss, exploited, expected):
    assert prioritize(cvss, exploited) == expected
def test_correlate(monkeypatch):
    from app import correlation

    monkeypatch.setattr(
        correlation, "fetch_vulnerabilities",
        lambda limit: [{"cve_id": "CVE-2026-12345", "cvss": 5.5}]
    )

    monkeypatch.setattr(
        correlation, "fetch_news",
        lambda limit: [{"cves": ["CVE-2026-12345"]}]
    )

    monkeypatch.setattr(
        correlation, "fetch_kev",
        lambda: {
            "CVE-2026-12345": {"requiredAction": "Patch"}
        }
    )

    result = correlation.correlate(1)[0]

    assert result["known_exploited"] is True
    assert result["priority"] == "CRITICAL"
    assert len(result["related_news"]) == 1
    assert result["required_action"] == "Patch"
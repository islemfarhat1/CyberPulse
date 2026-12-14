from app.nvd import fetch_vulnerabilities
from app.rss import fetch_news
from app.kev import fetch_kev


def prioritize(cvss, exploited):
    if exploited or (cvss is not None and cvss >= 9):
        return "CRITICAL"
    if cvss is None:
        return "UNKNOWN"
    if cvss >= 7:
        return "HIGH"
    if cvss >= 4:
        return "MEDIUM"
    return "LOW"


def correlate(limit=20):
    vulnerabilities = fetch_vulnerabilities(limit)
    news = fetch_news(10)
    kev = fetch_kev()

    for vuln in vulnerabilities:
        cve_id = vuln["cve_id"]
        exploited = cve_id in kev

        vuln["known_exploited"] = exploited
        vuln["related_news"] = [
            article for article in news
            if cve_id in article["cves"]
        ]
        vuln["priority"] = prioritize(vuln["cvss"], exploited)
        vuln["required_action"] = kev.get(
            cve_id, {}
        ).get("requiredAction")

    return sorted(
        vulnerabilities,
        key=lambda v: (
            v["known_exploited"],
            v["cvss"] if v["cvss"] is not None else -1
        ),
        reverse=True
    )
import httpx
from datetime import datetime, timedelta, timezone

NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def fetch_vulnerabilities(limit=10):
    now = datetime.now(timezone.utc)

    params = {
        "resultsPerPage": limit,
        "pubStartDate": (now - timedelta(days=7)).isoformat(),
        "pubEndDate": now.isoformat()
    }

    response = httpx.get(NVD_URL, params=params, timeout=30)
    response.raise_for_status()

    results = []

    for item in response.json()["vulnerabilities"]:
        cve = item["cve"]
        metrics = cve.get("metrics", {})

        scores = (
            metrics.get("cvssMetricV40")
            or metrics.get("cvssMetricV31")
            or metrics.get("cvssMetricV30")
            or []
        )

        cvss = scores[0]["cvssData"] if scores else {}

        results.append({
            "cve_id": cve["id"],
            "description": next(
                (d["value"] for d in cve["descriptions"]
                 if d["lang"] == "en"), ""
            ),
            "cvss": cvss.get("baseScore"),
            "severity": cvss.get("baseSeverity", "UNKNOWN"),
            "published": cve["published"]
        })

    return results
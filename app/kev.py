import httpx

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def fetch_kev():
    response = httpx.get(KEV_URL, timeout=30)
    response.raise_for_status()
    return {v["cveID"]: v for v in response.json()["vulnerabilities"]}
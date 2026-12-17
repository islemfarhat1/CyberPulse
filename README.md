# CyberPulse

**Cyber Threat Intelligence API | DevSecOps & Kubernetes**

[![CI/CD](https://github.com/islemfarhat1/CyberPulse/actions/workflows/ci.yml/badge.svg)](https://github.com/islemfarhat1/CyberPulse/actions)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Kubernetes](https://img.shields.io/badge/Deployment-Kubernetes-326CE5)

CyberPulse centralizes vulnerability intelligence from **NVD, CISA KEV and cybersecurity RSS feeds** into a single REST API. It correlates CVEs with threat news and prioritizes vulnerabilities based on CVSS severity and known exploitation, helping security analysts identify urgent threats.

## Key features

- CVE aggregation, news enrichment and CISA remediation guidance.
- Rule-based threat prioritization: known exploited vulnerabilities or CVSS ≥ 9 are critical.
- Automated CI/CD with testing, security scanning and Kubernetes deployment validation.
- Containerized API with health probes, rolling updates and self-healing.
- Application observability through metrics, structured logs and distributed traces.

## Architecture

```mermaid
flowchart LR
    U[API client] --> S[Kubernetes Service]
    S --> A[FastAPI replicas]
    A --> C[CTI correlation engine]
    C --> N[NVD]
    C --> K[CISA KEV]
    C --> R[RSS feeds]
    P[Prometheus] -->|Scrape metrics| A
    G[Grafana] --> P
    A --> L[JSON logs and OpenTelemetry traces]
```

**Stack:** Python · FastAPI · Pytest · GitHub Actions · Docker · Kubernetes / Kind · Semgrep · OWASP ZAP · Prometheus · Grafana · OpenTelemetry

## Validated results

| Area | Result |
| --- | --- |
| Automated testing | 19 tests passed |
| CI/CD | Build, test, SAST, DAST and automated Kind deployment |
| Kubernetes | Two replicas; scaling, self-healing, rolling update and rollback demonstrated |
| Observability | Two healthy scrape targets, provisioned Grafana dashboard, correlated logs and traces |
| Security | Semgrep CI check passed; passive ZAP scan: 0 high, 0 medium, 2 low, 1 informational alerts |

**Pipeline:** Pytest → Semgrep → Docker build → Smoke test → ZAP → Kind deployment → Kubernetes smoke test → Docker Hub publication on `main`.

[CI/CD workflow](.github/workflows/ci.yml) · [Docker Hub](https://hub.docker.com/r/islem01/cyberpulse) · [ZAP HTML report](reports/dast/zap-initial-report.html) · [JSON report](reports/dast/zap-initial-report.json)

## Quick start

Clone the repository (internet access is required for CTI feeds):

```bash
git clone https://github.com/islemfarhat1/CyberPulse.git
cd CyberPulse
```

**Local — Python 3.14**

```bash
python -m venv venv
# Linux/macOS: source venv/bin/activate
# Windows PowerShell: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```

**Docker / Compose** (alternative to local execution):

```bash
docker compose up --build -d
```

Swagger UI: [local :8000/docs](http://localhost:8000/docs) or [Docker :8001/docs](http://localhost:8001/docs).

**Kubernetes** (requires a running local cluster and kubectl):

```bash
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/cyberpulse
kubectl port-forward service/cyberpulse 8006:80
```

For monitoring, run in another terminal:

```bash
kubectl apply -f k8s/monitoring/prometheus.yaml -f k8s/monitoring/grafana-dashboard.yaml -f k8s/monitoring/grafana.yaml
```

Use separate terminals for `kubectl port-forward service/prometheus 9090:9090` and `kubectl port-forward service/grafana 3000:3000`. Open the provisioned CyberPulse dashboard in Grafana and configure secure local administrator credentials.

## REST API

| GET endpoint | Purpose |
| --- | --- |
| `/health` | Application health |
| `/vulnerabilities?limit=10` | NVD vulnerabilities |
| `/news?limit=5` | Cybersecurity news |
| `/kev?limit=10` | Known exploited vulnerabilities |
| `/threats?limit=20` | Correlated and prioritized CVEs |
| `/metrics` | Prometheus metrics |

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/threats?limit=5"
python -m pytest -v
```

Use `curl.exe` on Windows PowerShell. Adjust the port for Docker or Kubernetes.

## Scope and limitations

Academic DevOps project with 146 non-blank, non-comment lines of core backend code, excluding observability modules. External feeds affect availability and latency. RSS enrichment does not change priority; absence from KEV does not prove absence of exploitation. DAST is passive and low-severity header findings remain open. CI deployment is ephemeral; the local single-node cluster and temporary monitoring storage are not production-grade. Traces use a console exporter.

## Author

**Islem Farhat** — Computer Engineering, ENICarthage  
[GitHub](https://github.com/islemfarhat1)

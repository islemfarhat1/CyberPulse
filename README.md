# CyberPulse

**Cyber Threat Intelligence aggregation API | DevSecOps & Kubernetes**

![CI/CD](https://github.com/islemfarhat1/CyberPulse/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Kubernetes](https://img.shields.io/badge/Deployment-Kubernetes-326CE5)

CyberPulse is a lightweight REST API that aggregates vulnerability intelligence, cybersecurity news and known exploited vulnerabilities. It correlates information by CVE identifier and prioritizes vulnerabilities using CVSS severity and CISA KEV membership.

Developed as an individual academic DevOps project, CyberPulse demonstrates the complete software delivery lifecycle: source control, automated testing, security scanning, containerization, Kubernetes deployment and application observability.

## Architecture

```mermaid
flowchart LR
    Client[API client] --> API[FastAPI]
    API --> Engine[Correlation and prioritization]
    Engine --> NVD[NVD CVE API]
    Engine --> RSS[Cybersecurity RSS feeds]
    Engine --> KEV[CISA KEV catalog]
    API --> Metrics[Prometheus metrics endpoint]
    Metrics --> Prom[Prometheus]
    Prom --> Grafana[Grafana dashboard]
    API --> Logs[Structured JSON logs]
    API --> Traces[OpenTelemetry console traces]
```

### Threat prioritization

| Priority | Rule |
| --- | --- |
| CRITICAL | Known exploited according to CISA KEV, or CVSS >= 9 |
| HIGH | CVSS >= 7 and below 9, not known exploited |
| MEDIUM | CVSS >= 4 and below 7, not known exploited |
| LOW | CVSS below 4, not known exploited |
| UNKNOWN | Missing CVSS and not known exploited |

The correlation engine associates news articles with matching CVE identifiers and includes CISA's required action when available. Results are sorted by known exploitation first, then descending CVSS score. News enrichment does not independently increase priority. KEV absence does not prove that a vulnerability is unexploited.

## Technology stack

| Area | Tools |
| --- | --- |
| Backend | Python, FastAPI, Uvicorn, HTTPX, Feedparser |
| Intelligence | NVD, CISA KEV, cybersecurity RSS feeds |
| Testing | Pytest |
| Version control and CI/CD | Git, GitHub, GitHub Actions |
| Security | Semgrep, OWASP ZAP |
| Containers | Docker, Docker Compose, Docker Hub |
| Orchestration | Kubernetes, Kind |
| Observability | Prometheus, Grafana, structured JSON logging, OpenTelemetry |

## Getting started

### Local execution

Prerequisites: Python 3.14, Git and internet access for external intelligence feeds.

```bash
git clone https://github.com/islemfarhat1/CyberPulse.git
cd CyberPulse
python -m venv venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source venv/bin/activate
```

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [Swagger UI](http://localhost:8000/docs), [health endpoint](http://localhost:8000/health) or [metrics](http://localhost:8000/metrics).

## REST API

| Method | Endpoint | Description | Limit (default / maximum) |
| --- | --- | --- | --- |
| GET | `/health` | Application health | — |
| GET | `/vulnerabilities` | NVD vulnerabilities | 10 / 50 |
| GET | `/news` | Cybersecurity news | 5 / 20 |
| GET | `/kev` | CISA known exploited vulnerabilities | 10 / 50 |
| GET | `/threats` | Correlated and prioritized vulnerabilities | 20 / 50 |
| GET | `/metrics` | Prometheus metrics | — |
| GET | `/docs` | Interactive API documentation | — |
| GET | `/openapi.json` | OpenAPI specification | — |

Examples (use `curl.exe` in Windows PowerShell):

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/vulnerabilities?limit=5"
curl "http://localhost:8000/news?limit=5"
curl "http://localhost:8000/kev?limit=5"
curl "http://localhost:8000/threats?limit=10"
```

Health response:

```json
{"status":"healthy"}
```

Invalid limits return HTTP 422. HTTPX errors propagated from external sources are converted into HTTP 502 responses. The health endpoint checks application responsiveness, not the availability of every external feed.

## Containerization

The Dockerfile uses a Python slim base image and runs the application as a non-root user.

```bash
docker build -t cyberpulse:1.0 .
docker run --rm -p 127.0.0.1:8001:8000 cyberpulse:1.0
```

Alternatively, use Docker Compose (instead of the preceding container if port 8001 is occupied):

```bash
docker compose up --build -d
docker compose ps
```

API: http://localhost:8001/docs

Published images: [Docker Hub — islem01/cyberpulse](https://hub.docker.com/r/islem01/cyberpulse).

## CI/CD pipeline

```mermaid
flowchart TD
    A[Push or pull request targeting main] --> B[Checkout and dependencies]
    B --> C[Pytest]
    C --> D[Semgrep SAST]
    D --> E[Docker build]
    E --> F[Container smoke test]
    F --> G[OWASP ZAP passive DAST]
    G --> H[Upload security reports]
    H --> I[Create temporary Kind cluster]
    I --> J[Load image and deploy to Kubernetes]
    J --> K[Kubernetes smoke test]
    K --> L{Push to main?}
    L -->|Yes| M[Publish latest and commit SHA tags to Docker Hub]
    L -->|No| N[Finish PR validation]
```

The workflow is defined in [ci.yml](.github/workflows/ci.yml). Docker Hub credentials are supplied through GitHub Actions secrets (`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`). ZAP warnings are reported without blocking the pipeline; other non-zero scanner exit codes fail the scan step. Semgrep findings under the configured rules block the pipeline.

The automated Kubernetes deployment validates the newly built image in an ephemeral CI cluster. It is not a persistent production deployment.

## Kubernetes deployment

Prerequisites: a running Kubernetes cluster (Docker Desktop with Kind or an equivalent local cluster) and `kubectl` configured for that cluster.

```bash
kubectl config current-context
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/cyberpulse
kubectl get pods -l app=cyberpulse
kubectl get service cyberpulse
kubectl port-forward service/cyberpulse 8006:80
```

Keep port-forwarding running in a separate terminal. Access http://localhost:8006/docs.

```mermaid
flowchart TD
    U[Local client] -->|Port-forward 8006| S[ClusterIP Service port 80]
    S --> P1[CyberPulse Pod port 8000]
    S --> P2[CyberPulse Pod port 8000]
    D[Deployment and ReplicaSet] -. manages .-> P1
    D -. manages .-> P2
    P[Prometheus] -->|Scrape metrics| P1
    P -->|Scrape metrics| P2
    G[Grafana] -->|PromQL queries| P
```

The Deployment defines two replicas, readiness and liveness probes, CPU and memory requests/limits, and a rolling update strategy with `maxSurge: 1` and `maxUnavailable: 0`. The ClusterIP Service provides a stable internal endpoint.

Demonstrated operations include manual scaling from two to three replicas, automatic replacement of a deleted pod, rolling update and rollback. Example commands for a disposable demonstration cluster:

```bash
kubectl scale deployment cyberpulse --replicas=3
kubectl rollout status deployment/cyberpulse
kubectl rollout history deployment/cyberpulse
# Restore the declared replica count and image configuration
kubectl apply -f k8s/deployment.yaml
```

A single-node local cluster does not provide node-level high availability. Port-forwarding alone is not a load-balancing test.

## Observability

### Metrics and dashboard

Deploy the monitoring manifests explicitly (the directory also contains a standalone dashboard JSON file):

```bash
kubectl apply -f k8s/monitoring/prometheus.yaml -f k8s/monitoring/grafana-dashboard.yaml -f k8s/monitoring/grafana.yaml
kubectl rollout status deployment/prometheus
kubectl rollout status deployment/grafana
```

In separate terminals:

```bash
kubectl port-forward service/prometheus 9090:9090
kubectl port-forward service/grafana 3000:3000
```

- Prometheus: http://localhost:9090 — inspect **Status > Targets**.
- Grafana: http://localhost:3000 — open the provisioned CyberPulse dashboard in the CyberPulse folder. Configure or change the local administrator credentials before use.

Prometheus discovers CyberPulse pods and scrapes each replica individually. Its namespace-scoped RBAC grants pod discovery access without granting secret access or pod deletion privileges. Grafana's datasource and dashboard are provisioned through Kubernetes ConfigMaps.

Example PromQL queries:

```promql
sum(up{job="cyberpulse"})
```

```promql
sum(rate(http_requests_total{job="cyberpulse"}[5m]))
```

```promql
sum(rate(http_request_duration_highr_seconds_sum{job="cyberpulse"}[5m])) / sum(rate(http_request_duration_highr_seconds_count{job="cyberpulse"}[5m]))
```

The dashboard includes target availability, request volume and rate, average and P95 response time, server error rate, status distribution, requests by endpoint and per-pod scrape status. Health and metrics endpoints are excluded from application request instrumentation.

### Structured logging and tracing

Request logs include timestamps, request identifiers, HTTP methods, paths, status codes, durations and trace identifiers. The API returns an `X-Request-ID` header for request correlation.

OpenTelemetry instruments FastAPI and HTTPX, producing server and outbound HTTP client spans through a console exporter. Trace identifiers connect request logs with traces.

```bash
kubectl logs -l app=cyberpulse --all-containers=true --tail=100
```

Validated evidence includes two healthy Prometheus targets, dashboard updates after valid and invalid requests, and correlated logs and traces. Monitoring storage is ephemeral; traces are not sent to a centralized tracing backend.

## Security

### Static application security testing (SAST)

Semgrep runs automatically in CI using Python and security-audit rules.

```bash
pip install semgrep
semgrep scan --config p/python --config p/security-audit --error app/
```

### Dynamic application security testing (DAST)

OWASP ZAP performs a passive API scan using the OpenAPI specification of the running application. CI publishes HTML and JSON reports as workflow artifacts.

Initial local scan results:

| Severity | Alerts |
| --- | ---: |
| High | 0 |
| Medium | 0 |
| Low | 2 |
| Informational | 1 |

Low alerts concerned missing or invalid Cross-Origin-Resource-Policy and missing X-Content-Type-Options headers. The informational alert concerned cacheable content. These findings are documented, not claimed to be remediated.

Reports: [HTML](reports/dast/zap-initial-report.html) · [JSON](reports/dast/zap-initial-report.json).

A passive scan with no high or medium alerts does not establish that the application is vulnerability-free. Active testing, authentication and production hardening are outside the current demonstration scope.

## Automated tests

```bash
python -m pytest -v
```

**Validated result: 19 passing tests.** Tests cover API behavior, input validation, correlation and prioritization, metrics exposure and request identifiers.

## Repository structure

```text
CyberPulse/
├── .github/workflows/ci.yml
├── app/
│   ├── main.py
│   ├── nvd.py
│   ├── rss.py
│   ├── kev.py
│   ├── correlation.py
│   ├── observability.py
│   └── tracing.py
├── tests/
│   ├── test_api.py
│   ├── test_correlation.py
│   └── test_observability.py
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── monitoring/
│       ├── prometheus.yaml
│       ├── grafana.yaml
│       ├── grafana-dashboard.yaml
│       └── cyberpulse-dashboard.json
├── reports/dast/
│   ├── zap-initial-report.html
│   └── zap-initial-report.json
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── README.md
```

## Project management

Development was organized using GitHub Issues, feature branches and dedicated Pull Requests, with automated validation before merging. See the [issues](https://github.com/islemfarhat1/CyberPulse/issues), [pull requests](https://github.com/islemfarhat1/CyberPulse/pulls?q=is%3Apr) and [workflow runs](https://github.com/islemfarhat1/CyberPulse/actions).

The core business API contains 146 non-blank, non-comment lines by the project's PowerShell counting method, excluding dedicated observability and tracing modules.

## Limitations

- External CTI feeds introduce latency, availability constraints and potentially incomplete or rejected CVE records.
- Prioritization is deterministic and does not incorporate asset-specific business risk.
- The API has no persistent CTI database or production authentication layer.
- Local Kubernetes validation uses a single node; CI deployment is temporary.
- Prometheus and Grafana use ephemeral storage; traces use a console exporter.
- DAST is passive and the documented low and informational findings remain open.

## Author

**Islem Farhat** — Computer Engineering student, ENICarthage.

Academic DevOps project focused on Cyber Threat Intelligence, secure software delivery and cloud-native observability.

[GitHub profile](https://github.com/islemfarhat1)

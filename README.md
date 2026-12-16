# DevSecOps CI/CD Pipeline

![CI Pipeline](https://github.com/Cacoli/devsecops-pipeline/actions/workflows/pipeline.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Docker](https://img.shields.io/badge/Docker-containerized-2496ED?logo=docker)
![Security](https://img.shields.io/badge/Security-DevSecOps-red?logo=shield)

A fully automated DevSecOps pipeline that integrates security scanning at every stage of the software delivery lifecycle. Every `git push` or pull request to `main` triggers a sequence of automated security gates — catching vulnerabilities, secrets, and misconfigurations before they reach production.

---

## Pipeline Overview
| Stage | Tool | What it catches |
|---|---|---|
| Unit Tests | pytest | Functional regressions & input validation bugs |
| Container Scan | Trivy | CVEs in Docker image & dependencies |
| Secret Scan | Gitleaks | Hardcoded API keys, passwords, tokens across full Git history |
| Static Analysis | Semgrep | Insecure code patterns, OWASP Top 10 |
| Dynamic Analysis | OWASP ZAP | Runtime vulnerabilities against the containerized app |
| Alerting | Discord Webhook | Real-time pass/fail status & run link per commit |

---

## Tech Stack

- **App:** Python + Flask + Gunicorn (REST API)
- **Containerization:** Docker (non-root user, healthcheck)
- **CI/CD:** GitHub Actions
- **SAST:** Semgrep (`p/python`, `p/owasp-top-ten`)
- **DAST:** OWASP ZAP (baseline scan)
- **Container Scanning:** Trivy
- **Secret Scanning:** Gitleaks
- **Alerting:** Discord Webhook

---

## How It Works

### 1. Unit Tests
`pytest` runs against the Flask API to confirm functional correctness, security headers, and invalid-payload handling before any security scanning begins.

### 2. Docker Build
The application is packaged into a hardened non-root Docker container running Gunicorn — the same artifact scanned by Trivy and tested by OWASP ZAP.

### 3. Trivy — Container Scanning
Trivy scans the built Docker image for known CVEs in the base image and installed packages. The pipeline fails on any `CRITICAL` or `HIGH` severity finding.

### 4. Gitleaks — Secret Detection
With full Git history checked out (`fetch-depth: 0`), Gitleaks scans commits for accidentally committed credentials before they become a breach.

### 5. Semgrep — Static Analysis
Semgrep analyzes source code without executing it, flagging insecure patterns against the `p/python` and `p/owasp-top-ten` rulesets.

### 6. OWASP ZAP — Dynamic Analysis
ZAP runs against the containerized Gunicorn app on `http://localhost:5000` and enforces baseline runtime security checks (`fail_action: true`).

### 7. Discord Webhook Alert
After every pipeline run, a Discord alert reports the actual `job.status`, short commit SHA, and GitHub Actions run URL (and skips gracefully if `DISCORD_WEBHOOK_URL` is unset).

---

## Getting Started

### Prerequisites
- Python 3.11+
- Docker
- Git

### Run Locally

```bash
git clone https://github.com/Cacoli/devsecops-pipeline.git
cd devsecops-pipeline
pip install -r requirements-dev.txt
pytest -v
python app.py
```

The API will be available at `http://localhost:5000`.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service status metadata |
| GET | `/health` | Health check |
| GET | `/users` | Returns list of users |
| POST | `/login` | Accepts `{"username": "..."}` |

---

## Secrets Configuration

Add the following to your GitHub repository secrets (`Settings → Secrets → Actions`):

| Secret | Description |
|---|---|
| `DISCORD_WEBHOOK_URL` | Optional Discord webhook URL for pipeline alerts |

---

## Security Design Decisions

- **Trivy ignores** are tracked in [.trivyignore](.trivyignore) with documented justifications
- **Gitleaks historical test ignores** are tracked in [.gitleaksignore](.gitleaksignore) for the initial dummy test commits (`f382449`, `911ccc4`)
- **HTTP security headers** (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-*`, `Cache-Control`) are enforced by the Flask app itself
- **ZAP baseline rules** in [.zap/rules.tsv](.zap/rules.tsv) ignore only HSTS (since CI scans plain HTTP locally) and Unix timestamp informational noise while failing on real findings

---

## Project Structure

```text
devsecops-pipeline/
├── app.py                     # Flask API with security headers & input validation
├── test_app.py                # pytest test suite
├── Dockerfile                 # Hardened non-root Gunicorn container
├── requirements.txt           # Production runtime dependencies
├── requirements-dev.txt       # Development & test dependencies
├── .dockerignore              # Excludes secrets, git, tests, and dev files from image
├── .trivyignore               # Documented Trivy CVE suppressions
├── .gitleaksignore            # Documented historical dummy-secret suppressions
├── .zap/
│   └── rules.tsv              # OWASP ZAP baseline rule thresholds
└── .github/
    └── workflows/
        └── pipeline.yml       # GitHub Actions DevSecOps pipeline
```

# InfraPulse — AWS VPC Architecture & Jenkins CI/CD Automation

A **FastAPI** application deployed behind an **Nginx reverse proxy** on **Ubuntu EC2** inside a custom **AWS VPC** (public and private subnets), backed by **Amazon RDS MySQL** in private subnets and automated end-to-end via **GitHub Webhooks + Jenkins CI/CD**.

## Architecture

```text
Developer Push (GitHub)
        │  Webhook (POST /github-webhook/)
        ▼
Jenkins CI/CD Server
  ├─ 1. Checkout Repo
  ├─ 2. Python venv + pytest Unit/API Tests
  ├─ 3. SSH/rsync Deploy to Ubuntu EC2
  └─ 4. Nginx & systemd Reload + /health Check
        │
        ▼
AWS VPC (10.0.0.0/16)
  ├─ Public Subnet (10.0.1.0/24)  ──▶ Ubuntu EC2 (Nginx :80 -> Uvicorn/FastAPI :8000)
  └─ Private Subnets (10.0.10.0/24, 10.0.20.0/24) ──▶ Amazon RDS MySQL (:3306)
```

## Tech Stack
- **Cloud & Networking:** AWS VPC, Public/Private Subnets, Internet Gateway, Route Tables, Security Groups, Amazon EC2 (Ubuntu 24.04), Amazon RDS (MySQL 8.0)
- **CI/CD & IaC:** Jenkins Declarative Pipeline (`Jenkinsfile`), GitHub Webhooks, Terraform, AWS CLI
- **Application & Proxy:** Python 3, FastAPI, SQLAlchemy, PyMySQL, Nginx Reverse Proxy, `systemd`

## Local Development & Testing

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
pytest -v app/tests/
uvicorn app.main:app --reload
```

## AWS Deployment Steps

1. **Provision VPC & RDS MySQL:** Use `infra/terraform/` (`terraform init && terraform apply`) or `infra/vpc-setup.sh`.
2. **Bootstrap Ubuntu EC2:** Launch an Ubuntu EC2 instance in the public subnet with `app_sg` and run `infra/ec2-bootstrap.sh`.
3. **Configure Environment:** Create `/etc/infrapulse/.env` from `.env.example` using your RDS endpoint and credentials.
4. **Configure Jenkins:** Add `infrapulse-ec2-host` (Secret Text) and `infrapulse-ec2-ssh-key` (SSH Private Key) credentials in Jenkins, point a Pipeline job to `Jenkinsfile`, and enable the GitHub Webhook trigger.

## API Endpoints

- `GET /health` — Verifies application and RDS MySQL connectivity.
- `POST /api/v1/deployments` — Records a new service deployment (`service_name`, `version`, `environment`, `status`, `commit_sha`).
- `GET /api/v1/deployments` — Lists recent deployment records.

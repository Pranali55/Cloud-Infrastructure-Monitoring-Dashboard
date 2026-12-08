# Cloud Infrastructure Monitoring Dashboard

A Python + FastAPI dashboard for read-only AWS infrastructure visibility. It displays EC2 inventory, S3 bucket names, CloudWatch alarm states and summary metrics. It includes a safe demo mode so the application can be explored without AWS credentials.

## Features

- Demo mode enabled by default; no AWS calls or credentials required
- Optional live AWS mode using Boto3
- EC2 instance inventory: name, ID, type, state and launch time
- S3 bucket inventory: names and creation dates (does not read bucket contents)
- CloudWatch metric alarm states and reasons
- Account identity and selected AWS region
- Summary cards and instance-state chart
- Refresh button, responsive dashboard and warning messages
- FastAPI JSON endpoint, Swagger docs and pytest checks
- Docker support

## Technology

Python 3.11+, FastAPI, Boto3, AWS STS/EC2/S3/CloudWatch APIs, HTML, CSS, JavaScript, Chart.js, Pytest.

## Windows setup

### 1. Requirements
Install Python 3.11+ and optionally Docker Desktop. AWS access is optional for demo mode.

### 2. Create environment

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure

```powershell
Copy-Item .env.example .env
```

The default `DEMO_MODE=true` uses sample data. Run the application without configuring AWS credentials to test the UI.

### 4. Run

```powershell
uvicorn app.main:app --reload
```

Open:
- Dashboard: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs
- JSON data: http://127.0.0.1:8000/api/dashboard
- Health: http://127.0.0.1:8000/health

## Connect to a real AWS account (optional)

1. Create or select an IAM role/user for read-only monitoring.
2. Prefer AWS IAM Identity Center / SSO or an instance/task role over long-lived access keys.
3. Configure credentials using the AWS CLI or your normal AWS credential provider chain.
4. Set `DEMO_MODE=false` and set `AWS_REGION` in `.env`.
5. If using a named AWS CLI profile, set `AWS_PROFILE=your-profile-name`. The app uses the profile when explicit access-key fields are not set.

Install and configure AWS CLI separately, then authenticate:

```powershell
aws configure sso
aws sso login --profile your-profile-name
```

For profile-based operation, update `.env`:

```dotenv
AWS_REGION=ap-south-1
AWS_PROFILE=your-profile-name
DEMO_MODE=false
```

The IAM principal needs read-only access for the operations used by this project: `sts:GetCallerIdentity`, `ec2:DescribeInstances`, `s3:ListAllMyBuckets`, and `cloudwatch:DescribeAlarms`. Use a narrowly scoped policy and review organizational guardrails. Do not use administrator permissions for this dashboard.

If using environment credentials instead, set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` securely in your local environment or `.env` for local testing only. Never commit `.env`, publish credentials, or paste secrets into chat. Temporary credentials may also require `AWS_SESSION_TOKEN`.

## Tests

```powershell
pytest -v
```

Tests exercise health and demo dashboard responses without requiring AWS credentials. Live AWS integration has not been tested as part of this starter package.

## Docker

```powershell
docker compose up --build
```

Open http://127.0.0.1:8000. The compose configuration starts in demo mode.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/dashboard` | EC2, S3, CloudWatch and summary data |


> AWS infrastructure monitoring dashboard built with Python, FastAPI and Boto3. Provides EC2 inventory, S3 bucket visibility, CloudWatch alarm monitoring, demo mode and read-only AWS integration.


## Security and scope

This is a portfolio monitoring starter, not a complete observability platform. It does not collect EC2 CPU, memory or disk time-series metrics, inspect S3 object contents, change infrastructure, or trigger remediation. Add CloudWatch metric queries, pagination/caching, authentication, audit logging, and operational alerting before using it beyond a personal demo. Keep IAM permissions read-only and protect all credentials.

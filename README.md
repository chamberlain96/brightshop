# BrightShop

# BrightShop — Real-World DevOps Project

BrightShop is an end-to-end DevOps learning project
built around a simple e-commerce and inventory
management application.

## Current Features

- Product catalogue and inventory management
- Shopping cart
- Order creation and management
- Persistent PostgreSQL database
- Database transactions and inventory validation
- Application liveness and readiness checks
- Automated application and database integration tests
- Least-privilege database access

## Current Architecture

Browser → Flask → Psycopg → PostgreSQL

## Current Technology Stack

- Python 3
- Flask
- HTML, CSS and JavaScript
- PostgreSQL
- Psycopg
- Pytest
- Linux / WSL Ubuntu
- Git and GitHub

## Local Setup

Create and activate the Python virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Database Setup

Install and start PostgreSQL.

```bash
sudo apt install postgresql postgresql-client
sudo service postgresql start
```

Create the following databases:

- brightshop — development database
- brightshop_test — integration testing database

Create the brightshop_app database user and configure
appropriate database permissions.

Initialize each database using:

- db/schema.sql
- db/seed.sql

## Environment Variables

```bash
export DB_HOST=127.0.0.1
export DB_PORT=5432
export DB_NAME=brightshop
export DB_USER=brightshop_app

read -rsp "Database password: " DB_PASSWORD
export DB_PASSWORD
echo
```

Never commit database passwords or other secrets
to the GitHub repository.

## Run the Application

```bash
python3 app/app.py
```

Access the application at:

http://localhost:5000

## Application Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | / | Storefront |
| GET | /health | Liveness check |
| GET | /ready | Database readiness check |
| GET | /products | Product catalogue |
| GET | /orders | Retrieve orders |
| POST | /orders | Create an order |

## Automated Testing

Ensure the brightshop_test database is initialized
and the database environment variables are configured.

```bash
python3 -m pytest -v
```

The test suite contains 13 tests covering application
health, database connectivity, order creation,
inventory validation and transaction rollback.

Tests use a separate database to protect development data.

## Security Practices

- Environment-based configuration
- Least-privilege database access
- Parameterized SQL queries
- Input validation
- Gitignore protection for sensitive files
- Isolated testing environment

## Development Workflow

Changes are developed on feature branches, tested
and reviewed through pull requests before merging
into the main branch.

## Planned DevOps Implementation

- Docker and Docker Compose
- Trivy, Gitleaks and Checkov
- Terraform and Ansible
- Amazon RDS and ECR
- GitHub Actions and Jenkins
- AWS EC2, ECS and EKS
- Kubernetes, Helm and HPA
- Microservices
- CloudWatch, Prometheus and Grafana
- Backup and disaster recovery
- Infrastructure drift detection
- Azure IAM and optional AKS

## Project Status

Phase 3 — PostgreSQL integration and testing.

Next milestone: Docker containerization.
## Docker Containerization

BrightShop uses a multi-stage Dockerfile to separate
production and testing environments.

The application runs using Gunicorn as a non-root user.

### Start Application

```bash
docker compose up -d --build
```

Application URL: http://localhost:5001

### Container Architecture

- BrightShop application container
- PostgreSQL database container
- Docker bridge network
- Persistent database volume
- Container health checks
- Environment-based configuration

### Automated Container Testing

```bash
export BRIGHTSHOP_TEST_PASSWORD="$(openssl rand -hex 24)"
export BRIGHTSHOP_TEST_ADMIN_PASSWORD="$(openssl rand -hex 24)"

docker compose -p brightshop-tests \
  -f compose.test.yaml \
  up --build --exit-code-from tests
```

Testing uses an isolated temporary PostgreSQL database.

### Security Practices

- Non-root containers
- Separate production and testing dependencies
- Database port not published to the host
- Least-privilege database access
- Environment variables for credentials

### Project Status

Phase 4 — Docker and Docker Compose.
Next milestone: DevSecOps security scanning.
## DevSecOps

BrightShop implements automated code quality,
application testing and security verification.

### Security Tools

- Ruff: Python linting and formatting
- Bandit: Static application security testing
- Pip-audit: Python dependency vulnerability scanning
- Gitleaks: Secret detection
- Trivy: Container vulnerability scanning
- Pytest: Application integration testing

### Automated Verification

Install the security tools:

```bash
python3 -m venv .venv-security
.venv-security/bin/python3 -m pip install \
  -r requirements-security.txt
```

Review and stage changes, then run:

```bash
./scripts/verify.sh
```

### Vulnerability Remediation

Initial scan: 73 high and critical findings.
After base image updates and runtime optimization:
53 high findings, zero critical findings and
zero Python findings.

Remaining unresolved Debian vulnerabilities require
ongoing monitoring and risk assessment.
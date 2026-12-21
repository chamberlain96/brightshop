# BrightShop

BrightShop is a real-world DevOps learning project
built around a simple e-commerce and inventory
management application.

## Current Features

- Product catalogue
- Shopping cart
- Order management
- Inventory validation
- Health check endpoint
- Automated application testing

## Current Technology Stack

- Python 3
- Flask
- HTML, CSS and JavaScript
- Pytest
- Git and GitHub

## Local Setup

python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

## Run Application

python3 app/app.py

## Run Automated Tests

python3 -m pytest -v

## Application Endpoints

- GET / - Storefront
- GET /health - Application health
- GET /products - Product catalogue
- GET /orders - Retrieve orders
- POST /orders - Create an order

## Planned DevOps Implementation

- PostgreSQL and Amazon RDS
- Docker and Docker Compose
- Terraform and Ansible
- GitHub Actions and Jenkins
- AWS EC2, ECS and EKS
- Helm and Kubernetes autoscaling
- DevSecOps security scanning
- Monitoring and incident response
- Backup and disaster recovery
- Azure IAM and AKS

## Project Status

Local development stage. Data is currently stored
in memory.
## Development Workflow

Changes are developed on feature branches, tested,
reviewed through pull requests, and merged into main.
# StockPilot — Smart Inventory Management System

A starter inventory web application for a DevOps project.

## Features
- Dashboard with product count, total units, low-stock count, and inventory value
- Product CRUD (create, read, update, delete)
- Automatic low-stock status based on each product's minimum stock
- Search by product name, SKU, or category
- JSON API at `/api/products`
- Health endpoint at `/health`
- PostgreSQL for Docker Compose; SQLite for running locally without configuration

## Run locally
```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000

## Run with Docker Compose
```bash
docker compose up --build -d
docker compose ps
```
Open http://localhost:5000

Useful checks:
```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/products
docker compose logs -f web
```

Stop:
```bash
docker compose down
```
Keep database data:
```bash
docker compose down
```
Delete database data too (destructive):
```bash
docker compose down -v
```

## Environment variables
- `DATABASE_URL`: SQLAlchemy database URL
- `SECRET_KEY`: Flask session secret
- `PORT`: application port (default 5000)

## DevOps notes
- The app listens on `0.0.0.0:5000`.
- `/health` is suitable for a container/Kubernetes liveness or readiness probe.
- `/api/products` provides JSON data for basic integration tests.
- This is a learning/demo app, not production-hardened. Before public deployment, use secrets management, HTTPS, authentication/authorization, backups, migrations, and stricter input validation.

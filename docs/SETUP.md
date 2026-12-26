# Evergreen Nursery ERP Foundation Setup

## Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Node.js 20+
- npm

## PostgreSQL

Create a database and user, or start the supplied development database:

```sh
docker compose up -d postgres
```

Defaults are `evergreen_nursery`, `evergreen`, and `evergreen`.

## Backend

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 manage.py migrate
python3 manage.py create_foundation_admin
python3 manage.py runserver
```

Set `DJANGO_SUPERUSER_PASSWORD` in `backend/.env` before creating the administrator.

API documentation:

- Schema: `http://localhost:8000/api/schema/`
- Swagger: `http://localhost:8000/api/docs/`

## Frontend

```sh
cd frontend
npm install
npm run dev
```

The development server is configured to proxy `/api` to Django.

## Tests

Backend foundation:

```sh
cd backend
DJANGO_SETTINGS_MODULE=config.test_settings python3 manage.py test
```

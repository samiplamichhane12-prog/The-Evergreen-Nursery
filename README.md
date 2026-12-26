# Evergreen Nursery ERP

Foundation repository for **The Evergreen Nursery**.

See [docs/SETUP.md](docs/SETUP.md) for backend, PostgreSQL, administrator, and frontend setup.

The foundation includes the requested modular Django app structure, custom
user model, DRF/OpenAPI configuration, React/Vite/Tailwind shell, reusable UI
components, and local PostgreSQL Compose configuration. Business-module
implementation is intentionally outside this foundation phase.

Foundation scaffold for a nursery management ERP.

## Technology

- React + TypeScript + Tailwind CSS
- Django + Django REST Framework
- PostgreSQL
- Recharts
- OpenAPI via drf-spectacular

## Backend setup

1. Create PostgreSQL database and user.
2. Create `backend/.env` (see `backend/.env.example`).
3. Install dependencies:

   `python3 -m pip install -r backend/requirements.txt`

4. Run migrations:

   `cd backend && python3 manage.py migrate`

5. Start the API:

   `python3 manage.py runserver`

The API uses session authentication. OpenAPI schema and Swagger are available at
`/api/schema/` and `/api/docs/` when Django is running.

## Frontend setup

The frontend requires Node.js 20+:

1. `cd frontend`
2. `npm install`
3. `npm run dev`

Node.js is not installed in the current development environment, so frontend
validation could not be executed here.

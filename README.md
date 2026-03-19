# TeamBoard

Production-ready full-stack project with Django REST API + Next.js frontend.

## Stack

- Backend: Django 5, DRF, PostgreSQL, Redis, Celery, JWT, role-based permissions
- Frontend: Next.js 14 App Router, TypeScript, Tailwind CSS, Axios
- Infra: Docker + Docker Compose

## Architecture

- `backend/`
  - `config/` Django settings, URL routing, Celery bootstrapping
  - `apps/accounts/` custom user model + registration endpoint
  - `apps/workspaces/` workspace/board/column/task/comment domain
- `frontend/`
  - `src/app/` App Router pages (`login`, `register`, `dashboard`, board details)
  - `src/lib/` Axios API client + auth token storage
  - `src/components/` shared UI components
- `docker-compose.yml` orchestrates Postgres, Redis, backend, Celery, and frontend

## Features Delivered

- JWT auth (`register`, `login`, `refresh`)
- Role model: `Owner`, `Admin`, `Member`
- Core models: `Workspace`, `Board`, `Column`, `Task`, `Comment`
- Indexed task fields for filtering/ordering performance
- DRF pagination, filtering, search, ordering
- Redis cache + Celery queue for async task-assignment email notifications
- Environment variables with `python-decouple`
- Logging configuration for structured console logs
- Frontend auth flow, protected dashboard, create workspace/board
- Board page with basic drag-and-drop and optimistic UI task updates
- Workspace invites with role assignment and acceptance flow
- Labels for task categorization
- Activity log feed for auditability
- Health/readiness endpoints (`/health`, `/ready`)
- Request ID middleware + structured logs
- API throttling for auth and general traffic
- CI pipeline for backend/frontend checks
- Backend automated API tests (pytest)

## Environment Setup

### 1. Backend env

Command:

```bash
cp backend/.env.example backend/.env
```

What it does:
- Creates a working backend environment file from the template.

### 2. Frontend env

Command:

```bash
cp frontend/.env.example frontend/.env
```

What it does:
- Sets the frontend API base URL configuration file.

## Run with Docker (recommended)

### 1. Build and start services

Command:

```bash
docker compose up --build
```

What it does:
- Builds backend/frontend images.
- Starts Postgres, Redis, Django API, Celery worker, Celery Beat scheduler, and Next.js app.

### 2. Access apps

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api`
- Django admin: `http://localhost:8000/admin`

## Local Development (without Docker)

### Backend

1. Create virtual environment and install dependencies:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run migrations and start API:

```bash
python manage.py makemigrations accounts workspaces
python manage.py migrate
python manage.py runserver
```

3. Start Celery worker in a new terminal:

```bash
cd backend
source .venv/bin/activate
celery -A config worker -l info
```

### Frontend

1. Install dependencies and run dev server:

```bash
cd frontend
npm install
npm run dev
```

## API Notes

- Base URL: `/api`
- Auth:
  - `POST /api/auth/register/`
  - `POST /api/auth/login/`
  - `POST /api/auth/refresh/`
  - Same routes available under `/api/v1/auth/*`

## Frontend Routes

- `GET /register` (also available as `GET /auth/register`)
- `GET /login` (also available as `GET /auth/login`)
- `POST /auth/register` proxies to backend `POST /api/auth/register/`
- `POST /auth/login` proxies to backend `POST /api/auth/login/`

## Frontend API Proxy

- Frontend API calls use same-origin `http://localhost:3000/api/*`.
- Next.js route handler forwards those requests to Django (`BACKEND_API_URL` or `NEXT_PUBLIC_API_URL`).
- This avoids frontend 404s like `POST /workspaces` when a browser env variable is missing.

## Main Resources

- `/api/workspaces/`
- `/api/boards/`
- `/api/columns/`
- `/api/tasks/`
- `/api/comments/`
- `/api/labels/`
- `/api/invites/`
- `/api/activity-logs/`

## Health Endpoints

- `GET /health/` basic process liveness
- `GET /ready/` dependency readiness (database + cache)

## Filtering, Ordering, Pagination

- Pagination is enabled globally (`PAGE_SIZE` from env).
- Task filters: `board`, `column`, `assignee`, `priority`, `due_date`
- Task search: `title`, `description`
- Task ordering: `created_at`, `updated_at`, `due_date`, `priority`, `position`

Examples:

- `/api/tasks/?board=1&priority=high&ordering=due_date`
- `/api/tasks/?search=bug&ordering=-created_at&page=2`

## Permission Rules

- Owner:
  - Full control of workspace (including update/delete workspace)
- Admin:
  - Manage boards and columns inside the workspace
- Member:
  - View workspace data and manage tasks/comments where they are a workspace member

## Testing

Command:

```bash
cd backend
pytest
```

What it does:
- Runs backend API tests for auth, role permissions, invite acceptance, and activity log creation.

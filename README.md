# Employee Backend (Django + DRF)

A time-boxed prototype that generates synthetic employee data, stores it in PostgreSQL, exposes REST APIs with authentication, rate limiting, Swagger docs, and serves a simple Plotly visualization.

## Features
- JWT authentication (`/api/v1/auth/token/`)
- Employee, Department, Salary, Attendance, Performance models
- Filtering, ordering, and pagination with DRF + django-filter
- Throttling (rate limiting) via DRF settings
- Swagger UI at `/swagger/` and Redoc at `/redoc/`
- Analytics summary JSON at `/api/v1/analytics/summary/`
- Server-rendered Plotly chart at `/api/v1/analytics/charts/`
- CSV export endpoint `/api/v1/employees/export/csv/`
- Health check `/health/`
- Seed data via management command `seed_employees`

## Quickstart

### 1) Prerequisites
- Python 3.10+
- PostgreSQL 13+
- (Optional) Redis if you plan to use Celery later

### 2) Setup
```bash
# Create and activate venv (Windows PowerShell)
python -m venv venv
./venv/Scripts/Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3) Environment
Copy `.env` and adjust values as needed:
```
DEBUG=True
SECRET_KEY=django-insecure-your-secret-key-here-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DB_NAME=employee_db
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432
JWT_SECRET_KEY=your-jwt-secret-key-here
```

Create the database in Postgres:
```sql
CREATE DATABASE employee_db;
```

### 4) Migrate and create superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5) Seed sample data
```bash
# Creates departments, 5 employees, 30 days of attendance, and 2 reviews/employee
python manage.py seed_employees --employees 5 --attendance-days 30 --per-employee-reviews 2
```

### 6) Run server
```bash
python manage.py runserver
```

Open:
- Swagger UI: http://127.0.0.1:8000/swagger/
- JWT token obtain: http://127.0.0.1:8000/api/v1/auth/token/
- Employees API: http://127.0.0.1:8000/api/v1/employees/
- Analytics summary: http://127.0.0.1:8000/api/v1/analytics/summary/
- Analytics chart page: http://127.0.0.1:8000/api/v1/analytics/charts/

## API Examples
- Get token
```http
POST /api/v1/auth/token/
{
  "username": "admin",
  "password": "<pwd>"
}
```

- List employees (with pagination)
```http
GET /api/v1/employees/?page=1&page_size=20&search=EMP
Authorization: Bearer <access>
```

- Filter employees
```http
GET /api/v1/employees/?department=1&employment_status=FULL_TIME
```

- Export CSV
```http
GET /api/v1/employees/export/csv/?department=1&is_active=true
```

## Docker (optional)
```bash
# Build and run
docker compose up --build
```
The app will be available at http://127.0.0.1:8000

## Tests
```bash
python manage.py test
```

## Notes and Trade-offs
- Focused on core functionality per the challenge brief.
- Celery, advanced logging, and Redis are included in requirements for future work but not wired up.
- Some filter methods iterate queryset results for derived values (e.g., average rating). For large datasets, prefer annotations.

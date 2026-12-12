# ASTER – Career Guidance and Information Portal

A full-stack career guidance, opportunity discovery, resume parsing, and personalized recommendation web portal built across 12 development labs.

## Tech Stack
- **Frontend:** React.js + Vite, Tailwind CSS, React Router, Recharts, Lucide React
- **Backend:** Python FastAPI, SQLAlchemy, PyJWT, bcrypt, PyMuPDF, python-docx
- **Database:** PostgreSQL 18 (with SQLite dev/test support)
- **Deployment:** Docker + Docker Compose + Nginx

## Local Development

### 1. Backend (FastAPI)
```powershell
cd backend
copy .env.example .env   # Configure DATABASE_URL for PostgreSQL or leave SQLite for local dev
uv sync
uv run python -m scripts.init_db --seed
uv run uvicorn app.main:app --reload
```
Seeded demo credentials (when running `scripts.init_db --seed`):
- **Student:** `student@aster.edu` / `Student@123`
- **Administrator:** `admin@aster.edu` / `Admin@123`

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Running Automated Verification
```powershell
# Backend API, DB, Resume Parsing, Guidance & Integration Tests
cd backend
uv run pytest -v

# Frontend Lint & Production Build
cd frontend
npm run lint
npm run build
```

## Containerized Deployment (Docker Compose)
```powershell
docker compose up --build -d
```
- Frontend (Nginx): `http://localhost:3000`
- Backend API (FastAPI OpenAPI docs): `http://localhost:8000/docs`
- PostgreSQL 18: internal `db:5432` initialized via [schema.sql](backend/db/schema.sql)

## Render Deployment (Blueprint)
This repository includes [render.yaml](render.yaml) defining:
- `aster-db` (Render PostgreSQL)
- `aster-api` (Python FastAPI Web Service)
- `aster-web` (React + Vite Static Site with SPA rewrite)

1. Push this repository to GitHub or GitLab.
2. In the Render Dashboard, select **New → Blueprint** and connect the repository.
3. Render will provision `aster-db`, `aster-api`, and `aster-web` automatically.
4. *(Optional)* Run `uv run python -m scripts.init_db --seed` in the `aster-api` Shell to seed demo student/admin accounts (`student@aster.edu` / `admin@aster.edu`).

### Keeping `aster-api` Online (No Cold-Start Delays)
Render Free web services spin down after 15 minutes without HTTP traffic (and include 750 free instance hours/month):
- **Option A — Free Uptime Monitor (UptimeRobot / cron-job.org):** Create a free **HTTP(S)** monitor targeting `https://<your-aster-api>.onrender.com/api/v1/health` with a **10-minute** check interval.
- **Option B — Always-On Render Plan:** Change `plan: free` to `plan: starter` under `aster-api` in `render.yaml` for guaranteed 24/7 uptime with zero spin-down.

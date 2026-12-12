# Smart Roster Management System

A full-stack roster planning application for multi-brand customer experience and operations teams. It includes JWT login, a relational data model, 32 seeded employees, 22 D2C brands, five processes, four pods, resource assignments, leave management, monthly roster generation, validation, manual schedule edits and CSV export.

## Technology
- Frontend: React 18, Vite, Axios, Recharts, Lucide icons
- Backend: Python 3.11, FastAPI, SQLAlchemy
- Database: SQLite by default; PostgreSQL supported through `DATABASE_URL`
- Authentication: JWT bearer tokens; password hashes stored with bcrypt
- Deployment: Render (frontend static site + backend web service + managed PostgreSQL)

## Demo login
- Username: `admin`
- Password: `Roster@123`

Change the demo password and `SECRET_KEY` before deploying publicly. This starter is designed for evaluation/demo use and should receive security hardening before production use.

## Run locally (Windows / VS Code)

### 1. Backend
Open PowerShell in the project root:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API: `http://localhost:8000`  
Interactive API docs: `http://localhost:8000/docs`  
Health check: `http://localhost:8000/api/health`

The SQLite database `backend/roster.db` is created automatically on first startup and seeded with sample data.

### 2. Frontend
Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL, usually `http://localhost:5173`.

Optional frontend API URL: create `frontend/.env` with:

```env
VITE_API_URL=http://localhost:8000
```

## Main application modules
1. **Login** — JWT login and protected API routes.
2. **Dashboard** — counts for employees, brands, processes, pods, assignments and approved leaves.
3. **Monthly Roster** — select a month, generate a roster, filter/search, edit a WORK/OFF state and export CSV.
4. **Employees** — employee directory and add-employee form.
5. **Brands & Processes** — brand and process catalogue view.
6. **Assignments** — employee/brand/process mapping, minimum staffing, operating calendar and shift configuration.
7. **Leave & Availability** — approved leave and comp-off entry plus holiday register.
8. **Conflicts** — coverage validation with date, brand, process, required staffing and actual staffing.

## Scheduling model and assumptions
- An employee can have multiple assignments across brands and processes.
- An assignment is the many-to-many bridge between employee, brand and process. It stores minimum staffing, operating rule and shift.
- A brand's operating rule belongs to each assignment/process, not globally to the employee. This allows Customer Support and NDR for the same brand to use different calendars.
- `365`: all calendar days, including Sundays and public holidays.
- `NO_HOLIDAY`: operates on all days except configured public holidays.
- `WEEKDAYS`: Monday-Friday, excluding configured public holidays.
- Employee preferred weekly-off day is treated as a hard unavailability day during generation. If that leaves no eligible employee, a coverage-gap conflict is produced. This is intentional: the generator does not silently violate weekly offs to make the calendar look complete.
- Approved leave and comp-off are unavailable days. Pending leave is not applied until approved.
- The sample seed has 32 employees, four pods, 22 brands and five processes. Eighteen brands (81.8%) are single-resource examples; four brands are multi-resource examples with separate and overlapping process allocations. Thirty employees are assigned to brand/process work and two remain available in the backup pool for manager allocation.
- Public holidays are sample dates. Replace them with the relevant country/state/client holiday calendar before real use.
- Shifts are stored as strings. This starter checks incompatible shifts within the same process selection path; it does not yet implement minute-level overlap checks across every cross-brand assignment.

## How roster generation works
1. The manager selects year and month.
2. The API loads active employee assignments, active employees, approved leave and public holidays.
3. For each date, it applies the operating calendar for every brand-process assignment.
4. It removes employees who are on approved leave or their configured weekly off.
5. It chooses available assigned employees up to the configured minimum staffing requirement, preferring employees not already selected for another process that day.
6. It writes WORK entries for selected resources and OFF / WEEKLY_OFF / LEAVE / HOLIDAY markers for unassigned employees.
7. If actual staffing is below the requirement, it records a critical coverage gap. The roster can still be generated for review, but it is not considered valid.
8. The manager can run validation after generation or manual edits.

## API endpoints
- `POST /api/auth/login` — OAuth2 form login; returns JWT.
- `GET /api/auth/me` — current user.
- `GET /api/health` — health check.
- `GET /api/dashboard` — summary metrics.
- `GET /api/master-data` — employees, pods, brands, processes, assignments, leave and holidays.
- `POST /api/employees` — add employee (manager/admin).
- `POST /api/assignments` — add resource assignment (manager/admin).
- `POST /api/leaves` — add approved/pending leave (manager/admin).
- `POST /api/rosters/generate` — generate monthly roster (manager/admin), body `{ "year": 2026, "month": 12 }`.
- `GET /api/rosters/YYYY-MM` — roster entries.
- `GET /api/rosters/YYYY-MM/validate` — coverage validation.
- `PATCH /api/roster-entries/{id}` — manual status edit.

## Deployment on Render
1. Push this project to a GitHub repository.
2. Create a Render PostgreSQL database. Copy its **Internal Database URL**.
3. Create a Render Web Service from the repository, root directory `backend`, runtime Docker (or Python). If using Docker, Render uses `backend/Dockerfile`; set root directory to `backend`.
4. Set environment variables: `DATABASE_URL` to the PostgreSQL URL, `SECRET_KEY` to a long random value, and `CORS_ORIGINS` to the deployed frontend origin. Ensure PostgreSQL URL uses `postgresql+psycopg://` or `postgresql://` (the installed psycopg driver supports both).
5. Deploy backend and copy its public URL.
6. Create a Render Static Site from the same repository with root directory `frontend`, build command `npm install && npm run build`, publish directory `dist`.
7. Set `VITE_API_URL` to the backend public URL (for example `https://your-api.onrender.com`) and redeploy the static site.
8. Test `/api/health`, sign in, generate a month and validate. Use the external database URL only if required; prefer internal URL for services in the same Render region.

For PostgreSQL, a typical URL is `postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`. Never commit real credentials.

## What I would explain in the interview
1. **Data model:** Employee, Pod, Brand and Process are independent entities. Assignment resolves the many-to-many employee/brand/process relationship and carries process-specific rules. Leave, Holiday and RosterEntry are time-based entities.
2. **Constraint satisfaction:** Hard constraints are operating days, approved leave, weekly off, active assignment and minimum staffing. The generator only schedules eligible assigned employees. The validator independently recomputes required coverage.
3. **Single vs multi-resource brands:** A single-resource brand has one employee mapped to all its processes; if that employee is unavailable, each required process produces a gap. Multi-resource brands can cover distinct or shared processes with other assigned employees.
4. **Single employee unavailable:** The generator excludes the person for that day and creates a gap for each uncovered process. The manager can add a backup assignment or change approved availability, regenerate and validate.
5. **Conflicting requirements:** Hard constraints are never silently overridden. Gaps are surfaced with date, brand, process, required count and available count. Preferences are represented separately and can be extended to soft scoring.
6. **Automation vs human control:** The system automates roster drafting and validation. Managers retain approval of leave, assignment changes, exceptions and publication because client context and service-level trade-offs need human judgment.
7. **Scaling:** Move to PostgreSQL, add background jobs for large optimization runs, add tenant isolation, audit logs, role-based permissions, indexed queries and a constraint solver (Google OR-Tools CP-SAT) for global optimization.
8. **One more week:** Implement OR-Tools optimization, cross-assignment shift-overlap validation, weekly-off fairness, backup recommendations, pod-lead approvals, audit trail, automated tests and published roster versioning.

## Important limitations / next production steps
This is a functional evaluation starter, not a certified workforce optimizer. It uses a deterministic greedy scheduler, not a global optimal solver. It currently uses one preferred off day per employee, has sample holidays, and has simplified shift conflict checks. Before production, add robust password reset/invitation, rate limiting, CSRF strategy if cookies are used, audit logs, tenant isolation, role permissions, schema migrations, tests, backups, observability and a publish/approval workflow. Also verify that `CORS_ORIGINS` is restricted to your frontend domain.

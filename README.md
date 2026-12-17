# DZ-MedQueue

![CI](https://github.com/ayoub-hi/GL-project/actions/workflows/ci.yml/badge.svg)

Smart waiting queue for medical practices (Software Engineering project, Project 2).
Patients take a ticket remotely and follow their estimated time.

## Team
| Member | Main role |
|---|---|
| Member 1 (to fill in) | Backend: auth, RBAC, database |
| Member 2 (to fill in) | Backend: queue, estimation, tests |
| Member 3 (to fill in) | Frontend, CI/CD, deployment |

## Live application
- Frontend: to fill in
- API: to fill in
- API documentation: to fill in (`/docs`)

## Demo accounts
| Role | Email | Password |
|---|---|---|
| Patient | patient@demo.dz | Demo1234! |
| Secretary | secretary@demo.dz | Demo1234! |
| Doctor | doctor@demo.dz | Demo1234! |

Demo data only. Never enter real patient information.

## Run locally
Requires Python 3.13 and Node 22.

Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload    # http://localhost:8000/docs
```

Frontend, in a second terminal:
```bash
cd frontend
npm ci
npm run dev                      # http://localhost:5173
```

With no `.env` file the app uses a local SQLite database. See `.env.example` for settings.

## Checks
```bash
cd backend && ruff check . && black --check . && pytest
cd frontend && npm run lint && npm run format:check && npm run build
```

## Documentation
- [UML diagrams](docs/UML.md)
- [Architecture decisions](docs/ADR.md)
- [Deployment guide](docs/DEPLOYMENT.md)
- [Sprint 1](docs/SPRINT_1.md) and [Sprint 2](docs/SPRINT_2.md)
- [Kanban plan](docs/KANBAN.md)
- Public Kanban board: [GitHub Project](https://github.com/users/ayoub-hi/projects/1/views/1)

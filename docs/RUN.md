# Running BolaGo on your laptop

Stack: FastAPI + Jinja templates + PostgreSQL/PostGIS. You need Python 3.11+ and Docker Desktop.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env             # Windows: copy .env.example .env
docker compose up -d db          # starts Postgres + PostGIS only
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (health check: /health). Tables are created on startup.
`docker compose up --build` runs the app and database together in Docker instead.

**Logging in:** BolaGo uses an SMS code, not a password. In development the SMS is fake:
the code is printed in the terminal where `uvicorn` is running. Register at `/register`,
find the 6 digit code in the terminal, and type it on the next page.

## How the code is organised

Code is in `src/app/`. Each feature has its own folder with the same three files:
`router.py` (URLs), `service.py` (logic), `schemas.py` (request/response shapes).
All database models stay together in `models/` and follow `docs/data-model.md`.

| Folder | User stories |
|---|---|
| `auth/` (working: SMS code login, sign up with consent) | US01 |
| `subscriptions/` (+ `momo_adapter.py`) | US02, US03, US04 |
| `routing/` | US07 |
| `collection/` | US06, US08, US09, US10, US15 |
| `dumping/` (+ `assembly_email.py`) | US11, US12, US13 |
| `recycling/` | US14 |
| `notifications/` (+ `sms_adapter.py`, fake for now) | US05 |
| `core/` | config, database, crypto, security, permissions |
| `models/` | shared tables done (users, otp codes, households, areas, assemblies); the rest are TODO stubs for story owners |
| `shared/` | audit log writer, photo handling, scheduler (TODO) |
| `templates/` | `household/`, `collector/`, `dispatcher/`, `staff/` |

## Coding rules

1. One branch per story: `feature/<story-name>`. Never push straight to `main`.
2. Every PR needs one approval and must pass `ruff check .` and `pytest`.
3. Routes stay short; logic goes in `service.py`.
4. Protect pages with `Depends(require_role("collector"))` from `app.core.permissions`.
5. Changing a shared file (`core/`, `models/`)? Tell the team first, and update `docs/data-model.md`.
6. Outside services (MoMo, SMS, email) go behind our own adapter, with a fake for tests.
7. Phone numbers are never stored as plain text. Use `user.set_phone(...)` and `user.phone`.
8. Pull `main` often to avoid merge conflicts.

## Before every PR

```bash
ruff check . --fix
ruff format .
pytest
```

## Creating a test collector

```python
from app.core.database import SessionLocal
from app.models import User
db = SessionLocal()
user = User(full_name="Test Collector", role="collector")
user.set_phone("0241234567")
db.add(user)
db.commit()
```
Then log in at `/login` with that number.

# Family Finance Tracker

A free, open-source finance tracker for individuals and families.

**Live prototype:** https://family-finance-tracker-t4d3.onrender.com

This is an interactive frontend prototype, not the complete multi-user finance product. Transactions and budgets are stored only in the current browser using local storage. There is no login, cloud sync, family sharing, or production security. Do not enter sensitive or real financial information.

## Product principles
- One human identity can access multiple financial workspaces.
- Personal workspaces are private to their owner.
- Family workspaces are shared with their members; the family owner controls administration.
- Personal records never appear in a Family workspace automatically.
- Online mode supports multi-device sync; offline mode uses a local cache and pending-change queue.
- No advertisements, paid tiers, or sale of financial data.

## Planned stack
- Frontend: React + TypeScript + Vite
- Backend: Python + FastAPI
- Online database: PostgreSQL
- Offline storage: IndexedDB and service worker

Public multi-device synchronisation requires hosted infrastructure. Local-only workspaces will remain independent and will not sync unless a user explicitly opts into an online workspace.

## Repository layout
- `backend/` — FastAPI application
- `frontend/` — React application
- `docs/` — requirements, architecture and roadmap

## Run locally

Backend (Python 3.11+):
```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000

Frontend (Node.js 20+):
```powershell
cd frontend
npm install
npm run dev
```

## Security warning
Authentication, authorisation, tenant isolation, database persistence, offline sync, backups and production security are not implemented yet. Do not expose this skeleton publicly as a working finance service.

See [Product requirements](docs/PRODUCT_REQUIREMENTS.md), [Architecture](docs/ARCHITECTURE.md), and [Roadmap](docs/ROADMAP.md).

## License
MIT — see [LICENSE](LICENSE).

# TaskFlow v2 — Collaborative Kanban Workspace (FastAPI + React)

Version 2 of TaskFlow replaces the Node/Express/MongoDB backend with a **Python FastAPI** + **SQLAlchemy** + **Pydantic v2** API, paired with a React + Vite + Tailwind CSS + `@hello-pangea/dnd` frontend.

---

## Key Features

- **FastAPI Backend (`backend/`)**:
  - Automatic interactive OpenAPI docs at `/docs` (Swagger UI) and `/redoc`.
  - **JWT Authentication & Bcrypt**: Secure password hashing (`bcrypt`) and `PyJWT` Bearer token verification via `Depends(get_current_user)`.
  - **SQLAlchemy ORM**: Relational `User`, `Board`, and `Task` models with cascading deletes and `joinedload` eager loading.
  - **Zero-Config Database**: Defaults to SQLite (`sqlite:///./taskflow_v2.db`) for instant local execution; supports PostgreSQL via `DATABASE_URL` in production.
  - **Drag-and-Drop Reordering**: `PATCH /api/tasks/{id}/move` handles intra-column and cross-column order re-indexing.
- **React Frontend (`frontend/`)**:
  - Built with Vite, React 18, Tailwind CSS, and `@hello-pangea/dnd`.
  - Optimistic UI updates on drag-and-drop with automatic rollback on server error.
  - Search & priority filtering, board switcher, and task detail/edit modals.

---

## Quick Start

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

- App: `http://localhost:5173`

---

## Testing

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

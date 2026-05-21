<<<<<<< HEAD
# DriveLegal — AI Smart Traffic Command & Public Safety System

This repository contains a starter scaffold for DriveLegal: a production-oriented, AI-powered traffic command center.

Quick start (backend):

1. Copy `.env.example` to `.env` and set `TESSERACT_CMD` and `OPENAI_API_KEY` if available.
2. Create a Python virtualenv and install requirements:

```bash
python -m venv .venv
.venv\\Scripts\\activate    # Windows
pip install -r requirements.txt
```

3. Run the backend from the project root:

```powershell
.\start-backend.ps1
```

If you want to run the frontend in development mode separately, use:

```powershell
.\start-frontend.ps1
```

> Important: the login page depends on the backend running on port `5000`. If the backend is not started first, login requests will fail and the page will be unable to authenticate.

The backend exposes demo endpoints:
- `GET /api/health` — health check
- `POST /api/auth/login` — login with User ID, password, and role
- `GET /api/auth/profile` — authenticated profile check
- `POST /api/auth/logout` — revoke current session token
- `GET /api/overview` — protected dashboard overview data
- `GET /api/alerts` — demo real-time alerts
- `GET /api/analytics` — sample analytics
- `GET /api/emergency` — emergency contacts
- `POST /api/ai-assistant` — AI assistant proxy (requires OPENAI_API_KEY, protected)
- `POST /api/challan/scan` — upload `image` file for OCR-based challan parsing (protected)

Additional AI & admin endpoints (production-ready features):
- `POST /api/ai-proxy` — Secure AI proxy to OpenAI/Gemini (protected)
- `GET /api/legal/semantic-search?q=...` — Semantic search across the legal KB (protected)
- `POST /api/calculate-fine` — Calculate fine programmatically (protected)
- `POST /api/admin/update-law` — Admin-only endpoint to add/update law entries (protected)

Environment variables (create `.env`):
- `OPENAI_API_KEY` — API key for OpenAI/Gemini (optional but enables semantic search and AI proxy)
- `JWT_SECRET_KEY` — Secret for signing JWT tokens (default provided)
- `TESSERACT_CMD` — Optional path to Tesseract executable for OCR

Notes:
- The project ships with a starter `traffic_laws.json` knowledge base. For enterprise use, replace or augment with large-scale Kaggle datasets and a managed vector DB (e.g., Pinecone, Milvus, or PostgreSQL+pgvector).
- `requirements.txt` was updated to include `openai` and `numpy` for embeddings and semantic search.

Demo credentials available after first run:
- `officer01` / `Officer@2026!` — Traffic Officer
- `public01` / `Public@2026!` — Public User
- `admin01` / `Admin@2026!` — Admin
- `emergency01` / `Emergency@2026!` — Emergency Control Staff

Frontend: a minimal static `frontend/index.html` is provided as a placeholder. For a full production frontend use React + Tailwind + Framer Motion as described in the project brief.

Next steps to reach enterprise-grade product:
- Implement full React/Tailwind frontend and map integration (Google Maps API).
 - Implement full React/Tailwind frontend and map integration (Google Maps API).

Frontend dev (inside `frontend`):

```bash
cd frontend
npm install
npm run dev
```
- Replace the AI proxy with secure server-side integrations to OpenAI/Gemini with request filtering and context management.
- Add authentication, role-based access control, logging and auditing.
- Integrate a real telemetry/event stream (Kafka/RabbitMQ) for real-time alerts.
- Add tests, CI pipelines, and deployment configs.
=======
# traffic_rule_system
>>>>>>> 08937ffa092fb7022c739ef3057094fa94ac240a

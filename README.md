# resell-python (Python rewrite of cuappdev/resell-react-native)

This repo is a **Python-first** rebuild of the Resell app concept:
- **Backend:** FastAPI + SQLAlchemy + Postgres (or SQLite for local dev)
- **Frontend:** Streamlit web client (fast to iterate for hackathons)
- **Storage:** local file storage for dev; S3-ready upload via presigned URLs
- **Deploy:** Docker-ready; includes AWS App Runner / ECS friendly setup

> Why not “Python React Native”?
React Native is a JavaScript/TypeScript UI framework. A true 1:1 mobile rewrite in Python would require switching UI frameworks
(Kivy/BeeWare/etc.). For Hack@Brown speed + AWS deploy, a Python web app + Python API is the most reliable “all-Python” path.

## Quickstart (local)

### 1) Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 2) Frontend
In a new terminal:
```bash
cd frontend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export API_BASE_URL="http://localhost:8000"
streamlit run app.py
```

Open the Streamlit URL.

## Deploy (AWS)
See `infra/aws/README_AWS.md` for an App Runner + RDS + S3 path.

## Feature coverage (hackathon-ready MVP)
- Listings feed with filters/search
- Create listing
- Favorite/unfavorite
- Basic users (auto-created on first login for demo)
- Image upload (dev local; S3-presign endpoint provided)
- Chat endpoints scaffold (add WebSocket later)

## Repo layout
```
backend/      # FastAPI service
frontend/     # Streamlit client
infra/aws/    # AWS deploy notes + example env
```

## Environment variables
Backend:
- `DATABASE_URL` (default: sqlite:///./dev.db)
- `JWT_SECRET` (default: dev-secret-change-me)
- `S3_BUCKET`, `AWS_REGION` (optional; enables presigned uploads)

Frontend:
- `API_BASE_URL` (default: http://localhost:8000)


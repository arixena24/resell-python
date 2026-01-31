from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import Base, engine
from .routers.auth_routes import router as auth_router
from .routers.listings_routes import router as listings_router
from .routers.uploads_routes import router as uploads_router
from .routers.chat_routes import router as chat_router

app = FastAPI(title="Stushare Python API")

# Dev-friendly CORS (tighten for prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Hackathon shortcut: auto-create tables.
# For production, use Alembic migrations.
Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"ok": True}

app.include_router(auth_router)
app.include_router(listings_router)
app.include_router(uploads_router)
app.include_router(chat_router)

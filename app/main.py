from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import SessionLocal, engine
from app.models import Base
from app.routers import auth, courses, progress, vocabulary
from app.seed import seed_courses_if_empty


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        backend_dir = Path(__file__).resolve().parent.parent
        seed_courses_if_empty(db, settings.resolve_courses_path(backend_dir))
    finally:
        db.close()
    yield


app = FastAPI(title="English LMS API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(progress.router)
app.include_router(vocabulary.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

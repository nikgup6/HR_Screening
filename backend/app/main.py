from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.services.db import db_worker
from app.api.endpoints import screening, candidates

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    db_worker.connect_db()

@app.on_event("shutdown")
async def shutdown_db_client():
    db_worker.close_db()

app.include_router(screening.router, prefix=f"{settings.API_V1_STR}/screen", tags=["screening"])
app.include_router(candidates.router, prefix=f"{settings.API_V1_STR}/candidates", tags=["candidates"])

@app.get("/")
async def root():
    return {"message": "Welcome to the HR Screening AI System API"}


"""
PrimerScope - Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.session import engine, Base
from app.api.v1.analyses import router as analyses_router
from app.api.v1.projects import router as projects_router
from app.api.v1.demos import router as demos_router

# Initialize SQLite tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PrimerScope API",
    description="Integrated Web Platform for Viral Primer In-silico PCR & Compatibility Evaluation",
    version="1.0.0-mvp"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(analyses_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")
app.include_router(demos_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "PrimerScope API",
        "version": "1.0.0-mvp"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

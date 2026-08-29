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


# Mount built frontend static files if present (for cloud deployment)
import os
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        # Exclude API endpoints
        if full_path.startswith("api/") or full_path == "health" or full_path.startswith("docs") or full_path.startswith("openapi.json"):
            return None
        file_path = frontend_dist / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(frontend_dist / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


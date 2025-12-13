from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from backend.src.api.rag import router as rag_router
from backend.src.api.search import router as search_router
from backend.src.api.translation_api import app as translation_app
from backend.src.api.personalization_api import app as personalization_app
from backend.src.api.error_handlers import setup_error_handlers

app = FastAPI(title="Physical AI Book API", version="1.0.0")

# Setup error handlers
setup_error_handlers(app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include RAG router
app.include_router(rag_router, prefix="/rag", tags=["rag"])

# Include search router
app.include_router(search_router)

# Include translation API
app.mount("/translation", translation_app)

# Include personalization API
app.mount("/personalization", personalization_app)

@app.get("/")
async def read_main():
    return {
        "message": "Welcome to the Physical AI Book API",
        "endpoints": [
            "/rag/query - RAG query endpoint",
            "/rag/ingest - Document ingestion endpoint",
            "/rag/health - Health check endpoint",
            "/translation - Urdu Translation System API",
            "/personalization - Personalization System API"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Physical AI Book API"}

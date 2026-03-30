from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import health, documents, query

app = FastAPI(
    title="Local RAG API",
    description="Local RAG system for classroom AI",
    version="1.0.0"
)

# Enable CORS for React frontend (localhost:5173 during dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(documents.router)
app.include_router(query.router)

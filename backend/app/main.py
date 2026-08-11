from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.chat_router import router as api_router

app = FastAPI(
    title="Cipher AI Backend API",
    description="Mistral-Powered Conversational AI Agent for Database Interaction & Visualization",
    version="1.0.0"
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow local frontend development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router)

@app.get("/")
def root_status():
    return {
        "status": "online",
        "app": "Cipher AI Backend",
        "version": "1.0.0",
        "tagline": "Ask. Query. Visualize. Understand.",
        "documentation": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

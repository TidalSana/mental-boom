"""
mental-boom.lol - FastAPI Backend
AI-powered League of Legends tilt analyzer
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.routes import analyze

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Mental Boom API",
    description="AI-powered League of Legends tilt analyzer",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local development
        "https://mental-boom.lol",  # Production
        "https://*.vercel.app",  # Vercel preview deployments
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze.router, prefix="/api", tags=["analyze"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Mental Boom API is running"}


@app.get("/healthz")
async def health():
    """Health check for GCP Cloud Run"""
    return {"status": "healthy"}

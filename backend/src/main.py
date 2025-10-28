"""
Chess Coach AI - Backend API
FastAPI application for chess game analysis
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Chess Coach AI API",
    description="API for analyzing chess games and providing personalized training",
    version="0.1.0"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Chess Coach AI API",
        "version": "0.1.0",
        "status": "running"
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint for Docker and monitoring"""

    # Check Stockfish availability
    stockfish_path = os.getenv("STOCKFISH_PATH", "/usr/games/stockfish")
    stockfish_available = os.path.exists(stockfish_path)

    # Check OpenRouter key
    openrouter_configured = bool(os.getenv("OPENROUTER_KEY"))

    # Check Lichess token
    lichess_configured = bool(os.getenv("LICHESS_TOKEN"))

    health_status = {
        "status": "ok",
        "stockfish": "available" if stockfish_available else "not found",
        "stockfish_path": stockfish_path,
        "openrouter": "configured" if openrouter_configured else "not configured",
        "lichess": "configured" if lichess_configured else "not configured",
    }

    logger.info(f"Health check: {health_status}")
    return health_status

@app.get("/api/stats/{username}")
async def get_user_stats(username: str):
    """Get user statistics (placeholder for Phase 3)"""
    return {
        "username": username,
        "message": "Stats endpoint - To be implemented in Phase 3"
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

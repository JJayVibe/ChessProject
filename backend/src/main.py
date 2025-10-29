"""
Chess Coach AI - Backend API
FastAPI application for chess game analysis
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import logging

# Import database
from .database.config import get_db, init_database
from .database.models import Game, Analysis

# Import services
from .services.stockfish_engine import get_stockfish_service
from .services.analysis_service import get_analysis_service

# Import schemas
from .models.schemas import (
    AnalyzePositionRequest,
    AnalyzeGameRequest,
    PositionAnalysisResponse,
    GameAnalysisResponse,
    StoredGameAnalysisResponse,
    GameListResponse,
    GameListItem
)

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
    version="0.2.0"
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

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup"""
    logger.info("Initializing database...")
    init_database()
    logger.info("Application startup complete")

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


# New endpoints for Phase 2

@app.post("/api/analyze-position", response_model=PositionAnalysisResponse)
async def analyze_position(request: AnalyzePositionRequest):
    """
    Analyze a single chess position using Stockfish

    Args:
        request: FEN position to analyze

    Returns:
        Evaluation and best move for the position
    """
    try:
        logger.info(f"Analyzing position: {request.fen}")
        stockfish = get_stockfish_service()
        result = stockfish.analyze_position(request.fen)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return result

    except Exception as e:
        logger.error(f"Error analyzing position: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze-game", response_model=GameAnalysisResponse)
async def analyze_game(request: AnalyzeGameRequest, db: Session = Depends(get_db)):
    """
    Analyze a complete chess game and store results

    Args:
        request: PGN and Lichess ID
        db: Database session

    Returns:
        Analysis results with errors and exercises
    """
    try:
        logger.info(f"Analyzing game: {request.lichess_id}")
        analysis_service = get_analysis_service()
        result = analysis_service.analyze_and_store_game(
            pgn=request.pgn,
            lichess_id=request.lichess_id,
            db=db
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return result

    except Exception as e:
        logger.error(f"Error analyzing game: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/games", response_model=GameListResponse)
async def list_games(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db)
):
    """
    Get list of imported games

    Args:
        page: Page number (1-indexed)
        page_size: Number of games per page
        db: Database session

    Returns:
        List of games with pagination
    """
    try:
        # Calculate offset
        offset = (page - 1) * page_size

        # Get total count
        total = db.query(Game).count()

        # Get games for current page
        games = db.query(Game).order_by(Game.imported_at.desc()).offset(offset).limit(page_size).all()

        # Build response
        game_items = []
        for game in games:
            # Check if game has analysis
            analysis = db.query(Analysis).filter(Analysis.game_id == game.id).first()

            game_items.append(GameListItem(
                id=game.id,
                lichess_id=game.lichess_id,
                white_player=game.white_player,
                black_player=game.black_player,
                result=game.result,
                date_played=game.date_played.isoformat() if game.date_played else None,
                imported_at=game.imported_at.isoformat(),
                analyzed=analysis is not None
            ))

        return GameListResponse(
            games=game_items,
            total=total,
            page=page,
            page_size=page_size
        )

    except Exception as e:
        logger.error(f"Error listing games: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/games/{game_id}", response_model=StoredGameAnalysisResponse)
async def get_game(game_id: int, db: Session = Depends(get_db)):
    """
    Get detailed analysis for a specific game

    Args:
        game_id: Game database ID
        db: Database session

    Returns:
        Game details with analysis and exercises
    """
    try:
        logger.info(f"Fetching game {game_id}")
        analysis_service = get_analysis_service()
        result = analysis_service.get_game_analysis(game_id, db)

        if result is None:
            raise HTTPException(status_code=404, detail="Game not found")

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting game: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

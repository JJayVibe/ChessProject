"""
Pydantic schemas for API request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


# Request schemas
class AnalyzePositionRequest(BaseModel):
    """Request to analyze a single chess position"""
    fen: str = Field(..., description="Position in FEN notation")


class AnalyzeGameRequest(BaseModel):
    """Request to analyze a complete chess game"""
    pgn: str = Field(..., description="Game in PGN format")
    lichess_id: str = Field(..., description="Unique Lichess game ID")


# Response schemas
class PositionAnalysisResponse(BaseModel):
    """Response for position analysis"""
    fen: str
    evaluation: Dict
    best_move: Optional[str]
    depth: int


class ErrorDetail(BaseModel):
    """Details of a detected error in a game"""
    move_number: int
    played_move: str
    best_move: str
    error_type: str  # "blunder", "mistake", "inaccuracy"
    cp_loss: int
    eval_before: Dict
    eval_after: Dict
    fen_before: str
    turn: str  # "white" or "black"


class ErrorStatistics(BaseModel):
    """Statistics about errors in a game"""
    blunders: int
    mistakes: int
    inaccuracies: int
    total_errors: int
    white_errors: int
    black_errors: int


class ExerciseDetail(BaseModel):
    """Details of a generated exercise"""
    id: int
    position_fen: str
    solution: str
    explanation: str
    error_type: str
    difficulty: str
    completed: bool


class GameAnalysisResponse(BaseModel):
    """Response for complete game analysis"""
    game_id: int
    analysis_id: int
    lichess_id: str
    white_player: str
    black_player: str
    result: str
    total_moves: int
    errors: List[ErrorDetail]
    statistics: ErrorStatistics
    exercises_count: int


class GameDetail(BaseModel):
    """Details of a stored game"""
    id: int
    lichess_id: str
    white_player: str
    black_player: str
    result: str
    date_played: Optional[str]


class AnalysisDetail(BaseModel):
    """Details of a stored analysis"""
    id: int
    errors: List[Dict]
    blunders: int
    mistakes: int
    inaccuracies: int
    depth: int
    created_at: str


class StoredGameAnalysisResponse(BaseModel):
    """Response for retrieving stored game analysis"""
    game: GameDetail
    analysis: Optional[AnalysisDetail]
    exercises: List[ExerciseDetail]


class GameListItem(BaseModel):
    """Summary of a game for list view"""
    id: int
    lichess_id: str
    white_player: str
    black_player: str
    result: str
    date_played: Optional[str]
    imported_at: str
    analyzed: bool  # Whether game has been analyzed


class GameListResponse(BaseModel):
    """Response for list of games"""
    games: List[GameListItem]
    total: int
    page: int
    page_size: int

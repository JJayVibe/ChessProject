"""
Database models for Chess Coach AI
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .config import Base


class Game(Base):
    """
    Chess game model - stores imported games from Lichess
    """
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    lichess_id = Column(String, unique=True, index=True, nullable=False)
    pgn = Column(Text, nullable=False)
    white_player = Column(String, nullable=False)
    black_player = Column(String, nullable=False)
    result = Column(String, nullable=False)  # "1-0", "0-1", "1/2-1/2"
    date_played = Column(DateTime, nullable=True)
    imported_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to analyses
    analyses = relationship("Analysis", back_populates="game", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Game {self.lichess_id}: {self.white_player} vs {self.black_player}>"


class Analysis(Base):
    """
    Analysis model - stores Stockfish analysis results for games
    """
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)

    # Store analysis results as JSON
    errors_json = Column(JSON, nullable=False)  # List of errors with positions, moves, evaluations
    insights_json = Column(JSON, nullable=True)  # AI-generated insights (Phase 4)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    analysis_depth = Column(Integer, default=15)  # Stockfish depth used

    # Statistics
    blunders_count = Column(Integer, default=0)
    mistakes_count = Column(Integer, default=0)
    inaccuracies_count = Column(Integer, default=0)

    # Relationship to game
    game = relationship("Game", back_populates="analyses")

    # Relationship to exercises
    exercises = relationship("Exercise", back_populates="analysis", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Analysis {self.id} for Game {self.game_id}: {self.blunders_count}B, {self.mistakes_count}M, {self.inaccuracies_count}I>"


class Exercise(Base):
    """
    Exercise model - training positions generated from errors
    """
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False, index=True)

    # Position and solution
    position_fen = Column(String, nullable=False)  # FEN notation of the position
    solution = Column(String, nullable=False)  # Best move(s) in UCI notation
    explanation = Column(Text, nullable=False)  # Human-readable explanation

    # Exercise metadata
    error_type = Column(String, nullable=False)  # "blunder", "mistake", "inaccuracy"
    difficulty = Column(String, default="medium")  # "easy", "medium", "hard"

    # Tracking (optional for MVP)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to analysis
    analysis = relationship("Analysis", back_populates="exercises")

    def __repr__(self):
        return f"<Exercise {self.id}: {self.error_type} - {'Completed' if self.completed else 'Pending'}>"

"""
Analysis service for chess games
Orchestrates Stockfish analysis and database storage
"""

import logging
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from ..database.models import Game, Analysis, Exercise
from .stockfish_engine import get_stockfish_service

logger = logging.getLogger(__name__)


class AnalysisService:
    """
    Service for analyzing chess games and storing results
    """

    def __init__(self):
        self.stockfish = get_stockfish_service()

    def analyze_and_store_game(self, pgn: str, lichess_id: str, db: Session) -> Dict:
        """
        Analyze a game and store results in database

        Args:
            pgn: Game in PGN format
            lichess_id: Unique Lichess game ID
            db: Database session

        Returns:
            Dict with analysis results and database IDs
        """
        try:
            # Parse game metadata from PGN
            import chess.pgn
            from io import StringIO

            game_obj = chess.pgn.read_game(StringIO(pgn))
            if not game_obj:
                return {"error": "Invalid PGN"}

            headers = game_obj.headers
            white_player = headers.get("White", "Unknown")
            black_player = headers.get("Black", "Unknown")
            result = headers.get("Result", "*")
            date_played_str = headers.get("UTCDate", None)

            # Parse date if available
            date_played = None
            if date_played_str:
                try:
                    date_played = datetime.strptime(date_played_str, "%Y.%m.%d")
                except:
                    pass

            # Check if game already exists
            existing_game = db.query(Game).filter(Game.lichess_id == lichess_id).first()
            if existing_game:
                logger.info(f"Game {lichess_id} already exists in database")
                game_record = existing_game
            else:
                # Create game record
                game_record = Game(
                    lichess_id=lichess_id,
                    pgn=pgn,
                    white_player=white_player,
                    black_player=black_player,
                    result=result,
                    date_played=date_played,
                    imported_at=datetime.utcnow()
                )
                db.add(game_record)
                db.commit()
                db.refresh(game_record)
                logger.info(f"Game {lichess_id} stored in database with ID {game_record.id}")

            # Analyze game with Stockfish
            logger.info(f"Analyzing game {lichess_id}...")
            analysis_result = self.stockfish.analyze_game(pgn)

            if "error" in analysis_result:
                return {"error": analysis_result["error"]}

            errors = analysis_result.get("errors", [])
            stats = analysis_result.get("statistics", {})

            # Create analysis record
            analysis_record = Analysis(
                game_id=game_record.id,
                errors_json=errors,
                insights_json=None,  # Will be filled in Phase 4 with AI
                created_at=datetime.utcnow(),
                analysis_depth=analysis_result.get("depth", 15),
                blunders_count=stats.get("blunders", 0),
                mistakes_count=stats.get("mistakes", 0),
                inaccuracies_count=stats.get("inaccuracies", 0)
            )
            db.add(analysis_record)
            db.commit()
            db.refresh(analysis_record)
            logger.info(f"Analysis stored with ID {analysis_record.id}")

            # Generate exercises from top errors
            exercises = self._generate_exercises(errors, analysis_record.id, db)

            return {
                "game_id": game_record.id,
                "analysis_id": analysis_record.id,
                "lichess_id": lichess_id,
                "white_player": white_player,
                "black_player": black_player,
                "result": result,
                "total_moves": analysis_result.get("total_moves", 0),
                "errors": errors,
                "statistics": stats,
                "exercises_count": len(exercises)
            }

        except Exception as e:
            logger.error(f"Error in analyze_and_store_game: {e}")
            db.rollback()
            return {"error": str(e)}

    def _generate_exercises(self, errors: List[Dict], analysis_id: int, db: Session) -> List[Exercise]:
        """
        Generate training exercises from detected errors

        Args:
            errors: List of error dictionaries
            analysis_id: Analysis record ID
            db: Database session

        Returns:
            List of created Exercise records
        """
        exercises = []

        # Select top errors for exercises (prioritize blunders, then mistakes)
        blunders = [e for e in errors if e["error_type"] == "blunder"]
        mistakes = [e for e in errors if e["error_type"] == "mistake"]

        # Take up to 5 exercises: prioritize blunders, then mistakes
        selected_errors = blunders[:3] + mistakes[:2]
        selected_errors = selected_errors[:5]

        for error in selected_errors:
            try:
                exercise = Exercise(
                    analysis_id=analysis_id,
                    position_fen=error["fen_before"],
                    solution=error["best_move"],
                    explanation=self._generate_exercise_explanation(error),
                    error_type=error["error_type"],
                    difficulty=self._determine_difficulty(error),
                    completed=False,
                    created_at=datetime.utcnow()
                )
                db.add(exercise)
                exercises.append(exercise)

            except Exception as e:
                logger.error(f"Error creating exercise: {e}")

        db.commit()
        logger.info(f"Generated {len(exercises)} exercises")
        return exercises

    def _generate_exercise_explanation(self, error: Dict) -> str:
        """Generate human-readable explanation for an exercise"""
        error_type = error["error_type"]
        played_move = error["played_move"]
        best_move = error["best_move"]
        cp_loss = error["cp_loss"]
        move_number = error["move_number"]
        turn = error["turn"]

        explanation = (
            f"In move {move_number}, {turn.capitalize()} played {played_move}, "
            f"which was a {error_type} (losing {cp_loss} centipawns). "
            f"The best move was {best_move}. "
            f"Try to find the better move in this position."
        )

        return explanation

    def _determine_difficulty(self, error: Dict) -> str:
        """Determine exercise difficulty based on error severity"""
        cp_loss = error["cp_loss"]

        if cp_loss >= 500:
            return "easy"  # Very obvious blunder
        elif cp_loss >= 200:
            return "medium"
        else:
            return "hard"  # Subtle error

    def get_game_analysis(self, game_id: int, db: Session) -> Optional[Dict]:
        """
        Get stored analysis for a game

        Args:
            game_id: Game database ID
            db: Database session

        Returns:
            Dict with game and analysis data, or None if not found
        """
        try:
            game = db.query(Game).filter(Game.id == game_id).first()
            if not game:
                return None

            analysis = db.query(Analysis).filter(Analysis.game_id == game_id).first()
            if not analysis:
                return {
                    "game": {
                        "id": game.id,
                        "lichess_id": game.lichess_id,
                        "white_player": game.white_player,
                        "black_player": game.black_player,
                        "result": game.result,
                        "date_played": game.date_played.isoformat() if game.date_played else None,
                    },
                    "analysis": None
                }

            exercises = db.query(Exercise).filter(Exercise.analysis_id == analysis.id).all()

            return {
                "game": {
                    "id": game.id,
                    "lichess_id": game.lichess_id,
                    "white_player": game.white_player,
                    "black_player": game.black_player,
                    "result": game.result,
                    "date_played": game.date_played.isoformat() if game.date_played else None,
                },
                "analysis": {
                    "id": analysis.id,
                    "errors": analysis.errors_json,
                    "blunders": analysis.blunders_count,
                    "mistakes": analysis.mistakes_count,
                    "inaccuracies": analysis.inaccuracies_count,
                    "depth": analysis.analysis_depth,
                    "created_at": analysis.created_at.isoformat(),
                },
                "exercises": [
                    {
                        "id": ex.id,
                        "position_fen": ex.position_fen,
                        "solution": ex.solution,
                        "explanation": ex.explanation,
                        "error_type": ex.error_type,
                        "difficulty": ex.difficulty,
                        "completed": ex.completed
                    }
                    for ex in exercises
                ]
            }

        except Exception as e:
            logger.error(f"Error getting game analysis: {e}")
            return None


# Singleton instance
_analysis_service = None


def get_analysis_service() -> AnalysisService:
    """Get singleton instance of AnalysisService"""
    global _analysis_service
    if _analysis_service is None:
        _analysis_service = AnalysisService()
    return _analysis_service

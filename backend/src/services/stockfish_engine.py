"""
Stockfish chess engine service
Handles position analysis and error detection
"""

import os
import logging
from typing import Dict, List, Optional, Tuple
import chess
import chess.pgn
from stockfish import Stockfish
from io import StringIO

logger = logging.getLogger(__name__)


class StockfishService:
    """
    Service for interacting with Stockfish chess engine
    Optimized for low RAM usage (2GB VPS)
    """

    def __init__(self):
        """Initialize Stockfish engine with configuration from environment"""
        self.stockfish_path = os.getenv("STOCKFISH_PATH", "/usr/games/stockfish")
        self.depth = int(os.getenv("ANALYSIS_DEPTH", "15"))
        self.threads = int(os.getenv("STOCKFISH_THREADS", "1"))
        self.hash_mb = int(os.getenv("STOCKFISH_HASH_MB", "128"))

        # Stockfish instance is created on-demand
        self.engine: Optional[Stockfish] = None

    def _start_engine(self):
        """Start Stockfish engine with configuration"""
        if self.engine is None:
            try:
                self.engine = Stockfish(
                    path=self.stockfish_path,
                    depth=self.depth,
                    parameters={
                        "Threads": self.threads,
                        "Hash": self.hash_mb,
                        "Minimum Thinking Time": 20,
                    }
                )
                logger.info(f"Stockfish engine started (depth={self.depth}, threads={self.threads}, hash={self.hash_mb}MB)")
            except Exception as e:
                logger.error(f"Failed to start Stockfish: {e}")
                raise

    def _stop_engine(self):
        """Stop Stockfish engine to free memory"""
        if self.engine is not None:
            try:
                del self.engine
                self.engine = None
                logger.info("Stockfish engine stopped")
            except Exception as e:
                logger.warning(f"Error stopping Stockfish: {e}")

    def analyze_position(self, fen: str) -> Dict:
        """
        Analyze a single position

        Args:
            fen: Position in FEN notation

        Returns:
            Dict with evaluation and best move
        """
        self._start_engine()
        try:
            self.engine.set_fen_position(fen)
            evaluation = self.engine.get_evaluation()
            best_move = self.engine.get_best_move()

            return {
                "fen": fen,
                "evaluation": evaluation,
                "best_move": best_move,
                "depth": self.depth
            }
        except Exception as e:
            logger.error(f"Error analyzing position: {e}")
            return {
                "fen": fen,
                "error": str(e)
            }
        finally:
            self._stop_engine()

    def analyze_game(self, pgn: str) -> Dict:
        """
        Analyze a complete game from PGN
        Detects blunders, mistakes, and inaccuracies

        Args:
            pgn: Game in PGN format

        Returns:
            Dict with errors list and statistics
        """
        self._start_engine()

        try:
            # Parse PGN
            game = chess.pgn.read_game(StringIO(pgn))
            if game is None:
                return {"error": "Invalid PGN"}

            board = game.board()
            errors = []
            move_number = 1

            # Analyze each move
            for move in game.mainline_moves():
                # Get evaluation before move
                self.engine.set_fen_position(board.fen())
                eval_before = self.engine.get_evaluation()
                best_move_before = self.engine.get_best_move()

                # Make the move
                played_move = move.uci()
                board.push(move)

                # Get evaluation after move
                self.engine.set_fen_position(board.fen())
                eval_after = self.engine.get_evaluation()

                # Detect errors
                error_info = self._detect_error(
                    eval_before=eval_before,
                    eval_after=eval_after,
                    played_move=played_move,
                    best_move=best_move_before,
                    move_number=move_number,
                    fen_before=board.fen(),
                    turn=board.turn
                )

                if error_info:
                    errors.append(error_info)

                move_number += 1

            # Calculate statistics
            stats = self._calculate_statistics(errors)

            return {
                "errors": errors,
                "statistics": stats,
                "total_moves": move_number - 1,
                "depth": self.depth
            }

        except Exception as e:
            logger.error(f"Error analyzing game: {e}")
            return {"error": str(e)}
        finally:
            self._stop_engine()

    def _detect_error(
        self,
        eval_before: Dict,
        eval_after: Dict,
        played_move: str,
        best_move: str,
        move_number: int,
        fen_before: str,
        turn: bool
    ) -> Optional[Dict]:
        """
        Detect if a move is an error (blunder, mistake, or inaccuracy)

        Thresholds:
        - Blunder: > 300 centipawns loss
        - Mistake: > 100 centipawns loss
        - Inaccuracy: > 50 centipawns loss
        """
        # Skip if played move is the best move
        if played_move == best_move:
            return None

        # Convert evaluations to centipawns
        cp_before = self._eval_to_centipawns(eval_before, turn)
        cp_after = self._eval_to_centipawns(eval_after, not turn)

        # Calculate centipawn loss (from player's perspective)
        cp_loss = cp_before - cp_after

        # Classify error
        error_type = None
        if cp_loss >= 300:
            error_type = "blunder"
        elif cp_loss >= 100:
            error_type = "mistake"
        elif cp_loss >= 50:
            error_type = "inaccuracy"

        if error_type:
            return {
                "move_number": move_number,
                "played_move": played_move,
                "best_move": best_move,
                "error_type": error_type,
                "cp_loss": int(cp_loss),
                "eval_before": eval_before,
                "eval_after": eval_after,
                "fen_before": fen_before,
                "turn": "white" if turn else "black"
            }

        return None

    def _eval_to_centipawns(self, evaluation: Dict, turn: bool) -> float:
        """
        Convert Stockfish evaluation to centipawns from current player's perspective

        Args:
            evaluation: Stockfish evaluation dict
            turn: True for white, False for black
        """
        if evaluation["type"] == "cp":
            # Centipawns evaluation
            cp = evaluation["value"]
            return cp if turn else -cp
        elif evaluation["type"] == "mate":
            # Mate in N moves
            mate_in = evaluation["value"]
            # Convert to centipawns (mate is worth 10000 cp)
            cp = 10000 if mate_in > 0 else -10000
            return cp if turn else -cp
        else:
            return 0.0

    def _calculate_statistics(self, errors: List[Dict]) -> Dict:
        """Calculate error statistics"""
        stats = {
            "blunders": 0,
            "mistakes": 0,
            "inaccuracies": 0,
            "total_errors": len(errors),
            "white_errors": 0,
            "black_errors": 0
        }

        for error in errors:
            error_type = error["error_type"]
            if error_type == "blunder":
                stats["blunders"] += 1
            elif error_type == "mistake":
                stats["mistakes"] += 1
            elif error_type == "inaccuracy":
                stats["inaccuracies"] += 1

            if error["turn"] == "white":
                stats["white_errors"] += 1
            else:
                stats["black_errors"] += 1

        return stats


# Singleton instance
_stockfish_service = None


def get_stockfish_service() -> StockfishService:
    """Get singleton instance of StockfishService"""
    global _stockfish_service
    if _stockfish_service is None:
        _stockfish_service = StockfishService()
    return _stockfish_service

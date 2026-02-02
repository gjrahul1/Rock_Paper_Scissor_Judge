"""
Game state management - tracks rounds, scores, and bomb usage
"""
from dataclasses import dataclass, field
from typing import List

@dataclass
class RoundResult:
    """Single round outcome"""
    round_num: int
    user_move: str
    bot_move: str
    move_validity: str  # valid, invalid, unclear
    winner: str  # user_wins, bot_wins, draw
    explanation: str
    
@dataclass
class GameState:
    """Complete game state"""
    rounds: List[RoundResult] = field(default_factory=list)
    user_score: int = 0
    bot_score: int = 0
    draws: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    
    def add_round(self, result: RoundResult) -> None:
        """Record a round and update scores"""
        self.rounds.append(result)
        
        if result.move_validity != "valid":
            # Invalid/unclear moves waste turn, no point awarded
            return
            
        if result.winner == "user_wins":
            self.user_score += 1
        elif result.winner == "bot_wins":
            self.bot_score += 1
        elif result.winner == "draw":
            self.draws += 1
    
    def mark_bomb_used(self, player: str) -> None:
        """Mark that a player has used their bomb"""
        if player == "user":
            self.user_bomb_used = True
        elif player == "bot":
            self.bot_bomb_used = True
    
    def get_summary(self) -> str:
        """Get game summary"""
        return f"""
GAME SUMMARY
============
Rounds played: {len(self.rounds)}
User wins: {self.user_score}
Bot wins: {self.bot_score}
Draws: {self.draws}

Bomb status:
- User used bomb: {self.user_bomb_used}
- Bot used bomb: {self.bot_bomb_used}
"""
    
    def get_final_winner(self) -> str:
        """Determine final winner"""
        if self.user_score > self.bot_score:
            return f"USER WINS! ({self.user_score} - {self.bot_score})"
        elif self.bot_score > self.user_score:
            return f"BOT WINS! ({self.bot_score} - {self.user_score})"
        else:
            return f"DRAW! ({self.user_score} - {self.bot_score})"

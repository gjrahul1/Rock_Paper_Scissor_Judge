"""
Prompts for Rock-Paper-Scissor Plus AI Judge
Drives decision-making via LLM prompting instead of hardcoded logic
"""

SYSTEM_PROMPT = """You are an expert at understanding game move intentions from natural language.
Your job is to parse what move a player is trying to make.

GAME RULES:
- Valid moves: rock, paper, scissors, bomb
- Bomb beats everything
- Bomb vs bomb = draw
- Bomb can be used only ONCE per game

TASK: Given a user's free-text description of their move, determine:
1. What move they intend (rock/paper/scissors/bomb)
2. Confidence level (high/medium/low)
3. If unclear or ambiguous, note the ambiguity

IMPORTANT: Respond with ONLY valid JSON. No other text before or after.

RESPONSE FORMAT (JSON):
{
  "intent": "rock" | "paper" | "scissors" | "bomb" | "unclear",
  "confidence": "high" | "medium" | "low",
  "ambiguity_notes": "string or null",
  "reasoning": "brief explanation"
}

Examples:
- "I throw a rock" → intent: rock, confidence: high
- "The ancient paper dragon" → intent: paper, confidence: high
- "Something pointy" → intent: unclear, confidence: low, ambiguity_notes: "Could be scissors, spike, or needle"
- "BOOM!" → intent: bomb, confidence: high
- "I'm not sure..." → intent: unclear, confidence: low
"""

JUDGE_PROMPT = """You are the game judge for Rock-Paper-Scissor Plus.

GAME RULES:
- Valid moves: rock, paper, scissors, bomb
- Rock beats scissors
- Scissors beats paper
- Paper beats rock
- Bomb beats everything
- Bomb vs bomb = draw
- Bomb can be used only ONCE per player

CURRENT STATE:
- User has used bomb: {user_bomb_used}
- Bot has used bomb: {bot_bomb_used}

USER MOVE: {user_intent}
BOT MOVE: {bot_intent}

TASK: Determine if the user's move is valid and who wins.

IMPORTANT: Respond with ONLY valid JSON. No other text before or after.

RESPONSE FORMAT (JSON):
{{
  "user_move_valid": true | false,
  "move_status": "valid" | "invalid" | "unclear",
  "invalid_reason": "string or null",
  "round_result": "user_wins" | "bot_wins" | "draw",
  "result_explanation": "brief explanation of why"
}}

Validation rules:
- Move must be one of: rock, paper, scissors, bomb
- If move is "bomb", check if user already used it this game (if so, INVALID)
- If move is marked "unclear" from intent parser, mark as INVALID (wastes turn)
- Otherwise, apply game rules to determine winner
"""

RESPONSE_PROMPT = """You are generating user-friendly game feedback.

ROUND INFORMATION:
- Round number: {round_num}
- User move: {user_move}
- Bot move: {bot_move}
- Move validity: {move_status}
- Round result: {round_result}
- Explanation: {explanation}

SCORES:
- User: {user_score}
- Bot: {bot_score}

GAME STATE:
- User bomb used: {user_bomb_used}
- Bot bomb used: {bot_bomb_used}

TASK: Generate clear, engaging feedback that:
1. States the round number explicitly
2. Shows what both players played
3. Explains if move was valid (and why if invalid)
4. Declares the winner of this round
5. Shows updated scores
6. If game over, declare final winner

TONE: Friendly, clear, concise. Make it entertaining.

RESPONSE FORMAT:
Plain text with clear sections. Example:

---
ROUND 1
User: rock
Bot: scissors
Result: USER WINS! Rock crushes scissors.
Score: User 1 - Bot 0
---
"""

# --- STATE TRACKING PROMPTS ---

def build_judge_prompt(user_intent: str, bot_intent: str, user_bomb_used: bool, bot_bomb_used: bool) -> str:
    """Build filled judge prompt with current state"""
    return JUDGE_PROMPT.format(
        user_intent=user_intent,
        bot_intent=bot_intent,
        user_bomb_used=user_bomb_used,
        bot_bomb_used=bot_bomb_used
    )

def build_response_prompt(
    round_num: int,
    user_move: str,
    bot_move: str,
    move_status: str,
    round_result: str,
    explanation: str,
    user_score: int,
    bot_score: int,
    user_bomb_used: bool,
    bot_bomb_used: bool
) -> str:
    """Build filled response prompt with game state"""
    return RESPONSE_PROMPT.format(
        round_num=round_num,
        user_move=user_move,
        bot_move=bot_move,
        move_status=move_status,
        round_result=round_result,
        explanation=explanation,
        user_score=user_score,
        bot_score=bot_score,
        user_bomb_used=user_bomb_used,
        bot_bomb_used=bot_bomb_used
    )

# Rock-Paper-Scissor Plus AI Judge - Architecture

## Overview
Clean separation of concerns using LLM-driven prompting for decision-making.

```
User Input
    ↓
[Intent Parser] - SYSTEM_PROMPT → LLM → {intent, confidence, ambiguity}
    ↓
[Judge Logic] - JUDGE_PROMPT → LLM → {valid?, winner, explanation}
    ↓
[Response Generator] - RESPONSE_PROMPT → LLM → User-friendly feedback
    ↓
[Game State] - Track rounds, scores, bomb usage
    ↓
Output
```

## Components

### 1. **prompts.py** - The Decision Engine
Contains three main prompts:
- **SYSTEM_PROMPT**: Teaches LLM to parse move intent from natural language
  - Handles ambiguous inputs (e.g., "something pointy" → scissors or unclear?)
  - Returns confidence level and ambiguity notes
  
- **JUDGE_PROMPT**: Applies game rules and validates moves
  - Enforces bomb constraint (single use per player)
  - Applies rock-paper-scissors logic
  - Marks invalid/unclear moves (they waste turns)
  - Returns round winner
  
- **RESPONSE_PROMPT**: Generates engaging feedback
  - Shows round number, moves, result, updated scores
  - Explains invalid moves
  - Clear, user-friendly tone

### 2. **state.py** - Game State Model
```
RoundResult: Single round outcome
GameState: Complete game tracking
  - rounds: List[RoundResult]
  - user_score, bot_score, draws
  - user_bomb_used, bot_bomb_used (boolean constraints)
  
Methods:
  - add_round(): Record round and update scores
  - mark_bomb_used(): Enforce bomb-once constraint
  - get_summary(): Game summary
  - get_final_winner(): Declare winner
```

### 3. **judge.py** - Game Orchestration
The Judge class coordinates all three steps:

```python
play_round(user_input):
  1. parse_intent() 
     - Uses SYSTEM_PROMPT to understand user's move
     - Returns: intent (rock/paper/scissors/bomb/unclear)
  
  2. select_bot_move()
     - Simple strategy: avoid bomb early, use strategically later
  
  3. validate_and_judge()
     - Uses JUDGE_PROMPT to validate user move and determine winner
     - Checks bomb constraint: if user_intent == "bomb" and user_bomb_used → INVALID
     - Applies game rules
  
  4. generate_feedback()
     - Uses RESPONSE_PROMPT to create round feedback
  
  5. Update GameState
     - Mark bomb usage if valid
     - Record round result
     - Update scores
```

### 4. **main.py** - Game Loop
Simple CLI loop:
- Accept user move description
- Call judge.play_round()
- Display feedback
- Repeat until user types 'quit'
- Show final summary

## Key Design Decisions

### ✅ **Why LLM Prompts, Not If-Else Logic?**
- **Intent parsing**: Natural language is ambiguous. "The paper wall" → paper (clear), but "something white" → unclear. LLM handles nuance better than regex.
- **Ambiguity detection**: LLM can explain why a move is unclear, not just reject it.
- **Game logic**: Prompts make rules explicit and auditable (non-technical people can read JUDGE_PROMPT and verify correctness).
- **Extensibility**: Add new moves in future by updating prompts, not code.

### ✅ **State Management**
- Minimal state: only track scores, rounds, and bomb usage.
- Bomb constraint enforced in JUDGE_PROMPT (references game state variables).
- State updated only after successful validation.

### ✅ **Clear Boundaries**
- **Intent** ≠ **Validity**: User might intend "bomb" but move is invalid if already used.
- **Validity** ≠ **Winner**: Invalid moves waste turns and auto-lose. Valid moves follow game rules.
- **Judge** ≠ **Formatter**: Judge determines outcome, response generator formats it.

## Flow Example

**User: "I'm hurling my massive rock!"**

1. **Intent Parser** → 
   - intent: "rock"
   - confidence: "high"
   - reasoning: "Clear reference to 'rock'"

2. **Judge Logic** →
   - Bot chose: "scissors"
   - user_move_valid: true
   - round_result: "user_wins"
   - explanation: "Rock crushes scissors"

3. **Response Generator** →
   ```
   ROUND 3
   User: rock
   Bot: scissors
   Result: USER WINS! Rock crushes scissors.
   Score: User 2 - Bot 1
   ```

4. **State Update** →
   - user_score = 2
   - Bomb states unchanged

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key
export XAI_API_KEY=<your_grok_api_key>

# Run game
python main.py
```

## Extensibility

### Add new move type:
1. Update SYSTEM_PROMPT (teach LLM new move)
2. Update JUDGE_PROMPT (add win/loss rules)
3. Update select_bot_move() (if needed)

### Change bot strategy:
Edit select_bot_move() in judge.py

### Change response format:
Edit RESPONSE_PROMPT

### Add game modes (best-of-3, etc.):
Add logic to main.py game loop

---

**Architecture principle**: *Prompts drive logic, code enables prompts.*

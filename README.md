# Rock-Paper-Scissor Plus AI Judge

An LLM-driven game judge that interprets natural language moves and adjudicates Rock-Paper-Scissor Plus matches using prompt engineering instead of hardcoded game logic.

## Architecture Overview

The system uses **three specialized prompts** in a pipeline architecture:

```
User Input → [Intent Parser] → [Game Judge] → [Feedback Generator] → User
```

### Core Components

- **`prompts.py`** - The three LLM prompts that drive all decision-making
- **`judge.py`** - Minimal orchestration code coordinating the three-stage pipeline
- **`state.py`** - Simple game state tracking (scores, bomb usage, round history)
- **`main.py`** - CLI game loop

## Prompt Design Philosophy

### Why This Structure?

The system uses **separation of concerns** with three distinct prompts rather than one monolithic prompt:

#### 1. **Intent Parser (SYSTEM_PROMPT)**
```
User Input → Structured Intent
"I throw a rock" → {"intent": "rock", "confidence": "high", ...}
```

**Why separate?**
- Natural language is ambiguous - users might say "boulder", "stone", "the hard one"
- Parsing intent separately allows us to mark ambiguous inputs as `unclear` early
- Different temperature (0.7) encourages creative interpretation while remaining grounded
- Single responsibility: understand user intent, nothing more

**Key design choices:**
- Explicit JSON schema with enum-like values ensures consistent parsing
- Confidence levels help downstream components handle uncertainty
- Examples in the prompt ground the LLM's understanding without over-constraining it

#### 2. **Game Judge (JUDGE_PROMPT)**
```
User Intent + Bot Move + Game State → Validation + Winner
{"intent": "rock"} + "paper" + state → {"round_result": "bot_wins", ...}
```

**Why separate?**
- Game rules validation requires precise logic (bomb usage tracking, move validity)
- Lower temperature (0.2) ensures consistent, deterministic rule application
- State-aware prompting prevents invalid moves (e.g., using bomb twice)
- Separates "what did they mean?" from "is this legal and who wins?"

**Key design choices:**
- Explicit rule listing prevents hallucination of game mechanics
- State injection via `.format()` makes the LLM stateful without fine-tuning
- Double braces `{{}}` escape JSON examples in the prompt template
- Structured output ensures reliable downstream processing

#### 3. **Feedback Generator (RESPONSE_PROMPT)**
```
Round Results + Scores → Engaging Narrative
{"round_result": "bot_wins", ...} → "Round 1: Bot wins! Paper covers rock."
```

**Why separate?**
- User experience requires natural, engaging language
- Higher temperature (0.8) encourages varied, entertaining responses
- Separates "truth" (judge's decision) from "presentation" (how we tell the user)
- Allows personality tuning without affecting game logic correctness

**Key design choices:**
- Plain text output (not JSON) for natural reading experience
- Explicit formatting requirements in prompt ensure consistent UI
- Scores and state included to generate contextual commentary

## Failure Cases Considered

### 1. **Ambiguous Input**
- **Problem**: User says "something sharp" - could mean scissors, knife, or unclear
- **Solution**: Intent parser marks as `unclear`, judge invalidates move, bot wins by default
- **Tested**: See [EXAMPLES.md](EXAMPLES.md) - Example 3

### 2. **Illegal Bomb Reuse**
- **Problem**: User tries to use bomb twice in one game
- **Solution**: Game state tracked in Python, injected into judge prompt, LLM validates
- **Tested**: See [EXAMPLES.md](EXAMPLES.md) - Example 4

### 3. **JSON Parsing Failures**
- **Problem**: LLM wraps JSON in markdown code blocks or adds commentary
- **Solution**: Robust extraction logic strips markdown fences and finds JSON boundaries
- **Implementation**: See `judge.py` lines 40-60 and 108-135

### 4. **Model Output Variations**
- **Problem**: Different models format responses differently (plain JSON vs markdown)
- **Solution**: Multi-stage extraction: try ````json`, then `````, then raw content
- **Fallback**: If parsing fails entirely, return safe default (move invalid, bot wins)

### 5. **Template Injection Issues**
- **Problem**: JSON examples in prompts use `{}` which `.format()` interprets as placeholders
- **Solution**: Escape all literal braces in prompt templates with `{{}}`
- **Fix applied**: prompts.py lines 60-66 (discovered during debugging)

### 6. **Model Deprecation**
- **Problem**: Original model `mixtral-8x7b-32768` was decommissioned
- **Solution**: Graceful error handling + easy model swapping (single line change)
- **Current model**: `llama-3.3-70b-versatile` for judge logic

## What Would I Improve Next?

### Short-term Improvements

1. **Retry Logic with Exponential Backoff**
   - Current: API failures crash the round
   - Better: Retry transient errors, degrade gracefully on repeated failures

2. **Prompt Caching**
   - Current: System prompts sent on every request
   - Better: Use Groq's prompt caching to reduce latency and cost

3. **Confidence-Based UX**
   - Current: Low confidence moves still processed
   - Better: Ask user for clarification when confidence < medium
   ```python
   if intent_data['confidence'] == 'low':
       clarify = input(f"Did you mean {intent_data['intent']}? (y/n): ")
   ```

4. **Structured Output API**
   - Current: Manual JSON extraction with fallbacks
   - Better: Use Groq's structured output feature (JSON mode) to guarantee valid JSON

### Medium-term Improvements

5. **Few-Shot Learning from Game History**
   - Inject previous rounds into prompts to teach the LLM user-specific patterns
   - Example: If user consistently says "smash" for rock, learn that pattern

6. **Bot Strategy Intelligence**
   - Current: Random bot moves
   - Better: LLM-driven bot that analyzes user patterns
   ```python
   def select_bot_move(self, user_history):
       # Analyze user's past 5 moves, predict next move, counter it
   ```

7. **Multi-Language Support**
   - Add language detection in intent parser
   - Support moves in multiple languages ("piedra", "pierre", "石")

8. **Streaming Feedback**
   - Current: Wait for full response before showing feedback
   - Better: Stream tokens for more responsive UX

### Long-term Improvements

9. **Fine-tuned Judge Model**
   - Train a small, fast model specifically for game judging
   - Benefits: Lower latency, lower cost, better consistency
   - Dataset: Generate 10k synthetic game rounds with GPT-4

10. **Voice Input**
    - Add speech-to-text for spoken moves
    - Especially valuable for ambiguous intent parsing

11. **Multiplayer & Tournament Mode**
    - Track multiple players, ELO ratings
    - Let users compete against different bot personalities

12. **Prompt Versioning & A/B Testing**
    - Track which prompt versions yield better user satisfaction
    - Metrics: Move clarity rate, user engagement, game completion rate

## Installation & Usage

```bash
# Setup
python -m venv myenv
myenv\Scripts\activate
pip install -r requirements.txt

# Configure API key
echo GROQ_API_KEY=your_key_here > .env

# Run
python main.py
```

## Design Validation

The three-prompt architecture was validated through:
- **Edge case testing** (see EXAMPLES.md)
- **Real gameplay** showing robust intent parsing
- **Debugging session** that revealed and fixed template escaping bugs

The separation of concerns proved valuable: when the judge prompt had syntax errors (unescaped braces), only that component needed fixes. The intent parser and feedback generator continued working correctly.

## Key Takeaway

**Prompt engineering is software engineering.** The same principles apply:
- Separation of concerns (three prompts vs. one)
- Single responsibility (each prompt has one job)
- Defensive programming (fallbacks for parsing failures)
- State management (explicit state injection)
- Testing (documented examples in EXAMPLES.md)

This project demonstrates that with careful prompt design, you can build complex stateful systems where the LLM handles the "business logic" while minimal glue code handles orchestration and state.

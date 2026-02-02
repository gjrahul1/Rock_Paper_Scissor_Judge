# Rock-Paper-Scissor Plus - Example Scenarios

## Scenario 1: Clear, Valid Move
**User Input:** "I throw a rock!"

**Expected Flow:**
1. Intent Parser → intent: "rock", confidence: "high"
2. Bot chooses (e.g.) "paper"
3. Judge → user_move_valid: true, round_result: "bot_wins"
4. Feedback:
```
---
ROUND 1
User: rock
Bot: paper
Result: BOT WINS! Paper covers rock.
Score: User 0 - Bot 1
---
```

---

## Scenario 2: Ambiguous Move
**User Input:** "Something pointy..."

**Expected Flow:**
1. Intent Parser → intent: "unclear", confidence: "low"
   - ambiguity_notes: "Could refer to scissors, spike, needle, or pin"
2. Judge → move_status: "unclear", round_result: "bot_wins"
   - invalid_reason: "Move too ambiguous"
3. Feedback:
```
---
ROUND 2
User: unclear
Bot: rock
Status: INVALID - Ambiguous move
Reason: Could not determine clear intent. Move wastes turn.
Result: BOT WINS by default (unclear move wastes turn).
Score: User 0 - Bot 2
---
```

---

## Scenario 3: Bomb First Time (Valid)
**User Input:** "I detonate a bomb!"

**Expected Flow:**
1. Intent Parser → intent: "bomb", confidence: "high"
2. Bot chooses (e.g.) "scissors"
3. Judge → user_move_valid: true, round_result: "user_wins"
4. State update → user_bomb_used: true
5. Feedback:
```
---
ROUND 3
User: bomb
Bot: scissors
Result: USER WINS! Bomb beats everything!
Score: User 1 - Bot 1
Note: User bomb used!
---
```

---

## Scenario 4: Bomb Second Time (Invalid - Constraint Violation)
**User Input:** "Another bomb!"

**Expected Flow:**
1. Intent Parser → intent: "bomb", confidence: "high"
2. Judge (with user_bomb_used=true) → user_move_valid: false
   - invalid_reason: "Bomb already used this game"
3. Feedback:
```
---
ROUND 4
User: bomb
Bot: rock
Status: INVALID
Reason: You already used your bomb! Only one bomb per game.
Result: BOT WINS (invalid move wastes turn).
Score: User 1 - Bot 2
---
```

---

## Scenario 5: Bomb vs Bomb (Draw)
**User Input:** "I'm using my bomb!"
**Bot Move:** bomb

**Expected Flow:**
1. Intent Parser → intent: "bomb"
2. Judge → user_move_valid: true, round_result: "draw"
3. State → both user_bomb_used and bot_bomb_used = true
4. Feedback:
```
---
ROUND 5
User: bomb
Bot: bomb
Result: DRAW! Both bombs explode - mutual destruction!
Score: User 1 - Bot 2 (Draw: 1)
Both bombs now spent!
---
```

---

## Scenario 6: Invalid Word (Not a Move)
**User Input:** "I choose pizza"

**Expected Flow:**
1. Intent Parser → intent: "unclear", confidence: "low"
   - ambiguity_notes: "Pizza is not a valid move"
2. Judge → move_status: "invalid", invalid_reason: "Not a recognized move"
3. Feedback:
```
---
ROUND 6
User: pizza (invalid)
Bot: scissors
Status: INVALID
Reason: 'Pizza' is not a valid move. Valid moves: rock, paper, scissors, bomb.
Result: BOT WINS (invalid move wastes turn).
Score: User 1 - Bot 3
---
```

---

## Full Game Example

**Turns:**
1. User: "Rock!" → rock vs rock → Draw
2. User: "I fold the paper around scissors" → paper vs paper → Draw
3. User: "Pointy thing" → unclear → Bot wins
4. User: "Bomb!" → bomb vs rock → User wins (bomb beats all)
5. User: "Another bomb" → bomb (invalid, already used) → Bot wins
6. User: "Scissors!" → scissors vs paper → User wins

**Final Score:**
```
GAME SUMMARY
============
Rounds played: 6
User wins: 2
Bot wins: 3
Draws: 1

Bomb status:
- User used bomb: true
- Bot used bomb: false

FINAL RESULT: BOT WINS! (3 - 2)
```

---

## Test Cases for Validation

| User Input | Expected Intent | Expected Status | Why |
|---|---|---|---|
| "rock" | rock | valid | Clear move |
| "The mighty paper" | paper | valid | Contextually clear |
| "s-c-i-s-s-o-r-s" | scissors | valid | Unambiguous despite format |
| "something sharp" | unclear | invalid | Could be scissors, spike, etc |
| "I'm not sure" | unclear | invalid | Explicit uncertainty |
| "boom!" | bomb | valid | Clear bomb reference |
| "fire bomb" | bomb | valid | Compound clearly means bomb |
| "I'm on fire" | unclear | invalid | Ambiguous (metaphor?) |
| "rock and roll" | unclear | invalid | Not a move reference |
| "123" | unclear | invalid | Not a move |
| "the ancient art of paper folding" | paper | valid | Contextually clear despite verbose |

---

## Design Validation Checklist

- [x] Intent understood correctly
- [x] Ambiguous moves marked as "unclear"
- [x] Bomb constraint enforced (single use)
- [x] Invalid moves waste turns
- [x] Game rules applied correctly
- [x] Round-by-round feedback clear and engaging
- [x] State properly tracked
- [x] Prompts drive decisions (not hardcoded if-else)

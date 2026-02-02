# Rock-Paper-Scissor Plus AI Judge - TODO

## Phase 1: Prompting & Architecture
- [x] Write SYSTEM PROMPT for intent understanding (parse user move)
- [x] Write JUDGE PROMPT for game logic validation
- [x] Write RESPONSE PROMPT for feedback generation
- [x] Design state model (current round, scores, bomb usage)

## Phase 2: Core Implementation
- [x] Setup project structure (main.py, prompts.py, state.py, judge.py)
- [x] Implement GameState class (track rounds, scores, bomb used)
- [x] Implement Intent Parser (uses LLM via system prompt)
- [x] Implement Judge Logic (uses LLM via judge prompt)
- [x] Implement Response Generator (uses LLM via response prompt)

## Phase 3: Integration & Testing
- [x] Create main game loop
- [x] Integrate all components cleanly
- [ ] Test with example moves (clear, ambiguous, invalid)
- [ ] Verify round-by-round output format
- [ ] Test bomb constraint enforcement

## Phase 4: Output & Polish
- [ ] Final testing across scenarios
- [x] Documentation of architecture
- [ ] Clear error messages and edge cases

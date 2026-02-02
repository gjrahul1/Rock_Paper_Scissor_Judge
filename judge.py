"""
Game Judge - coordinates intent parsing, logic validation, and response generation
Uses prompts to drive decision-making
"""
import json
from typing import Optional
from prompts import SYSTEM_PROMPT, build_judge_prompt, build_response_prompt
from state import GameState, RoundResult

class Judge:
    """Rock-Paper-Scissor Plus Judge"""
    
    def __init__(self, llm_client):
        """
        Initialize judge with LLM client
        llm_client: groq.Groq (Groq API)
        """
        self.llm = llm_client
        self.state = GameState()
    
    def parse_intent(self, user_input: str) -> dict:
        """
        Step 1: Use LLM to understand what move user intends
        Returns: {intent, confidence, ambiguity_notes, reasoning}
        """
        response = self.llm.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"User's move description: {user_input}"
                }
            ],
            temperature=0.7
        )
        
        try:
            content = response.choices[0].message.content.strip()
            
            # Extract JSON from markdown code blocks if present
            if "```json" in content:
                parts = content.split("```json")
                if len(parts) > 1:
                    content = parts[1].split("```")[0].strip()
            elif "```" in content:
                parts = content.split("```")
                if len(parts) > 2:
                    content = parts[1].strip()
            
            # Find JSON object boundaries
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            if start_idx != -1 and end_idx != -1:
                content = content[start_idx:end_idx+1]
            
            intent_data = json.loads(content)
            return intent_data
        except Exception:
            # Fallback if response isn't valid JSON
            return {
                "intent": "unclear",
                "confidence": "low",
                "ambiguity_notes": "Could not parse move description",
                "reasoning": "Error parsing LLM response"
            }
    
    def select_bot_move(self) -> str:
        """
        Bot selects a move (for now: random strategy)
        In future: could be smarter
        """
        import random
        
        # Simple bot strategy: avoid bomb early, use it strategically
        available = ["rock", "paper", "scissors"]
        if not self.state.bot_bomb_used and len(self.state.rounds) > 2:
            available.append("bomb")
        
        return random.choice(available)
    
    def validate_and_judge(self, user_intent_data: dict, bot_move: str) -> dict:
        """
        Step 2: Use LLM as judge to validate move and determine winner
        Returns: {user_move_valid, move_status, invalid_reason, round_result, result_explanation}
        """
        user_intent = user_intent_data.get("intent", "unclear")
        
        # Check if move was already unclear from intent parser
        if user_intent == "unclear":
            return {
                "user_move_valid": False,
                "move_status": "unclear",
                "invalid_reason": f"Ambiguous move: {user_intent_data.get('ambiguity_notes', 'Could not determine intent')}",
                "round_result": "bot_wins",
                "result_explanation": "Unclear moves waste the turn, bot wins by default"
            }
        
        judge_prompt = build_judge_prompt(
            user_intent=user_intent,
            bot_intent=bot_move,
            user_bomb_used=self.state.user_bomb_used,
            bot_bomb_used=self.state.bot_bomb_used
        )
        
        response = self.llm.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": judge_prompt
                }
            ],
            temperature=0.2  # Lower temp for consistent logic
        )
        
        try:
            content = response.choices[0].message.content.strip()
            
            # Extract JSON from markdown code blocks if present
            if "```json" in content:
                parts = content.split("```json")
                if len(parts) > 1:
                    content = parts[1].split("```")[0].strip()
            elif "```" in content:
                parts = content.split("```")
                if len(parts) > 1:
                    content = parts[1].split("```")[0].strip()
            
            # Find JSON object boundaries
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            if start_idx != -1 and end_idx != -1:
                content = content[start_idx:end_idx+1]
            
            judge_data = json.loads(content)
            return judge_data
        except Exception as e:
            # Return fallback instead of raising
            return {
                "user_move_valid": False,
                "move_status": "unclear",
                "invalid_reason": "Judge evaluation error",
                "round_result": "bot_wins",
                "result_explanation": "System error - move invalidated"
            }
    
    def generate_feedback(self, 
                         round_num: int,
                         user_move: str,
                         bot_move: str,
                         move_status: str,
                         round_result: str,
                         explanation: str) -> str:
        """
        Step 3: Use LLM to generate user-friendly feedback
        Returns: formatted round feedback
        """
        response_prompt = build_response_prompt(
            round_num=round_num,
            user_move=user_move,
            bot_move=bot_move,
            move_status=move_status,
            round_result=round_result,
            explanation=explanation,
            user_score=self.state.user_score,
            bot_score=self.state.bot_score,
            user_bomb_used=self.state.user_bomb_used,
            bot_bomb_used=self.state.bot_bomb_used
        )
        
        response = self.llm.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": response_prompt
                }
            ],
            temperature=0.8  # Higher for more engaging tone
        )
        
        return response.choices[0].message.content
    
    def play_round(self, user_input: str) -> tuple[str, bool]:
        """
        Execute one complete round:
        1. Parse intent
        2. Judge validity and winner
        3. Generate feedback
        4. Update state
        
        Returns: (feedback_text, game_continues)
        """
        round_num = len(self.state.rounds) + 1
        
        # Step 1: Parse intent
        intent_data = self.parse_intent(user_input)
        user_intent = intent_data.get("intent", "unclear")
        
        # Step 2: Select bot move
        bot_move = self.select_bot_move()
        
        # Step 3: Judge the round
        judge_data = self.validate_and_judge(intent_data, bot_move)
        
        move_status = judge_data.get("move_status", "unclear")
        round_result = judge_data.get("round_result", "draw")
        explanation = judge_data.get("result_explanation", "")
        
        # Track bomb usage
        if move_status == "valid":
            if user_intent == "bomb":
                self.state.mark_bomb_used("user")
            if bot_move == "bomb":
                self.state.mark_bomb_used("bot")
        
        # Step 4: Generate feedback
        feedback = self.generate_feedback(
            round_num=round_num,
            user_move=user_intent,
            bot_move=bot_move,
            move_status=move_status,
            round_result=round_result,
            explanation=explanation
        )
        
        # Step 5: Update game state
        result = RoundResult(
            round_num=round_num,
            user_move=user_intent,
            bot_move=bot_move,
            move_validity=move_status,
            winner=round_result,
            explanation=explanation
        )
        self.state.add_round(result)
        
        return feedback, True  # Game continues
    
    def get_game_summary(self) -> str:
        """Return final game summary and winner"""
        summary = self.state.get_summary()
        winner = self.state.get_final_winner()
        return summary + f"\nFINAL RESULT: {winner}"

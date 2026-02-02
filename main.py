"""
Rock-Paper-Scissor Plus AI Judge - Main Entry Point
"""
import os
from dotenv import load_dotenv
from groq import Groq
from judge import Judge

def main():
    """
    Main game loop
    """
    # Initialize Groq API client
    load_dotenv()  # Add this line
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable not set")
    
    client = Groq(api_key=api_key)
    judge = Judge(client)
    
    print("=" * 50)
    print("ROCK-PAPER-SCISSOR PLUS - AI JUDGE")
    print("=" * 50)
    print("\nRules:")
    print("- Valid moves: rock, paper, scissors, bomb")
    print("- Bomb beats everything (but can only be used ONCE)")
    print("- Rock beats scissors, scissors beats paper, paper beats rock")
    print("- Bomb vs bomb = draw")
    print("- Unclear/invalid moves waste your turn")
    print("\nType 'quit' to end the game\n")
    
    round_count = 0
    
    while True:
        round_count += 1
        print(f"\n--- ROUND {round_count} ---")
        
        user_input = input("Your move: ").strip()
        
        if user_input.lower() == "quit":
            print("\n" + "=" * 50)
            print("GAME ENDED")
            print("=" * 50)
            print(judge.get_game_summary())
            break
        
        if not user_input:
            print("Please enter a valid move description")
            round_count -= 1
            continue
        
        try:
            feedback, continues = judge.play_round(user_input)
            print("\n" + feedback)
            
            if not continues:
                print(judge.get_game_summary())
                break
                
        except Exception as e:
            print(f"Error processing move: {e}")
            print("Move invalidated. Bot wins this round.")
            round_count -= 1

if __name__ == "__main__":
    main()

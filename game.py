import google.generativeai as genai
import os
import ast
import random
from dotenv import load_dotenv

# --- Configuration and Setup ---

# Load environment variables (your GEMINI_API_KEY)
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY not found. Please create a .env file.")
    exit()

try:
    genai.configure(api_key=API_KEY)
except Exception as e:
    print(f"Error configuring Gemini API: {e}")
    exit()

# This is the prompt that instructs Gemini to be a "parser"
# It turns natural language questions into a list of numbers.
SYSTEM_PROMPT = """
You are a silent parser. You will receive a question from a user about a number.
The game's number range is from 1 to 64.
Your job is to return a Python-style list of all the numbers from 1 to 64 (inclusive) that satisfy the user's question.
ONLY return the list. Do not say anything else. Do not add 'python' or backticks.

Example 1:
User: Is your number greater than 60?
You: [61, 62, 63, 64]

Example 2:
User: Is the number even?
You: [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64]

Example 3:
User: Is the number 4?
You: [4]

Example 4:
User: Is the number a prime number?
You: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
"""

# Initialize the Gemini model
try:
    model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    print(f"Error initializing Gemini model: {e}")
    exit()


# --- Game Logic Class ---

class KrishnaAI:
    def __init__(self, gemini_model):
        self.model = gemini_model
        # The full range of numbers Krishna *could* be thinking of
        self.all_numbers_in_game = set(range(1, 65))
        # The set of numbers that are *still possible* given past answers
        self.possible_numbers = self.all_numbers_in_game.copy()
        self.question_count = 0

    def get_number_list_from_gemini(self, question_text):
        """
        Sends the user's question to Gemini and parses the response.
        Returns a set of numbers that match the question.
        """
        try:
            # Send the system prompt + user question to the API
            full_prompt = SYSTEM_PROMPT + f"\n\nUser: {question_text}\nYou:"
            response = self.model.generate_content(full_prompt)

            # Clean and parse the response text
            # ast.literal_eval is a safe way to evaluate a string as Python code
            # (e.g., "[1, 2, 3]" -> [1, 2, 3])
            parsed_list = ast.literal_eval(response.text.strip())

            if not isinstance(parsed_list, list):
                return None  # Gemini returned something other than a list

            # Return a set for efficient intersection calculations
            return set(parsed_list)

        except (ValueError, SyntaxError):
            print(f"[Debug: Gemini returned an invalid list: {response.text}]")
            return None
        except Exception as e:
            print(f"[Debug: Error calling Gemini API: {e}]")
            return None

    def get_krishna_answer(self, user_question):
        """
        The core game logic.
        1. Gets the set of "Yes" numbers from Gemini.
        2. Calculates the "No" numbers.
        3. Sees which group (Yes or No) is larger *within the current possible numbers*.
        4. Returns the answer and updates the possible number set.
        """
        self.question_count += 1

        # 1. Get the set of numbers that match the question (the "Yes" set)
        yes_set = self.get_number_list_from_gemini(user_question)

        if yes_set is None:
            # This happens if Gemini couldn't understand the question
            self.question_count -= 1  # Don't count a failed question
            return "I don't understand the question. Please rephrase it.", False

        # 2. The "No" set is everything else in the game
        no_set = self.all_numbers_in_game - yes_set

        # 3. Find the overlap with *currently possible* numbers
        valid_yes_options = self.possible_numbers.intersection(yes_set)
        valid_no_options = self.possible_numbers.intersection(no_set)

        # 4. Krishna's adversarial strategy:
        # He chooses the answer that leaves him with more options.
        # In case of a tie, he chooses randomly.
        if len(valid_yes_options) > len(valid_no_options):
            answer = "Yes."
            self.possible_numbers = valid_yes_options
        elif len(valid_no_options) > len(valid_yes_options):
            answer = "No."
            self.possible_numbers = valid_no_options
        else:
            # Tie-breaker: Randomly choose Yes or No
            if random.choice([True, False]):
                answer = "Yes."
                self.possible_numbers = valid_yes_options
            else:
                answer = "No."
                self.possible_numbers = valid_no_options

        # Game Over Condition:
        # The game ends ONLY if the user asks a specific number question (e.g., "Is it 5?")
        # AND the answer is "Yes".
        is_specific_guess = (len(yes_set) == 1)
        game_over = is_specific_guess and (answer == "Yes.")

        return answer, game_over


# --- Main Game Loop ---

def play_game():
    krishna = KrishnaAI(model)

    print("--- Krishna's Mind-Reading Game ---")
    print("Krishna (AI): I have thought of a number between 1 and 64.")
    print("Krishna (AI): You may ask me Yes/No questions to guess it.")
    print("Type 'quit' at any time to end the game.\n")

    while True:
        print(f"[Status: {len(krishna.possible_numbers)} possibilities remain.]\n")

        # Get user's question
        question = input("Madhumangal (You): ")

        if question.lower() in ['quit', 'exit']:
            print("\nKrishna (AI): Very well. Perhaps another time.")
            break

        # Get Krishna's answer
        answer, game_over = krishna.get_krishna_answer(question)

        print(f"Krishna (AI): {answer}")

        # Check for game end condition
        if game_over:
            print("\n" + "-" * 30)
            print("Krishna (AI): The game is over.")

            if len(krishna.possible_numbers) == 1:
                final_number = list(krishna.possible_numbers)[0]
                print(f"Krishna (AI): Correct! The number was indeed {final_number}.")
            else:
                 print("Krishna (AI): You got it!")

            print(f"Total questions asked: {krishna.question_count}")
            
            # Play again logic for CLI
            play_again = input("Play again? (y/n): ")
            if play_again.lower() == 'y':
                krishna = KrishnaAI(model)
                print("\n--- New Game ---\n")
                continue
            else:
                break


if __name__ == "__main__":
    play_game()
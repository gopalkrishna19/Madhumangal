import streamlit as st
import google.generativeai as genai
import os
import ast
import random
from dotenv import load_dotenv
import re  # <--- FIX 1: Import the regular expression library

# --- Configuration and Setup ---

# Load environment variables (your GEMINI_API_KEY)
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("Error: GEMINI_API_KEY not found. Please create a .env file.")
    st.stop()

try:
    genai.configure(api_key=API_KEY)
except Exception as e:
    st.error(f"Error configuring Gemini API: {e}")
    st.stop()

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
"""


# --- Game Logic Class ---

class KrishnaAI:
    def __init__(self, gemini_model):
        self.model = gemini_model
        # The full range of numbers Krishna *could* be thinking of
        self.all_numbers_in_game = set(range(1, 65))
        # The set of numbers that are *still possible* given past answers
        self.possible_numbers = self.all_numbers_in_game.copy()
        self.question_count = 0

    # <--- FIX 2: This entire function is updated to be more robust ---
    def get_number_list_from_gemini(self, question_text):
        """
        Sends the user's question to Gemini and parses the response.
        Returns a set of numbers that match the question.
        """
        try:
            full_prompt = SYSTEM_PROMPT + f"\n\nUser: {question_text}\nYou:"
            response = self.model.generate_content(full_prompt)

            # Instead of parsing the whole text, find the list within it.
            # This is more robust if the model adds "Sure!" or "Here's the list:"
            # re.DOTALL makes '.' match newlines, in case the list is multi-line
            match = re.search(r"\[.*\]", response.text.strip(), re.DOTALL)

            if not match:
                # If no list is found at all, then we can't parse it.
                print(f"[Debug: Gemini returned no list: {response.text}]")
                return None

            list_string = match.group(0)
            parsed_list = ast.literal_eval(list_string)

            if not isinstance(parsed_list, list):
                print(f"[Debug: Parsed object is not a list: {parsed_list}]")
                return None

            return set(parsed_list)

        except (ValueError, SyntaxError):
            # This now catches errors from ast.literal_eval(list_string)
            print(f"[Debug: Gemini returned an invalid list: {list_string}]")
            return None
        except Exception as e:
            print(f"[Debug: Error calling Gemini API: {e}]")
            return None

    # <--- END OF FIX 2 ---

    def get_krishna_answer(self, user_question):
        """
        The core game logic.
        Returns the answer ("Yes." or "No.") and a boolean (is_game_over).
        """
        self.question_count += 1

        yes_set = self.get_number_list_from_gemini(user_question)

        if yes_set is None:
            self.question_count -= 1  # Don't count a failed question
            return "I don't understand the question. Please rephrase it.", False

        no_set = self.all_numbers_in_game - yes_set

        valid_yes_options = self.possible_numbers.intersection(yes_set)
        valid_no_options = self.possible_numbers.intersection(no_set)

        # Krishna's adversarial strategy:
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


# --- Streamlit UI ---

st.title("Krishna's Mind-Reading Game")


# Function to initialize the Gemini model
# st.cache_resource ensures this runs only once.
@st.cache_resource
def load_gemini_model():
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        return model
    except Exception as e:
        st.error(f"Error initializing Gemini model: {e}")
        return None


model = load_gemini_model()
if model is None:
    st.stop()

# Initialize game state and chat history in Streamlit's session
if 'krishna_game' not in st.session_state:
    st.session_state.krishna_game = KrishnaAI(model)
    st.session_state.messages = [
        {"role": "assistant", "content": "I have thought of a number between 1 and 64."},
        {"role": "assistant", "content": "You may ask me Yes/No questions to guess it."}
    ]
    st.session_state.game_over = False

# Sidebar Stats
with st.sidebar:
    st.header("📊 Game Stats")
    if 'krishna_game' in st.session_state:
        st.metric("Questions Asked", st.session_state.krishna_game.question_count)
    else:
        st.write("Start the game to see stats.")

# Display existing chat messages
for message in st.session_state.messages:
    if message["role"] == "assistant":
        avatar = "Krishna.jpg"
    else:
        avatar = "Madhumangal.png"
        
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Main game input loop
# We disable the input if the game is over
if not st.session_state.game_over:
    if prompt := st.chat_input("Ask your question..."):
        # Add user's message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="Madhumangal.png"):
            st.markdown(prompt)

        # Get Krishna's response
        krishna_obj = st.session_state.krishna_game
        answer, is_over = krishna_obj.get_krishna_answer(prompt)

        # Add Krishna's message to chat
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant", avatar="Krishna.jpg"):
            st.markdown(answer)

        # Handle game over condition
        if is_over:
            st.session_state.game_over = True
            final_messages = []

            final_messages.append("The game is over.")

            if len(krishna_obj.possible_numbers) == 1:
                final_num = list(krishna_obj.possible_numbers)[0]
                final_messages.append(f"Correct! The number was indeed {final_num}.")
            else:
                final_messages.append("You got it!")

            final_messages.append(f"Total questions asked: {krishna_obj.question_count}")

            # Display final messages and add them to history
            with st.chat_message("assistant", avatar="Krishna.jpg"):
                for msg in final_messages:
                    st.markdown(msg)
                    st.session_state.messages.append({"role": "assistant", "content": msg})

            # Rerun the script to show the "Play Again" button
            st.rerun()

else:
    # Show "Play Again" button only when the game is over
    if st.button("Play Again?"):
        # Clear the game state and rerun the app
        del st.session_state.krishna_game
        del st.session_state.messages
        del st.session_state.game_over
        st.rerun()
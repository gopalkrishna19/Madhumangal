# 🐍 Krishna's Mind-Reading Game (Messenger Edition)

This is a Python web application that simulates a number-guessing game between Madhumangal (the user) and Krishna (the AI) in a messenger-style chat interface.

## The Game

The game logic is adversarial:
* **Range:** 1 to 64.
* **User (Madhumangal):** Asks Yes/No questions to guess the number.
* **AI (Krishna):** Does not pick a number at the start. Instead, he answers every question with "Yes" or "No" in a way that **maximizes the number of remaining possibilities**.
* **Interface:** The game is played in a chat window in your web browser, featuring avatars for Krishna and Madhumangal.

## How It Works

This application is built with **Streamlit** and the **Gemini API**.

1.  **Streamlit UI:** Streamlit provides the "messenger-like" chat bubbles and input box.
2.  **State Management:** Streamlit's `st.session_state` is used to keep track of the game's state (like the set of possible numbers and the chat history) across user interactions.
3.  **Gemini as a Parser:** When the user asks a question (e.g., "Is your number prime?"), the question is sent to the Gemini API.
4.  **Gemini's Role:** The API doesn't decide "Yes" or "No". Its *only* job is to parse the user's natural language question and return a Python list of numbers (from 1-64) that match it.
5.  **Adversarial Logic:** The Python script compares this list to its current set of possible numbers. It answers "Yes" or "No" based on which answer ("Yes" = numbers in the list, "No" = numbers *not* in the list) leaves a larger set of possibilities.
6.  **Game End:** The game ends ONLY when the user asks a specific question like "Is your number X?" and it is the correct answer (meaning Krishna is forced to say "Yes" and no other numbers are possible). The game then displays the total number of questions asked.

## 🚀 Setup & Installation

1.  **Clone or download** this repository (or just copy the files).
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Create your API Key:**
    * Go to [Google AI Studio](https://aistudio.google.com/app/apikey) and create a new API key.
4.  **Create a `.env` file:**
# 🐍 Krishna's Mind-Reading Game (Messenger Edition)

This is a Python web application that simulates a number-guessing game between Madhumangal (the user) and Krishna (the AI) in a messenger-style chat interface.

## The Game

The game logic is adversarial:
* **Range:** 1 to 64.
* **User (Madhumangal):** Asks Yes/No questions to guess the number.
* **AI (Krishna):** Does not pick a number at the start. Instead, he answers every question with "Yes" or "No" in a way that **maximizes the number of remaining possibilities**.
* **Interface:** The game is played in a chat window in your web browser, featuring avatars for Krishna and Madhumangal.

## How It Works

This application is built with **Streamlit** and the **Gemini API**.

1.  **Streamlit UI:** Streamlit provides the "messenger-like" chat bubbles and input box.
2.  **State Management:** Streamlit's `st.session_state` is used to keep track of the game's state (like the set of possible numbers and the chat history) across user interactions.
3.  **Gemini as a Parser:** When the user asks a question (e.g., "Is your number prime?"), the question is sent to the Gemini API.
4.  **Gemini's Role:** The API doesn't decide "Yes" or "No". Its *only* job is to parse the user's natural language question and return a Python list of numbers (from 1-64) that match it.
5.  **Adversarial Logic:** The Python script compares this list to its current set of possible numbers. It answers "Yes" or "No" based on which answer ("Yes" = numbers in the list, "No" = numbers *not* in the list) leaves a larger set of possibilities.
6.  **Game End:** The game ends ONLY when the user asks a specific question like "Is your number X?" and it is the correct answer (meaning Krishna is forced to say "Yes" and no other numbers are possible). The game then displays the total number of questions asked.

## 🚀 Setup & Installation

1.  **Clone or download** this repository (or just copy the files).
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Create your API Key:**
    * Go to [Google AI Studio](https://aistudio.google.com/app/apikey) and create a new API key.
4.  **Create a `.env` file:**
    * Create a file named `.env` in the same directory.
    * Add your API key to it like this:
      ```
      GEMINI_API_KEY=YOUR_API_KEY_HERE
      ```

## ▶️ How to Play

1.  Open your terminal in the project's directory.
2.  Run the following command:
    ```bash
    streamlit run app.py
    ```
3.  Streamlit will automatically open a new tab in your web browser.
4.  You can now chat with Krishna and play the game!

## ☁️ Deployment (How to Host)

You asked about **GitHub Pages**, but since this is a Python application that requires a server to run the AI logic and securely handle your API key, **GitHub Pages (which is for static sites) will not work directly.**

The best (and free) way to host this application is using **Streamlit Community Cloud**, which integrates directly with GitHub.

### Steps to Deploy:

1.  **Push this code to GitHub:**
    *   Create a new repository on GitHub.
    *   Push your code (including `app.py`, `requirements.txt`, and the images) to it.
    *   *Note: The `.gitignore` file I created will ensure your `.env` file (with your secret key) is NOT uploaded. This is important for security.*

2.  **Sign up for Streamlit Cloud:**
    *   Go to [share.streamlit.io](https://share.streamlit.io/).
    *   Sign in with your GitHub account.

3.  **Deploy the App:**
    *   Click **"New app"**.
    *   Select your GitHub repository (`MadhuMangal`).
    *   Select the branch (usually `main`) and the main file path (`app.py`).
    *   Click **"Deploy!"**.

4.  **Add your API Key:**
    *   Once the app is deploying (or if it errors out), go to the app's **Settings** (three dots in the corner) -> **Secrets**.
    *   Add your secret in the TOML format:
        ```toml
        GEMINI_API_KEY = "your-actual-api-key-here"
        ```
    *   Save. The app will restart and work perfectly!
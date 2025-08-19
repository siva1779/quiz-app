import streamlit as st
from streamlit_option_menu import option_menu
import json
import os
import re
import random

CREDENTIALS_FILE = "users.json"
SOURCE_FILE = "questions.json"

def ensure_file_list(path):
    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump([], f, indent=4)
    else:
        try:
            with open(path, "r") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("Not a list")
        except (json.JSONDecodeError, ValueError):
            with open(path, "w") as f:
                json.dump([], f, indent=4)

ensure_file_list(CREDENTIALS_FILE)
ensure_file_list(SOURCE_FILE)

def load_users():
    with open(CREDENTIALS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def load_questions():
    with open(SOURCE_FILE, "r") as f:
        return json.load(f)

def save_questions(questions):
    with open(SOURCE_FILE, "w") as f:
        json.dump(questions, f, indent=4)

# --- Session State ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

if "page" not in st.session_state:
    st.session_state.page = "login"

if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = None

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}

def username_exists(username):
    users = load_users()
    return any(u["username"] == username for u in users)

def validate_login(username, password):
    users = load_users()
    return any(u["username"] == username and u["password"] == password for u in users)

# --- Sign Up Page ---
def sign_up():
    st.title("Sign Up")
    with st.form("sign_up_form"):
        new_username = st.text_input("Choose a Username")
        new_password = st.text_input("Choose a Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Sign Up")

        if submitted:
            if username_exists(new_username):
                st.error("Username already exists.")
            elif not re.match(r"^[A-Z][A-Za-z0-9]{3,}$", new_username):
                st.error("Username must start with a capital letter and be at least 4 characters long.")
            elif not re.match(r"^[A-Z](?=.*[!@#$%^&*])(?=.*[A-Za-z0-9]).{7,}$", new_password):
                st.error("Password must start with a capital letter, be at least 8 characters long, and contain at least one special character (!@#$%^&*).")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                users = load_users()
                users.append({"username": new_username, "password": new_password})
                save_users(users)
                st.success("Account created successfully! Please log in.")
                st.session_state.page = "login"
                st.rerun()

    if st.button("Back to Login"):
        st.session_state.page = "login"
        st.rerun()

# --- Login Page ---
def sign_in():
    st.title("Login")

    col1, col2 = st.columns([0.8, 0.2])
    with col2:
        if st.button("Sign Up"):
            st.session_state.page = "signup"
            st.rerun()

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            if validate_login(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

# --- Main Auth Logic ---
if not st.session_state.logged_in:
    if st.session_state.page == "login":
        sign_in()
    elif st.session_state.page == "signup":
        sign_up()
    st.stop()

# --- Sidebar Menu ---
with st.sidebar:
    menu_selection = option_menu(
        menu_title="Question control panel",
        options=["Create question", "View question", "Update question", "Delete question"],
        icons=["plus-circle", "eye", "pencil", "trash"]
    )

# --- Create Question ---
if menu_selection == "Create question":
    st.title("Create a New Question")

    if "option_count" not in st.session_state:
        st.session_state.option_count = 2

    if st.button("Add More Options"):
        if st.session_state.option_count < 15:
            st.session_state.option_count += 1

    with st.form("create_question_form"):
        question_text = st.text_area("Enter your question:")
        options = [st.text_input(f"Option {i+1}", key=f"opt_{i+1}") for i in range(st.session_state.option_count)]

        correct_answer = (
            st.selectbox("Select the correct answer", options, index=None, placeholder="Choose the correct answer")
            if all(options) and len(options) >= 2 else None
        )

        submitted = st.form_submit_button("Add Question")

    if submitted:
        if question_text and all(options) and correct_answer:
            all_questions = load_questions()
            new_question = {
                "question": question_text,
                "options": options,
                "answer": correct_answer
            }
            all_questions.append(new_question)
            save_questions(all_questions)
            st.success("Question added successfully!")
            st.session_state.option_count = 2
        else:
            st.error("Please fill all option fields and select the correct answer.")

# --- View Questions ---
elif menu_selection == "View question":
    st.title("Quiz Questions")
    all_questions = load_questions()

    if not all_questions:
        st.warning("No questions available yet.")
    else:
        if st.session_state.quiz_questions is None:
            st.session_state.quiz_questions = random.sample(all_questions, min(10, len(all_questions)))

        random_questions = st.session_state.quiz_questions

        with st.form("quiz_form"):
            user_answers = {}
            for idx, q in enumerate(random_questions):
                st.write(f"**Q{idx + 1}: {q['question']}**")
                user_answers[idx] = st.radio("Choose one:", options=q["options"], key=f"q{idx}", index=None)
                st.markdown("---")
            submitted = st.form_submit_button("Submit")

        if submitted:
            st.session_state.quiz_submitted = True
            st.session_state.quiz_answers = user_answers
            score = sum(1 for idx, q in enumerate(random_questions) if user_answers[idx] == q["answer"])
            st.success(f"Your Score: {score} / {len(random_questions)}")

        # Show correct answers after submission
        if st.session_state.quiz_submitted:
            st.subheader("Correct Answers")
            for idx, q in enumerate(random_questions):
                user_ans = st.session_state.quiz_answers.get(idx)
                if user_ans == q["answer"]:
                    st.markdown(f" **Q{idx+1}: Correct!** Your answer: `{user_ans}`")
                else:
                    st.markdown(f" **Q{idx+1}: Wrong** — Your answer: `{user_ans}` | Correct answer: `{q['answer']}`")

        if st.button("Reset Questions"):
            st.session_state.quiz_questions = None
            st.session_state.quiz_submitted = False
            st.session_state.quiz_answers = {}
            st.rerun()

# --- Update Question ---
elif menu_selection == "Update question":
    st.title("Update a Question")
    all_questions = load_questions()
    if not all_questions:
        st.warning("No questions available to update.")
    else:
        question_list = [q["question"] for q in all_questions]
        selected_q = st.selectbox("Select a question to update:", question_list)

        if selected_q:
            q_index = question_list.index(selected_q)
            question_data = all_questions[q_index]

            with st.form("update_question_form"):
                new_question = st.text_input("Question:", value=question_data["question"])
                new_options = []
                for i in range(len(question_data["options"])):  
                    new_options.append(st.text_input(f"Option {i + 1}", value=question_data["options"][i], key=f"update_opt_{i}"))

                new_answer = st.selectbox(
                    "Correct Answer",
                    new_options,
                    index=new_options.index(question_data["answer"])
                )

                submitted = st.form_submit_button("Update Question")

            if submitted:
                all_questions[q_index] = {
                    "question": new_question,
                    "options": new_options,
                    "answer": new_answer
                }
                save_questions(all_questions)
                st.success("Question updated successfully!")

# --- Delete Question ---
elif menu_selection == "Delete question":
    st.title("Delete a Question")
    all_questions = load_questions()
    if not all_questions:
        st.warning("No questions available to delete.")
    else:
        question_list = [q["question"] for q in all_questions]
        selected_q = st.selectbox("Select a question to delete:", question_list)

        if selected_q:
            q_index = question_list.index(selected_q)
            if st.button("Delete"):
                all_questions.pop(q_index)
                save_questions(all_questions)
                st.success("Question deleted successfully!")


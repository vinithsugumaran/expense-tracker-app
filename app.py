import streamlit as st
import pandas as pd
import os
import hashlib
from datetime import datetime
USERS_FILE = "users.csv"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USERS_FILE):
        return pd.read_csv(USERS_FILE)
    else:
        return pd.DataFrame(columns=["Username", "Password"])

def save_user(username, password):
    users = load_users()
    hashed = hash_password(password)
    new_user = pd.DataFrame([[username, hashed]], columns=["Username", "Password"])
    users = pd.concat([users, new_user], ignore_index=True)
    users.to_csv(USERS_FILE, index=False)

def authenticate(username, password):
    users = load_users()
    hashed = hash_password(password)
    match = users[(users["Username"] == username) & (users["Password"] == hashed)]
    return not match.empty
from phonics_module import run_phonics
from finance_module import run_finance
from qa_module import run_qa
from task_module import run_tasks

st.set_page_config(page_title="Family AI Companion", layout="centered")
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🔐 Login / Register")

    option = st.radio("Choose Option", ["Login", "Register"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if option == "Register":
        if st.button("Create Account"):
            save_user(username, password)
            st.success("Account created! Please login.")

    if option == "Login":
        if st.button("Login"):
            if authenticate(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()
    # 🔓 Logout Button
col1, col2 = st.columns([8, 1])
with col2:
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

st.write(f"👋 Welcome, {st.session_state.username}")
st.markdown("""
<style>
.big-title {
    font-size:30px !important;
    font-weight:bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="big-title">👨‍👩‍👧 Family AI Companion</p>', unsafe_allow_html=True)

menu = st.sidebar.selectbox(
    "Choose a Module",
    ["Phonics Teacher", "Finance Analyzer", "QA Assistant", "Task Manager", "Expense Tracker"]
)

# PHONICS
if menu == "Phonics Teacher":
    st.header("👶 Phonics Teacher")

    letters = st.text_input("Enter 3 letters separated by comma (e.g., s,a,t)")

    if st.button("Start Blending"):
        if letters:
            letter_list = [l.strip().lower() for l in letters.split(",")]

            if len(letter_list) == 3:
                word = "".join(letter_list)
                st.success(f"Blending: {letter_list[0]} - {letter_list[1]} - {letter_list[2]} → {word}")

                guess = st.text_input("What word do these letters make?")
                if guess:
                    if guess.lower() == word:
                        st.success("🎉 Correct! Great blending!")
                    else:
                        st.error(f"Correct word is: {word}")
            else:
                st.error("Please enter exactly 3 letters.")

# FINANCE
elif menu == "Finance Analyzer":
    st.header("💰 Finance Analyzer")

    income = st.number_input("Monthly Income", min_value=0.0)
    expenses = st.number_input("Monthly Expenses", min_value=0.0)
    investments = st.number_input("Monthly Investments", min_value=0.0)

    if st.button("Analyze"):
        savings = income - (expenses + investments)
        st.write(f"Monthly Savings: {savings}")

        if savings < 0:
            st.error("⚠ You are overspending!")
        elif savings < income * 0.2:
            st.warning("Try increasing savings rate.")
        else:
            st.success("Great financial discipline 👍")

# QA
elif menu == "QA Assistant":
    st.header("💻 QA Assistant")

    requirement = st.text_input("Enter requirement")

    if st.button("Generate Test Cases"):
        if requirement:
            st.write("### Generated Test Cases")
            st.write(f"1. Verify '{requirement}' works correctly.")
            st.write(f"2. Verify invalid input handling for '{requirement}'.")
            st.write("3. Verify boundary values.")
            st.write("4. Verify empty input.")
            st.write("5. Verify performance under load.")

# TASK MANAGER
elif menu == "Task Manager":
    st.header("📝 Task Manager")

    if "tasks" not in st.session_state:
        st.session_state.tasks = []

    new_task = st.text_input("Enter new task")

    if st.button("Add Task"):
        if new_task:
            st.session_state.tasks.append(new_task)
            st.success("Task added!")

    if st.session_state.tasks:
        st.write("### Your Tasks")
        for i, task in enumerate(st.session_state.tasks):
            st.write(f"{i+1}. {task}")

 # ================= EXPENSE TRACKER =================

FILE_NAME = f"{st.session_state.username}_expenses.csv"

# Load data
if os.path.exists(FILE_NAME):
    df = pd.read_csv(FILE_NAME)
else:
    df = pd.DataFrame(columns=["Date", "Category", "Amount"])

# Input Section
col1, col2, col3 = st.columns(3)

with col1:
    date = st.date_input("Date", datetime.today())
with col2:
    category = st.text_input("Category")
with col3:
    amount = st.number_input("Amount", min_value=0.0)

if st.button("Add Expense"):
    if category and amount > 0:
        new_row = pd.DataFrame([[date, category, amount]],
                               columns=["Date", "Category", "Amount"])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(FILE_NAME, index=False)
        st.success("Expense Saved Successfully!")
        st.rerun()

# Display Section
if not df.empty:
    df["Date"] = pd.to_datetime(df["Date"])

    st.subheader("📋 All Expenses")
    st.dataframe(df)

    # Monthly Filter
    st.subheader("📅 Monthly Analysis")
    selected_month = st.selectbox(
        "Select Month",
        sorted(df["Date"].dt.to_period("M").astype(str).unique())
    )

    monthly_df = df[df["Date"].dt.to_period("M").astype(str) == selected_month]

    st.write("### Monthly Expenses Table")
    st.dataframe(monthly_df)

    # Category Summary
    category_summary = monthly_df.groupby("Category")["Amount"].sum()

    st.write("### 📊 Pie Chart")
    st.pyplot(category_summary.plot.pie(autopct="%1.1f%%").figure)

    st.write("### 📈 Bar Chart")
    st.bar_chart(category_summary)

    # Trend Line
    st.write("### 📉 Expense Trend Over Time")
    trend = df.groupby("Date")["Amount"].sum()
    st.line_chart(trend)

    # Savings Estimate
    st.subheader("💡 Savings Estimator")
    monthly_income = st.number_input("Enter Monthly Income", min_value=0.0)

    if monthly_income > 0:
        total_monthly_expense = monthly_df["Amount"].sum()
        savings = monthly_income - total_monthly_expense

        st.write(f"Total Expense: {total_monthly_expense}")
        st.write(f"Estimated Savings: {savings}")

        if savings < 0:
            st.error("⚠ You are overspending this month!")
        else:
            st.success("Good financial control 👍")
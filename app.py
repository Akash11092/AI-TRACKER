import streamlit as st
import pandas as pd
import hashlib
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import random

# --- Helpers ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    try:
        return pd.read_csv("users.csv")
    except:
        return pd.DataFrame(columns=["email", "password"])

def save_user(email, password):
    df = load_users()
    df = pd.concat([df, pd.DataFrame([[email, password]], columns=["email", "password"])], ignore_index=True)
    df.to_csv("users.csv", index=False)

def load_expenses():
    try:
        return pd.read_csv("expenses.csv")
    except:
        return pd.DataFrame(columns=["date", "amount", "category", "description"])

def save_expense(date, amount, category, description):
    df = load_expenses()
    new_row = pd.DataFrame([[date, amount, category, description]], columns=["date","amount","category","description"])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv("expenses.csv", index=False)

def smart_suggestions():
    df = load_expenses()
    if len(df) < 3:
        st.info("Add more expenses to get suggestions.")
        return
    k = min(3, len(df))
    kmeans = KMeans(n_clusters=k, random_state=42)
    df["amount"] = pd.to_numeric(df["amount"])
    df['cluster'] = kmeans.fit_predict(df[['amount']])
    cluster_means = df.groupby('cluster')['amount'].mean()
    max_cluster = cluster_means.idxmax()
    high_expenses = df[df['cluster']==max_cluster]
    st.warning("High spending suggestions:")
    for _, row in high_expenses.iterrows():
        st.write(f"{row['category']} : ₹{row['amount']} on {row['description']}")

# --- Session State ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_email = ""

# --- App UI ---
st.title("💰 AI Personal Finance Tracker")

users = load_users()

auth_mode = st.sidebar.selectbox("Mode", ["Login", "Sign Up"])

if auth_mode == "Sign Up":
    st.subheader("Sign Up")
    new_email = st.text_input("Email", key="signup_email")
    new_password = st.text_input("Password", type="password", key="signup_password")
    signup_btn = st.button("Sign Up")
    if signup_btn:
        if new_email in users['email'].values:
            st.error("Email already registered.")
        else:
            otp = random.randint(1000,9999)
            st.info(f"Your OTP (for testing, no email) is: {otp}")
            user_otp = st.text_input("Enter OTP", key="signup_otp")
            verify_btn = st.button("Verify OTP")
            if verify_btn:
                if user_otp == str(otp):
                    save_user(new_email, hash_password(new_password))
                    st.success("Sign Up successful! Please login now.")
                else:
                    st.error("Invalid OTP.")

elif auth_mode == "Login":
    if not st.session_state.logged_in:
        st.subheader("Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        login_btn = st.button("Login")
        if login_btn:
            user = users[(users['email']==email) & (users['password']==hash_password(password))]
            if not user.empty:
                st.session_state.logged_in = True
                st.session_state.user_email = email
                st.success(f"Welcome {email}!")
            else:
                st.error("Invalid email or password.")
    else:
        st.success(f"Welcome back, {st.session_state.user_email}!")
        
        # --- Expense Tracker ---
        st.subheader("Add Expense")
        with st.form(key="expense_form"):
            date = st.date_input("Date")
            amount = st.number_input("Amount (₹)", min_value=0)
            category = st.selectbox("Category", ["Food","Transport","Shopping","Bills","Others"])
            description = st.text_input("Description")
            submit_expense = st.form_submit_button("Add Expense")
            if submit_expense:
                save_expense(str(date), amount, category, description)
                st.success("Expense added successfully!")

        st.subheader("Your Expenses")
        expenses_df = load_expenses()
        st.dataframe(expenses_df)

        st.subheader("AI Smart Suggestions")
        smart_suggestions()

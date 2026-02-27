import streamlit as st
import pandas as pd
import plotly.express as px
import os

# 1. INITIAL SETUP
st.set_page_config(page_title="PerformX AI", page_icon="🏆", layout="wide")

# ---------------- DATA PERSISTENCE ----------------
CSV_FILE = "kpi_data.csv"

def initialize_data():
    """Requirement: KPI data ingestion and processing"""
    if not os.path.exists(CSV_FILE):
        # Generating 20 sample employees for a clean initial view
        data = {
            "employee": [f"Staff_{i}" for i in range(1, 21)],
            "sales": [70, 150, 85, 120, 95, 140, 60, 110, 130, 80, 125, 90, 145, 75, 115, 100, 135, 65, 105, 155],
            "deliveries": [80, 95, 70, 85, 90, 100, 65, 88, 92, 75, 80, 78, 98, 72, 85, 82, 94, 68, 86, 105],
            "customer_rating": [4.2, 4.9, 3.8, 4.5, 4.0, 4.8, 3.5, 4.3, 4.6, 3.9, 4.4, 4.1, 4.7, 3.7, 4.2, 4.0, 4.6, 3.6, 4.3, 5.0],
            "attendance": [95, 99, 88, 92, 90, 97, 85, 94, 96, 89, 93, 91, 98, 87, 95, 90, 96, 86, 92, 100],
            "role_type": ["Sales", "Sales", "Operations", "Sales", "Support", "Sales", "Operations", "Support", "Sales", "Operations", "Sales", "Support", "Sales", "Operations", "Support", "Sales", "Sales", "Operations", "Support", "Sales"]
        }
        pd.DataFrame(data).to_csv(CSV_FILE, index=False)
    return pd.read_csv(CSV_FILE)

# ---------------- GAMIFICATION LOGIC ----------------
def apply_gamification(df):
    """Requirement: Gamification mechanics (points, badges, levels)"""
    def calc_score(row):
        # Weighted KPI scores
        w = {"Sales": [0.5, 0.1, 0.3, 0.1], "Support": [0.1, 0.2, 0.6, 0.1]}.get(row['role_type'], [0.3, 0.3, 0.3, 0.1])
        return (row['sales']*w[0] + row['deliveries']*w[1] + (row['customer_rating']*20)*w[2] + row['attendance']*w[3])

    df['score'] = df.apply(calc_score, axis=1).round(1)
    # Level assignments
    df['level'] = df['score'].apply(lambda x: "🏆 Elite" if x > 85 else "🔥 Pro" if x > 70 else "⭐️ Rising" if x > 55 else "🌱 Beginner")
    # Badge assignments
    df['badge'] = df.apply(lambda r: "🥇 Customer Hero" if r['customer_rating'] > 4.7 else "🚀 Sales Ninja" if r['sales'] > 130 else "🛠 Consistent", axis=1)
    return df

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = initialize_data()

st.session_state.df = apply_gamification(st.session_state.df)
df = st.session_state.df

# ---------------- LOGIN SYSTEM ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None

if not st.session_state.logged_in:
    st.title("🔐 PerformX AI Login")
    col1, _ = st.columns([1, 2])
    with col1:
        user = st.text_input("Username (admin or user)")
        pw = st.text_input("Password (admin123 or user123)", type="password")
        if st.button("Login"):
            if user == "admin" and pw == "admin123":
                st.session_state.logged_in, st.session_state.role = True, "admin"
                st.rerun()
            elif user == "user" and pw == "user123":
                st.session_state.logged_in, st.session_state.role = True, "user"
                st.rerun()
            else: st.error("Invalid credentials")
    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.title(f"👤 {st.session_state.role.upper()} PORTAL")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

# ---------------- MAIN DASHBOARD ----------------
st.title("🏆 Gamified Performance Feedback Agent")
st.markdown("---")

tabs = st.tabs(["📊 Performance Overview", "🏅 Interactive Leaderboard", "⚙️ Management"])
# --- TAB 1: OVERVIEW & NUDGES ---
with tabs[0]:
    c1, c2, c3 = st.columns([1, 1, 2])
    emp_name = c1.selectbox("Select Employee Profile", df['employee'])
    emp_stats = df[df['employee'] == emp_name].iloc[0]
    
    c2.metric("Performance Level", emp_stats['level'])
    
    # Requirement: Personalized nudge generation
    with c3:
        st.subheader("💡 AI Nudge")
        if emp_stats['score'] < 75:
            st.info(f"Action Plan: Hey {emp_name}, focusing on customer feedback could boost your score to the next level! +10 points for every 5-star rating.")
        else:
            st.success(f"Action Plan: Excellent work! You've maintained your '{emp_stats['badge']}' badge. Share your tips with the team!")

    st.markdown("### 📈 Team Productivity & Scores")
    
    # IMPROVED CLEAN GRAPH
    # Sorting by score for a cleaner bar sequence
    graph_df = df.sort_values(by="score", ascending=False).head(20) 
    
    fig = px.bar(
        graph_df,
        x='employee',
        y='score',
        text='score',
        color='level',
        template="plotly_white",
        color_discrete_map={
            "🏆 Elite": "#636EFA", "🔥 Pro": "#00CC96", 
            "⭐️ Rising": "#EF553B", "🌱 Beginner": "#7F7F7F"
        }
    )
    
    fig.update_traces(textposition='outside')
    fig.update_layout(
        xaxis_tickangle=-45,
        xaxis_title="Employees",
        yaxis_title="Overall Score",
        showlegend=True,
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)

# --- TAB 2: LEADERBOARD ---
with tabs[1]:
    st.header("🏅 Global Leaderboard")
    leaderboard = df.sort_values('score', ascending=False)[['employee', 'score', 'level', 'badge', 'role_type']]
    st.dataframe(leaderboard.reset_index(drop=True), use_container_width=True)

# --- TAB 3: ADMIN CONTROLS ---
with tabs[2]:
    if st.session_state.role == "admin":
        st.header("⚙️ Admin KPI Management")
        edit_target = st.selectbox("Select Employee to Update", df['employee'])
        row = df[df['employee'] == edit_target].iloc[0]
        
        with st.form("update_form"):
            new_sales = st.number_input("Update Sales Volume", value=int(row['sales']))
            new_rating = st.slider("Update Customer Rating", 1.0, 5.0, float(row['customer_rating']))
            if st.form_submit_button("Sync KPI Data"):
                idx = df[df['employee'] == edit_target].index[0]
                st.session_state.df.at[idx, 'sales'] = new_sales
                st.session_state.df.at[idx, 'customer_rating'] = new_rating
                st.session_state.df.to_csv(CSV_FILE, index=False)
                st.success("KPIs Synced Successfully!")
                st.rerun()
    else:
        st.warning("⚠️ Access Denied: Admin privileges required for data modification.")
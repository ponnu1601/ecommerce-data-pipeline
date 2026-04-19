import streamlit as st
import sys
import os

st.set_page_config(
    page_title="E-Commerce Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        [data-testid="stSidebar"] {display: none;}
        [data-testid="collapsedControl"] {display: none;}
        .block-container {
            padding-top: 4rem;
            padding-left: 1rem;
            padding-right: 1rem;
            padding-bottom: 1rem;
        }
        .stApp {
            background-color: #1a1a1a;
        }
        section.main > div {
            height: auto !important;
            overflow-y: auto !important;
        }
        [data-testid="stHorizontalBlock"] > div:first-child {
            background-color: #202020;
            border-right: 1px solid #333;
            padding: 1rem;
            min-height: 100vh;
        }
        [data-testid="stHorizontalBlock"] > div:nth-child(2) {
            background-color: #252525;
            padding: 1rem 2rem;
            min-height: 100vh;
        }
        [data-testid="stHorizontalBlock"] > div:first-child button p {
            font-size: 20px !important;
        }
        [data-testid="stVerticalBlock"],
        [data-testid="stElementContainer"],
        [data-testid="stMarkdown"],
        [data-testid="stMarkdownContainer"] {
            background-color: transparent !important;
        }
        [data-testid="column"] {
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        .kpi-card {
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .kpi-card:hover {
            transform: translateY(-4px);
            border-color: #555 !important;
        }
        div[data-baseweb="input"] {
            background-color: transparent !important;
            border: none !important;
        }
        div[data-baseweb="base-input"] {
            background-color: transparent !important;
            border: none !important;
        }
        input[aria-label=""] {
            background-color: transparent !important;
        }
        [data-testid="stChatInput"] {
            background-color: #111 !important;
        }
        [data-testid="stChatInputTextArea"] {
            background-color: #111 !important;
        }
        [data-testid="stBottom"] {
            background-color: #111 !important;
        }
        [data-testid="stBottom"] > div {
            background-color: #111 !important;
        }
        .st-emotion-cache-jchovf {
            background-color: #111 !important;
        }
        .st-emotion-cache-1wp6n47 {
            background-color: #111 !important;
        }
    </style>
""", unsafe_allow_html=True)

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if "page" not in st.session_state:
    st.session_state["page"] = "Summary"

left, right = st.columns([1.2, 4])

with left:
    st.markdown("<p style='font-size:30px; font-weight:600; color:#fff; margin-bottom:8px;'>📦 E-Commerce</p>", unsafe_allow_html=True)
    st.divider()
    for label, icon in [
        ("Summary", "📊"),
        ("Forecasting", "📈"),
        ("Anomaly Monitor", "🚨"),
        ("AI Assistant", "🤖")
    ]:
        is_active = st.session_state["page"] == label
        if st.button(f"{icon} {label}", key=label, use_container_width=True,
                     type="primary" if is_active else "secondary"):
            st.session_state["page"] = label
            st.rerun()

with right:
    page = st.session_state["page"]
    if page == "Summary":
        from views.summary import show
        show()
    elif page == "Forecasting":
        from views.forecasting import show
        show()
    elif page == "Anomaly Monitor":
        from views.anomaly import show
        show()
    elif page == "AI Assistant":
        from views.ai_assistant import show
        show()
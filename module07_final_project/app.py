# app.py
# Author: Mateus De Mesquita

import streamlit as st

from agent import SupportChatbot
from database import (
    all_holdings,
    all_players,
    approve_request,
    create_tables,
    player_names,
    reject_request,
    set_player_price,
    shares_by_player,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import HardwoodTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page. A $ is escaped so Streamlit does not read it as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Hardwood Exchange")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file a position change."
)

if "bot" not in st.session_state:
    tools = HardwoodTools(DB_FILE)
    st.session_state.bot = SupportChatbot("Dunk", INSTRUCTIONS, tools, KeywordModel())
bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    user_message = st.chat_input(
        "Ask Dunk about a player's price, a holding, or a position change"
    )
    if user_message:
        with st.spinner("Dunk is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")
    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {number}: {request['holding_id']} "
            f"to {request['new_value']} shares"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Holdings")
    st.dataframe(all_holdings(DB_FILE))

    st.subheader("Players")
    st.dataframe(all_players(DB_FILE))

    st.subheader("Shares held by player")
    st.dataframe(shares_by_player(DB_FILE))

    st.subheader("Set a player's price")
    with st.form("price"):
        name = st.selectbox("Player", player_names(DB_FILE))
        price = st.number_input("New price per share", min_value=0.01, step=0.01)
        if st.form_submit_button("Save"):
            set_player_price(DB_FILE, name, float(price))
            st.session_state.notice = f"{name} is now {price:.2f} play dollars a share."
            st.rerun()

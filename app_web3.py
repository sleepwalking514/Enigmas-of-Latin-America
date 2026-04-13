import streamlit as st
from haiguitangAgent import TurtleSoupAgent
# PK and Leaderboard modes are disabled for the Latin America solo experience
# from haiguitangAgent.Agent.PlayerAgent import PlayerAgent
# from haiguitangAgent.Agent.Agent_leaderboard import TurtleSoupLeaderboardAgent

# Clear session_state on first page load
if "initialized" not in st.session_state:
    st.session_state.clear()
    st.session_state.initialized = True

if "agent" not in st.session_state:
    st.session_state.agent = TurtleSoupAgent()
agent = st.session_state.agent

st.set_page_config(
    page_title="Enigmas of Latin America",
    page_icon="🌎",
    layout="centered"
)

st.title("🌎 Enigmas of Latin America")
st.caption("Uncover the hidden truths behind mysterious stories from Latin American history and culture.")

# ---------- Solo Mode ----------
def solo_mode():
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Welcome to **Enigmas of Latin America**! I'll present you with a mysterious story rooted in Latin American history or culture. Your job is to ask Yes/No questions to uncover the hidden truth. Ready? Just type a keyword (e.g. *Aztec*, *Maya*, *gold*) or say **start** to begin!"
        })

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question or type a keyword to start..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.spinner("Thinking..."):
            try:
                response = agent.chat(prompt)["message"]
            except Exception as e:
                response = f"Error: {str(e)}"
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)

    # Story / Known Info / Hint buttons
    story_key = "show_story_solo"
    info_key = "show_info_solo"
    button_container = st.container()
    with button_container:
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📖 Story Background", key="btn_story_solo"):
                st.session_state[story_key] = not st.session_state.get(story_key, False)
        with col2:
            if st.button("💡 Known Clues", key="btn_info_solo"):
                st.session_state[info_key] = not st.session_state.get(info_key, False)
        with col3:
            hints_left = agent.get_hint_chances()
            has_story = agent.memory.get_story() is not None
            hint_label = f"🔮 Hint ({hints_left}/2)"
            if st.button(hint_label, key="btn_hint_solo", disabled=(not has_story or hints_left <= 0)):
                st.session_state["pending_hint"] = True
                st.rerun()
    # Handle pending hint request
    if st.session_state.get("pending_hint", False):
        del st.session_state["pending_hint"]
        hint_prompt = "Give me a hint."
        st.session_state.messages.append({"role": "user", "content": hint_prompt})
        with st.spinner("Thinking..."):
            try:
                response = agent.chat(hint_prompt)["message"]
            except Exception as e:
                response = f"Error: {str(e)}"
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
    if st.session_state.get(story_key, False):
        with st.expander("📖 Story Background", expanded=True):
            story = agent.memory.get_story() or "No story yet."
            st.markdown(story)
    if st.session_state.get(info_key, False):
        with st.expander("💡 Known Clues", expanded=True):
            known_info = agent.memory.get_user_known_info() or "No clues yet."
            st.markdown(known_info)

solo_mode()

# ---------- PK Mode (disabled) ----------
# def pk_mode():
#     pass

# ---------- Leaderboard Mode (disabled) ----------
# def leaderboard_mode():
#     pass

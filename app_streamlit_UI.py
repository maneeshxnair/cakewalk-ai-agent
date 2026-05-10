import streamlit as st
from importlib import import_module
import time

agent = import_module("phase7_app_adaptive")

st.set_page_config(page_title="CakeWalk Assistant")

st.title("CakeWalk Customer Support Assistant")
st.caption("WhatsApp-style prototype for cake enquiries, orders, delivery and refund support")

# Initialize agent once
if "agent_initialized" not in st.session_state:
    agent.initialize_app()
    agent.reset_memory()
    st.session_state.agent_initialized = True

# Initialize messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Reset button should be BEFORE chat input
if st.button("Reset Conversation"):
    agent.reset_memory()
    st.session_state.messages = []
    st.session_state.agent_initialized = False
    st.rerun()

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input should come near the end
user_input = st.chat_input("Type customer message...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    start_time = time.time()

    try:
        response = agent.handle_query(user_input)
        latency = time.time() - start_time
        agent.log_event(user_input, response, latency)

    except Exception as e:
        latency = time.time() - start_time
        response = "Sorry, something went wrong. Please try again or contact the shop."
        agent.log_event(user_input, response, latency, error=str(e))

    st.session_state.messages.append({"role": "assistant", "content": response})

    st.rerun()
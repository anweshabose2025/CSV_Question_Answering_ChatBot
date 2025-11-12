# streamlit run 1-streamlit_app.py
# python=3.10

import streamlit as st  # type: ignore
from langchain_experimental.agents.agent_toolkits import create_csv_agent  # type: ignore
from langchain.agents.agent_types import AgentType  # type: ignore
from langchain_groq import ChatGroq  # type: ignore

# Page config
st.set_page_config(page_title="LangChain: Chat with Excel", page_icon="🦜")
st.title("🦜 LangChain: Chat with Excel")

# Sidebar: API key input
api_key = st.sidebar.text_input(label="🔑 Groq API Key", type="password")
if not api_key:
    st.warning("⚠️ Please enter your GROQ API Key to continue.")
    st.stop()

# Sidebar: CSV file upload
uploaded_file = st.sidebar.file_uploader("📁 Upload a CSV file", type="csv")
if not uploaded_file:
    st.warning("⚠️ Please upload a CSV file to continue.")
    st.stop()

# Initialize LLM
llm = ChatGroq(groq_api_key=api_key, model_name="llama-3.3-70b-versatile") # dont use any other model, it will give parsing error.

# Create agent for querying CSV
csv_path = f"temp_{uploaded_file.name}"
with open(csv_path, "wb") as f:
    f.write(uploaded_file.getbuffer())

agent = create_csv_agent(
    llm,csv_path,allow_dangerous_code=True,verbose=True,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    handle_parsing_errors=True)

# Initialize or reset chat history
if "messages" not in st.session_state or st.sidebar.button("🧹 Clear chat history"):
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you with your CSV file?"}]

# Display chat history
for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).write(msg["content"])

# Chat input
user_query = st.chat_input("💬 Ask anything about the uploaded CSV...")
if user_query:
    st.session_state["messages"].append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    try:
        response = agent.invoke({"input": user_query})
        final_response = response.get("output", "🤔 Sorry, I couldn't find an answer.")
    except Exception as e:
        final_response = f"❌ Error: {str(e)}"

    st.session_state["messages"].append({"role": "assistant", "content": final_response})
    st.chat_message("assistant").write(final_response)
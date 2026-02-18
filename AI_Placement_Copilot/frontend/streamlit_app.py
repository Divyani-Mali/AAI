import streamlit as st
import sys
import os
import uuid
import PyPDF2
from typing import List, Dict, Any

# Ensure backend can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.graph import app
from backend.state import AgentState
from langchain_core.messages import HumanMessage, AIMessage

# --- Configuration ---
st.set_page_config(
    page_title="AI Placement Copilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Helper Functions ---
def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""
    if "resume_skills" not in st.session_state:
        st.session_state.resume_skills = []
    if "weak_skills" not in st.session_state:
        st.session_state.weak_skills = []
    if "missing_skills" not in st.session_state:
        st.session_state.missing_skills = []
    if "dsa_solved" not in st.session_state:
        st.session_state.dsa_solved = 0
    if "dsa_topics_solved" not in st.session_state:
        st.session_state.dsa_topics_solved = set()
    if "interview_history" not in st.session_state:
        st.session_state.interview_history = []
    if "last_plan" not in st.session_state:
        st.session_state.last_plan = ""

def extract_text_from_file(uploaded_file):
    text = ""
    try:
        if uploaded_file.name.endswith('.pdf'):
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                text += page.extract_text() or ""
        elif uploaded_file.name.endswith('.txt'):
            text = uploaded_file.read().decode("utf-8")
    except Exception as e:
        st.error(f"Error reading file: {e}")
    return text

def run_agent(input_text: str, intent_hint: str = None):
    """
    Runs the LangGraph agent with the given input and syncs state.
    """
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    
    # Construct the state payload
    current_state = {
        "messages": [{"role": "user", "content": input_text}],
        "resume_text": st.session_state.resume_text,
        # Pass other context if needed, though memory saver should handle persistence across turns
        # "weak_skills": st.session_state.weak_skills 
    }
    
    # If we want to guide the agent (optional, graph handles routing usually)
    # But relying on graph router is best.
    
    with st.chat_message("user"):
        st.markdown(input_text)
    
    st.session_state.messages.append({"role": "user", "content": input_text})

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Stream the response
            events = app.stream(current_state, config=config, stream_mode="values")
            
            for event in events:
                if "messages" in event:
                    # Get the last message from the event
                    last_msg = event["messages"][-1]
                    if isinstance(last_msg, AIMessage) or (isinstance(last_msg, dict) and last_msg.get("role") == "assistant"):
                        content = last_msg.content if isinstance(last_msg, AIMessage) else last_msg.get("content")
                        if content:
                            full_response = content # In 'values' mode, we might get the accumulated state or updates
                            message_placeholder.markdown(full_response)
                
                # Update local session state with any extracted data from the graph state
                if "resume_skills" in event:
                    st.session_state.resume_skills = event.get("resume_skills", [])
                if "weak_skills" in event:
                     # Accumulate or replace? Agent logic usually replaces or appends.
                     # For simplicity, let's trust the agent state.
                    st.session_state.weak_skills = event.get("weak_skills", [])
                if "missing_skills" in event:
                    st.session_state.missing_skills = event.get("missing_skills", [])
                    
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            return full_response
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            return "Error occurred."

# --- UI Sections ---

def render_sidebar():
    st.sidebar.title("AI Placement Copilot")
    st.sidebar.markdown("---")
    
    options = [
        "Chat Assistant",
        "Resume Analysis", 
        "DSA Practice", 
        "HR Mock Interview", 
        "Study Plan",
        "Progress Tracker"
    ]
    
    selection = st.sidebar.radio("Navigation", options)
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"Session ID: {st.session_state.thread_id[:8]}...")
    
    if st.sidebar.button("Clear History"):
        st.session_state.messages = []
        st.rerun()
        
    return selection

def render_chat():
    st.title("💬 AI Assistant")
    
    # Display history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # Input
    if prompt := st.chat_input("Ask me anything about placement prep..."):
        run_agent(prompt)

def render_resume():
    st.title("📄 Resume Analysis")
    
    uploaded_file = st.file_uploader("Upload your Resume (PDF/TXT)", type=['pdf', 'txt'])
    
    if uploaded_file:
        text = extract_text_from_file(uploaded_file)
        if text:
            st.session_state.resume_text = text
            st.success("Resume uploaded successfully!")
            
            with st.expander("View Extracted Text"):
                st.text(text[:1000] + "...")
                
            if st.button("Analyze Resume"):
                run_agent("Please analyze my uploaded resume for a Software Engineer role.")
                
    else:
        st.info("Please upload a resume to get started.")
        
    # Display extracted skills if available
    if st.session_state.resume_skills:
        st.subheader("Detected Skills")
        st.write(", ".join(st.session_state.resume_skills))

def render_dsa():
    st.title("🧩 DSA Practice")
    
    topic = st.selectbox("Select Topic", ["Arrays", "Strings", "LinkedList", "Trees", "Graph", "DP", "Backtracking"])
    
    if st.button("Get Question"):
        run_agent(f"Give me a medium difficulty practice question on {topic}.")
        
    st.markdown("---")
    if st.button("Mark Last Question as Solved"):
        st.session_state.dsa_solved += 1
        st.session_state.dsa_topics_solved.add(topic)
        st.balloons()
        st.success(f"Great job! Total solved: {st.session_state.dsa_solved}")

def render_hr():
    st.title("👔 HR Mock Interview")
    st.markdown("Simulate a behavioral interview. Type 'Start Interview' to begin.")
    
    # Re-use chat interface pattern but scoped? 
    # For now, we can use the main chat or a specific input. 
    # Let's keep it simple and use a local input for this section to differentiate context, 
    # but still route through the main agent.
    
    # Display relevant history (filtered for HR context implies we need to track context)
    # For this implementation, we'll just show the main chat log or a subset.
    # To keep it clean, let's just use the main run_agent which appends to main history.
    
    for msg in st.session_state.messages[-5:]: # Show last few context messages
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Your answer..."):
        run_agent(prompt)

def render_planning():
    st.title("📅 Adaptive Study Plan")
    
    if st.button("Generate/Update Study Plan"):
        run_agent("Create a 1-week study plan based on my weak areas.")
    
    if st.session_state.last_plan:
        st.markdown(st.session_state.last_plan)

def render_progress():
    st.title("📈 Progress Tracker")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("DSA Questions Solved", st.session_state.dsa_solved)
    
    with col2:
        st.metric("Topics Covered", len(st.session_state.dsa_topics_solved))
        
    with col3:
        skill_count = len(st.session_state.resume_skills)
        st.metric("Skills Identified", skill_count)
        
    if st.session_state.weak_skills:
        st.subheader("Weak Areas to Improve")
        for skill in st.session_state.weak_skills:
            st.error(skill)
            
    if st.session_state.missing_skills:
        st.subheader("Missing Critical Skills")
        for skill in st.session_state.missing_skills:
            st.warning(skill)

# --- Main App Logic ---
def main():
    init_session_state()
    selection = render_sidebar()
    
    if selection == "Chat Assistant":
        render_chat()
    elif selection == "Resume Analysis":
        render_resume()
    elif selection == "DSA Practice":
        render_dsa()
    elif selection == "HR Mock Interview":
        render_hr()
    elif selection == "Study Plan":
        render_planning()
    elif selection == "Progress Tracker":
        render_progress()

if __name__ == "__main__":
    main()

import sys
import os
import uuid

# Ensure backend can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.graph import app
from backend.state import AgentState
from langchain_core.messages import AIMessage

# Simulate session state
session_state = {
    "thread_id": str(uuid.uuid4()),
    "resume_text": "Sample resume text for testing.",
    "resume_skills": [],
    "weak_skills": [],
    "missing_skills": [],
    "messages": [] 
}

def run_agent_simulation(input_text: str):
    print(f"\n--- User: {input_text} ---")
    config = {"configurable": {"thread_id": session_state["thread_id"]}}
    
    # Construct the state payload EXACTLY as in streamlit_app.py
    current_state = {
        "messages": [{"role": "user", "content": input_text}],
        "resume_text": session_state["resume_text"],
    }
    
    try:
        events = app.stream(current_state, config=config, stream_mode="values")
        
        full_response = ""
        for event in events:
            if "messages" in event:
                last_msg = event["messages"][-1]
                # Logic from streamlit_app.py
                if isinstance(last_msg, AIMessage) or (isinstance(last_msg, dict) and last_msg.get("role") == "assistant"):
                    content = last_msg.content if isinstance(last_msg, AIMessage) else last_msg.get("content")
                    if content:
                        full_response = content 
                        print(f"Assistant (Stream): {content[:50]}...")
            
            # Update local session state
            if "resume_skills" in event:
                session_state["resume_skills"] = event.get("resume_skills", [])
            # ... preserve other keys
                
        session_state["messages"].append({"role": "assistant", "content": full_response})
        print(f"Final Response: {full_response}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Test 1: General Chat
    if not run_agent_simulation("Hello, I am ready for placement prep."):
        sys.exit(1)
        
    # Test 2: Resume Analysis Intent
    if not run_agent_simulation("Analyze my resume"):
        sys.exit(1)
        
    # Test 3: DSA Question
    if not run_agent_simulation("Give me a DSA question on Arrays"):
        sys.exit(1)

    print("\nVerification Passed: Frontend logic is sound.")

import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.graph import app
from backend.state import AgentState

def test_resume_flow():
    print("Testing Resume Analysis Flow...")
    inputs = {
        "messages": [{"role": "user", "content": "Here is my resume. I am a software engineer."}],
        "resume_text": "Experienced Python Developer with 5 years of experience in Django and Flask.",
        "job_role": "Backend Developer"
    }
    
    config = {"configurable": {"thread_id": "1"}}
    
    # Run the graph
    result = app.invoke(inputs, config=config)
    
    print("Result keys:", result.keys())
    print("Last Message:", result["messages"][-1]["content"])

def test_dsa_flow():
    print("\nTesting DSA Flow...")
    inputs = {
        "messages": [{"role": "user", "content": "I want to practice DSA arrays."}],
    }
    config = {"configurable": {"thread_id": "2"}}
    
    result = app.invoke(inputs, config=config)
    print("DSA Result:", result["messages"][-1]["content"])

if __name__ == "__main__":
    try:
        test_resume_flow()
        test_dsa_flow()
        print("\nVerification Successful!")
    except Exception as e:
        print(f"\nVerification Failed: {e}")

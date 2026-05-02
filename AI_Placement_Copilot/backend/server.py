import os
import uvicorn
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import shutil

from backend.graph import app as graph_app
from backend.state import AgentState
from backend.utils.code_executor import execute_code
from backend.llm import get_llm
import shutil
import json

# Load static problems DB
PROBLEMS_DB = []
try:
    with open(os.path.join("backend", "data", "problems.json"), "r") as f:
        PROBLEMS_DB = json.load(f)
except Exception as e:
    print(f"Warning: Could not load problems.json: {e}")

def get_message_content(message):
    if hasattr(message, "content"):
        return message.content
    if isinstance(message, dict):
        return message.get("content", "")
    return str(message)

app = FastAPI(title="AI Placement Copilot API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ChatRequest(BaseModel):
    message: str
    thread_id: str
    intent: str = None

class ResumeAnalysisRequest(BaseModel):
    job_role: str = "Software Engineer"
    thread_id: str

class DSARequest(BaseModel):
    topic: str
    difficulty: str = "Medium"
    thread_id: str

class StudyPlanRequest(BaseModel):
    thread_id: str

class DSARunRequest(BaseModel):
    code: str
    language: str = "python"
    thread_id: str
    title: str

class DSASubmitRequest(BaseModel):
    code: str
    language: str = "python"
    thread_id: str
    title: str

class DSAHintRequest(BaseModel):
    thread_id: str
    title: str

class DSAReviewRequest(BaseModel):
    code: str
    language: str = "python"
    thread_id: str
    title: str

# API Endpoints
@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """
    General chat endpoint using the LangGraph agent.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [{"role": "user", "content": request.message}]}
    if request.intent:
        input_state["intent"] = request.intent
        
    try:
        result = graph_app.invoke(input_state, config=config)
        last_message = result["messages"][-1]
        content = get_message_content(last_message)
        
        if "Error" in content and len(content) < 200:
             # If it looks like a short error message, wrap it
             return {"response": f"Assistant Error: {content}"}

        return {"response": content}
    except Exception as e:
        return {"response": f"System Error: {str(e)}"}

@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...), thread_id: str = Form("default")):
    """
    Handles PDF/TXT upload, extracts text, and stores in state.
    """
    try:
        content = ""
        if file.filename.endswith(".pdf"):
            import PyPDF2
            # Save temporarily
            with open(f"temp_{file.filename}", "wb") as f:
                shutil.copyfileobj(file.file, f)
            
            with open(f"temp_{file.filename}", "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    content += page.extract_text()
            
            os.remove(f"temp_{file.filename}")
            
        elif file.filename.endswith(".txt"):
            content = (await file.read()).decode("utf-8")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
            
        # Update state with resume text
        config = {"configurable": {"thread_id": thread_id}}
        graph_app.update_state(config, {"resume_text": content})
        
        # Verify state
        state = graph_app.get_state(config)
        print(f"DEBUG: State after upload (thread {thread_id}): {state.values.get('resume_text')[:50]}...")
        
        return {"message": "Resume uploaded successfully", "text_preview": content[:200] + "..."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/resume/analyze")
async def analyze_resume(request: ResumeAnalysisRequest):
    """
    Triggers resume analysis node directly or via graph routing.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    
    # Check state before invoke
    current_state = graph_app.get_state(config)
    print(f"DEBUG: State before analyze (thread {request.thread_id}): {current_state.values.get('resume_text', 'EMPTY')[:50]}...")

    input_state = {"messages": [{"role": "user", "content": f"Analyze my resume for {request.job_role}"}]}
    
    try:
        result = graph_app.invoke(input_state, config=config)
        
        # Return structured data from state
        final_state = graph_app.get_state(config).values
        
        return {
            "resume_skills": final_state.get("resume_skills", []),
            "missing_skills": final_state.get("missing_skills", []),
            "weak_skills": final_state.get("weak_skills", []),
            "critique": get_message_content(result["messages"][-1])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dsa/problems")
async def get_all_problems():
    """Returns the full static list of DSA problems."""
    return {"problems": PROBLEMS_DB}

@app.post("/api/dsa/question")
async def get_dsa_question(request: DSARequest):
    """
    (Deprecated behavior but left to support pure random requests).
    Fetches a DSA question as structured JSON if from LLM, or selects a random one from DB.
    """
    import random
    
    # Filter DB by difficulty and topic if possible
    candidates = [p for p in PROBLEMS_DB if p.get("difficulty", "").lower() == request.difficulty.lower()]
    if request.topic and request.topic != "Random":
        candidates = [p for p in candidates if request.topic.lower() in p.get("topic", "").lower()]
        
    if not candidates:
        candidates = PROBLEMS_DB
        
    if candidates:
        return {"response": random.choice(candidates)}
        
    raise HTTPException(status_code=500, detail="Database empty.")

@app.post("/api/plan/generate")
async def generate_plan(request: StudyPlanRequest):
    """
    Generates a study plan.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [{"role": "user", "content": "Create a study plan based on my weak areas."}]}
    
    try:
        result = graph_app.invoke(input_state, config=config)
        return {"plan": get_message_content(result["messages"][-1])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/dsa/run")
async def run_dsa_code(request: DSARunRequest):
    """Executes code against sample test cases from the static DB."""
    question = next((p for p in PROBLEMS_DB if p["title"] == request.title), None)
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found in database.")
    
    sample_tests = question.get("sample_tests", [])
    method_name = question.get("method_name", "solution")
    result = execute_code(request.language, request.code, sample_tests, method_name=method_name)
    return result

@app.post("/api/dsa/submit")
async def submit_dsa_code(request: DSASubmitRequest):
    """Executes code against hidden test cases from the static DB and updates progress."""
    question = next((p for p in PROBLEMS_DB if p["title"] == request.title), None)
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found in database.")
    
    hidden_tests = question.get("hidden_tests", [])
    method_name = question.get("method_name", "solution")
    result = execute_code(request.language, request.code, hidden_tests, method_name=method_name)
    
    # Record history if passed
    if result.get("passed"):
        config = {"configurable": {"thread_id": request.thread_id}}
        state = graph_app.get_state(config).values
        history = state.get("dsa_history", [])
        history.append({
            "title": question.get("title"),
            "topic": question.get("topic"),
            "timestamp": "now"
        })
        graph_app.update_state(config, {"dsa_history": history, "progress_score": state.get("progress_score", 0) + 10})
        
    return result

@app.post("/api/dsa/hint")
async def get_dsa_hint(request: DSAHintRequest):
    """Retrieves the hint for the given static question."""
    question = next((p for p in PROBLEMS_DB if p["title"] == request.title), None)
    
    if not question:
        return {"hint": "No hint available for this problem."}
    
    return {"hint": question.get("hint", "Try thinking about the constraints.")}

@app.post("/api/dsa/review")
async def review_dsa_code(request: DSAReviewRequest):
    """AI analysis of the submitted code."""
    question = next((p for p in PROBLEMS_DB if p["title"] == request.title), None)
    if not question:
        return {"review": "Problem statement missing, cannot review."}
    
    llm = get_llm(temperature=0.3)
    prompt = f"""
    Problem: {question.get('problem_statement')}
    User Code:
    {request.code}
    
    Provide a code review including:
    1. Time Complexity
    2. Space Complexity
    3. Potential optimizations.
    Keep it concise.
    """
    try:
        response = llm.invoke(prompt)
        return {"review": get_message_content(response)}
    except Exception as e:
        return {"review": f"Error during review: {str(e)}"}


# Mount static files (Frontend)
# We assume frontend build or raw files are in 'frontend' directory
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="0.0.0.0", port=8000, reload=True)

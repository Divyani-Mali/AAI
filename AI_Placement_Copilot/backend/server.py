import os
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import shutil

# Import existing agents and graph
from backend.graph import app as graph_app
from backend.state import AgentState
# We might need to invoke specific nodes directly or just use the graph.
# For specific features (Resume, DSA), we might want to bypass the router or force a path.
# However, the graph is designed to handle state. Let's see.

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

class ResumeAnalysisRequest(BaseModel):
    job_role: str = "Software Engineer"
    thread_id: str

class DSARequest(BaseModel):
    topic: str
    thread_id: str

class StudyPlanRequest(BaseModel):
    thread_id: str

# API Endpoints
@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """
    General chat endpoint using the LangGraph agent.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [{"role": "user", "content": request.message}]}
    
    try:
        # Invoke the graph
        # We use stream or invoke. For API, invoke is easier if we don't need streaming text immediately.
        # But for chat, streaming is nice. For now, let's do blocking invoke for simplicity of the first version.
        result = graph_app.invoke(input_state, config=config)
        
        # Extract last message
        last_message = result["messages"][-1]
        content = last_message.content if hasattr(last_message, "content") else last_message.get("content")
        
        return {"response": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...), thread_id: str = "default"):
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
        
        return {"message": "Resume uploaded successfully", "text_preview": content[:200] + "..."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/resume/analyze")
async def analyze_resume(request: ResumeAnalysisRequest):
    """
    Triggers resume analysis node directly or via graph routing.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    
    # We can force the graph to go to resume_analysis by sending a specific message
    # OR we can update state and run.
    input_state = {"messages": [{"role": "user", "content": f"Analyze my resume for {request.job_role}"}]}
    
    try:
        result = graph_app.invoke(input_state, config=config)
        
        # Return structured data from state
        final_state = graph_app.get_state(config).values
        
        return {
            "resume_skills": final_state.get("resume_skills", []),
            "missing_skills": final_state.get("missing_skills", []),
            "weak_skills": final_state.get("weak_skills", []),
            "critique": result["messages"][-1].content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/dsa/question")
async def get_dsa_question(request: DSARequest):
    """
    Fetches a DSA question.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [{"role": "user", "content": f"Give me a practice question on {request.topic}"}]}
    
    try:
        result = graph_app.invoke(input_state, config=config)
        return {"response": result["messages"][-1].content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/plan/generate")
async def generate_plan(request: StudyPlanRequest):
    """
    Generates a study plan.
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [{"role": "user", "content": "Create a study plan based on my weak areas."}]}
    
    try:
        result = graph_app.invoke(input_state, config=config)
        return {"plan": result["messages"][-1].content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Mount static files (Frontend)
# We assume frontend build or raw files are in 'frontend' directory
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="0.0.0.0", port=8000, reload=True)

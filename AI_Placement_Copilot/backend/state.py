import operator
from typing import Annotated, List, TypedDict, Union, Dict, Any

class AgentState(TypedDict):
    """
    State definition for the LangGraph agents.
    """
    # Messages list is append-only
    messages: Annotated[List[Dict[str, Any]], operator.add]
    
    # Contextual fields
    intent: str
    resume_text: str
    job_role: str
    
    # Analysis results
    resume_skills: List[str]
    missing_skills: List[str]
    weak_skills: List[str]
    
    # Plans and Progress
    dsa_plan: Dict[str, Any]
    dsa_current_question: Dict[str, Any] # Structured question data
    dsa_history: List[Dict[str, Any]] # Solved problems tracking
    communication_plan: Dict[str, Any]
    progress_score: int
    interview_history: List[Dict[str, Any]]
    
    # System fields
    next_node: str

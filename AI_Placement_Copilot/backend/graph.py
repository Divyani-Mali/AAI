from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from backend.state import AgentState
from backend.llm import get_llm
from backend.agents.resume_analysis import resume_analysis_node
from backend.agents.dsa_preparation import dsa_preparation_node
from backend.agents.communication_hr import communication_hr_node
from backend.agents.job_matching import job_matching_node
from backend.agents.adaptive_planning import adaptive_planning_node
from langchain_core.messages import HumanMessage

def router_node(state: AgentState):
    """
    Determines the next agent based on the user's intent or last message.
    """
    messages = state.get("messages", [])
    if not messages:
        return {"next_node": "END"}
        
    last_message = messages[-1]
    content = last_message.get("content", "").lower()
    
    # Check for explicit intent first
    explicit_intent = state.get("intent")
    if explicit_intent == "hr_interview":
        return {"next_node": "communication_hr"}
    if explicit_intent == "dsa":
        return {"next_node": "dsa_preparation"}
    if explicit_intent == "study_plan":
        return {"next_node": "adaptive_planning"}

    # Fallback to logic-based routing
    if "resume" in content and ("analyze" in content or "feedback" in content or "check" in content):
        return {"next_node": "resume_analysis"}
    if "dsa" in content or "algorithm" in content or "coding" in content or "question" in content:
        return {"next_node": "dsa_preparation"}
    if "interview" in content or "mock" in content or "hr" in content:
        return {"next_node": "communication_hr"}
    if "plan" in content or "study" in content or "roadmap" in content:
        return {"next_node": "adaptive_planning"}
    if "job" in content or "role" in content:
        return {"next_node": "job_matching"}
        
    return {"next_node": "communication_hr"}

def should_continue(state: AgentState):
    """
    Conditional edge logic.
    """
    next_node = state.get("next_node")
    if next_node == "END":
        return END
    return next_node

def build_graph():
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("router", router_node)
    workflow.add_node("resume_analysis", resume_analysis_node)
    workflow.add_node("dsa_preparation", dsa_preparation_node)
    workflow.add_node("communication_hr", communication_hr_node)
    workflow.add_node("job_matching", job_matching_node)
    workflow.add_node("adaptive_planning", adaptive_planning_node)
    
    # Set entry point
    workflow.set_entry_point("router")
    
    # Add edges
    workflow.add_conditional_edges(
        "router",
        should_continue,
        {
            "resume_analysis": "resume_analysis",
            "dsa_preparation": "dsa_preparation",
            "communication_hr": "communication_hr",
            "job_matching": "job_matching",
            "adaptive_planning": "adaptive_planning",
            END: END
        }
    )
    
    # Return to router or end after agent execution? 
    # For a chat loop, we usually return to user (END of graph run) and wait for next input.
    # So all agents go to END.
    workflow.add_edge("resume_analysis", END)
    workflow.add_edge("dsa_preparation", END)
    workflow.add_edge("communication_hr", END)
    workflow.add_edge("job_matching", END)
    workflow.add_edge("adaptive_planning", END)
    
    # Checkpointer
    memory = MemorySaver()
    
    return workflow.compile(checkpointer=memory)

# Initialize the graph
app = build_graph()

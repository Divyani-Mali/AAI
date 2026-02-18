from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from backend.llm import get_llm
from backend.state import AgentState

def communication_hr_node(state: AgentState):
    """
    Simulates an HR interview or provides communication tips.
    """
    interview_history = state.get("interview_history", [])
    last_message = state.get("messages", [])[-1] if state.get("messages") else {}
    
    llm = get_llm(temperature=0.8)
    
    # Simple context management for the simulation
    # In a real app, we'd pass the full chat history or a summarized version
    
    prompt = ChatPromptTemplate.from_template(
        """
        You are an HR Manager conducting a behavioral interview.
        Current Interview Context: {history}
        Candidate's last response: {user_input}
        
        If this is the start, ask a standard opening question like "Tell me about yourself".
        If the candidate answered, evaluate their answer briefly and ask a follow-up or a new behavioral question (e.g., STAR method based).
        
        Keep the tone professional yet encouraging.
        """
    )
    
    user_input = last_message.get("content", "") if last_message.get("role") == "user" else "Start the interview."
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({"history": str(interview_history[-3:]), "user_input": user_input})
        
        return {
            "messages": [{"role": "assistant", "content": response.content}],
            "interview_history": interview_history + [{"role": "user", "content": user_input}, {"role": "assistant", "content": response.content}]
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error in HR session: {str(e)}"}]}

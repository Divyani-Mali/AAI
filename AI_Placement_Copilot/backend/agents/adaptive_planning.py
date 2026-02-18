from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from backend.llm import get_llm
from backend.state import AgentState

def adaptive_planning_node(state: AgentState):
    """
    Creates a study plan based on missing skills and weak areas.
    """
    missing_skills = state.get("missing_skills", [])
    weak_skills = state.get("weak_skills", [])
    
    llm = get_llm(temperature=0.5)
    
    prompt = ChatPromptTemplate.from_template(
        """
        Create a 1-week study plan to improve the following areas:
        Missing Skills: {missing}
        Weak Areas: {weak}
        
        Provide a day-by-day breakdown.
        """
    )
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({
            "missing": ", ".join(missing_skills) if missing_skills else "None",
            "weak": ", ".join(weak_skills) if weak_skills else "General DSA and System Design"
        })
        
        return {
            "messages": [{"role": "assistant", "content": f"Here is your Adaptive Study Plan:\n\n{response.content}"}]
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error creating plan: {str(e)}"}]}

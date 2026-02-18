from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from backend.llm import get_llm
from backend.state import AgentState

def job_matching_node(state: AgentState):
    """
    Matches the candidate's skills to potential job roles and suggests suitable positions.
    """
    resume_skills = state.get("resume_skills", [])
    
    if not resume_skills:
         return {"messages": [{"role": "assistant", "content": "I need to analyze your resume first to match job roles. Please upload your resume."}]}
         
    llm = get_llm(temperature=0.5)
    
    prompt = ChatPromptTemplate.from_template(
        """
        Based on the following skills, suggest top 3 suitable job roles and why.
        Skills: {skills}
        
        Return JSON with keys: "roles" (list of objects with "title", "match_percentage", "reason").
        """
    )
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        response = chain.invoke({"skills": ", ".join(resume_skills)})
        
        roles_msg = "Based on your skills, here are the top 3 job roles:\n"
        for role in response.get("roles", []):
            roles_msg += f"- **{role['title']}** ({role['match_percentage']}%): {role['reason']}\n"
            
        return {
            "messages": [{"role": "assistant", "content": roles_msg}]
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error matching jobs: {str(e)}"}]}

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from backend.llm import get_llm
from backend.state import AgentState

def resume_analysis_node(state: AgentState):
    """
    Analyzes the resume text to extract skills, project details, and identify gaps.
    """
    resume_text = state.get("resume_text", "")
    job_role = state.get("job_role", "General Software Engineering")
    
    if not resume_text:
        return {"messages": [{"role": "assistant", "content": "Please provide your resume text for analysis."}]}

    llm = get_llm(temperature=0)
    
    prompt = ChatPromptTemplate.from_template(
        """
        You are an expert technical recruiter and resume analyzer.
        Analyze the following resume for the role of '{job_role}'.
        
        Resume Content:
        {resume_text}
        
        Extract the following:
        1. List of technical skills found.
        2. List of missing critical skills for the role.
        3. List of weak areas or skills that need improvement based on project descriptions (e.g., if a project mentions "basic analysis" instead of "advanced modeling").
        4. A brief overall critique.
        
        Return the output in JSON format with keys: "resume_skills", "missing_skills", "weak_skills", "critique".
        """
    )
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        analysis = chain.invoke({"resume_text": resume_text, "job_role": job_role})
        
        return {
            "resume_skills": analysis.get("resume_skills", []),
            "missing_skills": analysis.get("missing_skills", []),
            "weak_skills": analysis.get("weak_skills", []),
            "messages": [{"role": "assistant", "content": f"Resume Analysis complete.\nCritique: {analysis.get('critique', '')}"}]
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error analyzing resume: {str(e)}"}]}

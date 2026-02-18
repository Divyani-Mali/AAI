from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from backend.llm import get_llm
from backend.state import AgentState

def dsa_preparation_node(state: AgentState):
    """
    Generates DSA questions based on weak skills or specific topics.
    """
    weak_skills = state.get("weak_skills", [])
    current_topic = state.get("dsa_plan", {}).get("current_topic", "Arrays")
    
    # If weak skills exist, prioritize them
    if weak_skills:
        topic_to_focus = weak_skills[0]
    else:
        topic_to_focus = current_topic
        
    llm = get_llm(temperature=0.7)
    
    prompt = ChatPromptTemplate.from_template(
        """
        You are a DSA (Data Structures and Algorithms) expert.
        Generate a practice problem for the topic: '{topic}'.
        
        The problem should be of Medium difficulty.
        Provide:
        1. Problem Statement
        2. Example Input/Output
        3. Constraints
        4. Hint (hidden initially, but provided in response)
        
        Return JSON with keys: "problem_statement", "examples", "constraints", "hint".
        """
    )
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        response = chain.invoke({"topic": topic_to_focus})
        
        message = (
            f"**DSA Practice Question ({topic_to_focus})**\n\n"
            f"{response.get('problem_statement')}\n\n"
            f"**Examples:**\n{response.get('examples')}\n\n"
            f"**Constraints:**\n{response.get('constraints')}"
        )
        
        return {
            "messages": [{"role": "assistant", "content": message}],
            "dsa_plan": {"current_topic": topic_to_focus, "last_question": response}
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error generating DSA question: {str(e)}"}]}

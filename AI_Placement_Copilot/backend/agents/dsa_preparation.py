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
    
    # Read the latest message for difficulty and topic
    # In server.py we passed: "Give me a {difficulty} practice question on {topic}"
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    difficulty = "Medium"
    for d in ["Easy", "Medium", "Hard"]:
        if f"a {d} practice" in last_msg:
            difficulty = d
            
    # Extract topic from end of string if passed explicitly
    import random
    all_topics = ["Arrays", "Strings", "Linked Lists", "Trees", "Graphs", "Dynamic Programming", "Hash Tables"]
    
    topic_to_focus = current_topic
    if " on " in last_msg:
        requested = last_msg.split(" on ")[-1].strip()
        if requested.lower() == "random" or requested == "":
            topic_to_focus = random.choice(all_topics)
        else:
            topic_to_focus = requested
    elif weak_skills:
        topic_to_focus = weak_skills[0]
        
    llm = get_llm(temperature=0.7)
    
    prompt = ChatPromptTemplate.from_template(
        f"""
    You are an expert Data Structures and Algorithms interviewer.
    Generate a {difficulty} coding problem.
    
    If the requested topic is "Random", you MUST secretly CHOOSE a specific random DSA topic (like Arrays, Graphs, DP, Trees, Strings) and generate a problem for that chosen topic.
    Otherwise, generate a problem specifically for the topic: {topic_to_focus}.

    Return ONLY a valid JSON object with this exact structure:
    {{
      "title": "Problem Title",
      "topic": "The specific topic chosen (e.g. Arrays, Trees, etc)",
      "difficulty": "{difficulty}",
      "problem_statement": "Detailed problem description",
      "examples": [
        {{"input": "...", "output": "...", "explanation": "..."}}
      ],
      "constraints": ["constraint 1", "constraint 2"],
      "signatures": {{
        "python": "def solution(nums):\\n    pass",
        "javascript": "function solution(nums) {{\\n\\n}}",
        "cpp": "class Solution {{\\npublic:\\n    int solve(vector<int>& nums) {{\\n        \\n    }}\\n}};",
        "java": "class Solution {{\\n    public int solve(int[] nums) {{\\n        \\n    }}\\n}}"
      }},
      "sample_tests": [
        {{"input": "...", "expected": "..."}}
      ],
      "hidden_tests": [
        {{"input": "...", "expected": "..."}},
        {{"input": "...", "expected": "..."}},
        {{"input": "...", "expected": "..."}}
      ],
      "hint": "A helpful hint that doesn't reveal the full solution."
    }}
    Ensure that "input" in tests can handle multiple parameters if needed (e.g., as a list or dict).
    Output must be a JSON object only.
    """
    )
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        response = chain.invoke({"topic": topic_to_focus})
        
        message = (
            f"**{response.get('title', 'DSA Challenge')}**\n\n"
            f"{response.get('problem_statement')}\n\n"
            f"**Constraints:**\n- " + "\n- ".join(response.get('constraints', []))
        )
        
        return {
            "messages": [{"role": "assistant", "content": message}],
            "dsa_current_question": response,
            "dsa_plan": {"current_topic": topic_to_focus}
        }
    except Exception as e:
        return {"messages": [{"role": "assistant", "content": f"Error generating DSA question: {str(e)}"}]}

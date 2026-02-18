from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
import numexpr
import random

@tool
def web_search(query: str):
    """Performs a web search for the given query."""
    search = DuckDuckGoSearchRun()
    return search.run(query)

@tool
def calculator(expression: str):
    """Calculates the result of a mathematical expression."""
    try:
        return str(numexpr.evaluate(expression))
    except Exception as e:
        return f"Error calculating expression: {e}"

@tool
def motivational_quote(dummy: str = ""):
    """Returns a random motivational quote."""
    quotes = [
        "Believe you can and you're halfway there.",
        "Your only limit is your mind.",
        "Don't stop when you're tired. Stop when you're done.",
        "Discipline is doing what needs to be done, even if you don't want to do it.",
        "Dream big and dare to fail."
    ]
    return random.choice(quotes)

@tool
def fetch_skill_requirements(role: str):
    """Simulates fetching skill requirements for a given job role."""
    # In a real app, this might scrape a job site or query a database.
    # Here we return a predefined mapping for demonstration.
    skills_map = {
        "SDE": ["Python", "Java", "C++", "DSA", "System Design", "SQL", "Git"],
        "Data Analyst": ["Python", "SQL", "Excel", "Tableau", "PowerBI", "Statistics"],
        "ML Engineer": ["Python", "TensorFlow", "PyTorch", "Scikit-learn", "Deep Learning", "NLP"],
        "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "TypeScript", "Redux"],
        "Backend Developer": ["Node.js", "Express", "Django", "PostgreSQL", "MongoDB", "API Design"]
    }
    return skills_map.get(role, ["General Aptitude", "Communication", "Basic Programming"])

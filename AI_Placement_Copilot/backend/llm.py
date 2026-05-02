import os
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.config import GROQ_API_KEY, GEMINI_API_KEY

def get_llm(model_provider="groq", temperature=0.7):
    """
    Returns the configured LLM instance.
    Defaults to Groq (Llama 3), falls back to Gemini if Groq is not available or requested.
    """
    if model_provider == "groq" and GROQ_API_KEY and not "your_" in GROQ_API_KEY.lower():
        return ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name="llama-3.3-70b-versatile",
            temperature=temperature
        )
    elif GEMINI_API_KEY and not "your_" in GEMINI_API_KEY.lower():
        return ChatGoogleGenerativeAI(
            google_api_key=GEMINI_API_KEY,
            model="gemini-1.5-pro", # Updated to a newer model
            temperature=temperature
        )
    else:
        raise ValueError("No valid API key found. Please check your .env file.")

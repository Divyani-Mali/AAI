import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") # Fallback to common google key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def is_placeholder(key):
    return not key or "your_" in key.lower()

if is_placeholder(GROQ_API_KEY):
    GROQ_API_KEY = None
if is_placeholder(GEMINI_API_KEY):
    GEMINI_API_KEY = None

if not GROQ_API_KEY and not GEMINI_API_KEY:
    print("Warning: No valid API keys found in environment variables.")

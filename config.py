import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")


MODEL_GEMINI = "gemini-3.5-flash-lite"  
MODEL_CHAT = "openai/gpt-oss-120b" 
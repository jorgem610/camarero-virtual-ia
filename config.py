import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
NOMBRE_BAR = leer("NOMBRE_BAR") or "el bar"

MODEL_GEMINI = "gemini-3.5-flash-lite"  
MODEL_CHAT = "openai/gpt-oss-120b" 

def leer(nombre):
    valor = os.getenv(nombre)
    if valor:
        return valor
    try:
        import streamlit as st
        return st.secrets.get(nombre)
    except Exception:
        return None
import google.generativeai as genai
import os
from app.core.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

print("--- All Models ---")
try:
    for m in genai.list_models():
        print(f"Name: {m.name}")
except Exception as e:
    print(f"Error: {e}")

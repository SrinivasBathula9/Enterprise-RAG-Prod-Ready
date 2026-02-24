import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load .env from root
load_dotenv(os.path.join(os.getcwd(), '..', '.env'))

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Try current dir .env
    load_dotenv('.env')
    api_key = os.getenv("GEMINI_API_KEY")

print(f"Using API Key prefix: {api_key[:10]}..." if api_key else "No API Key found")

genai.configure(api_key=api_key)

print("--- Available Models ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"ID: {m.name} | Display: {m.display_name}")
except Exception as e:
    print(f"Error listing models: {e}")

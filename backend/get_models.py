import google.generativeai as genai
import os
from dotenv import load_dotenv

# Try to find .env in current and parent dirs
found_env = False
for path in [os.getcwd(), os.path.dirname(os.getcwd())]:
    env_path = os.path.join(path, '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
        found_env = True
        break

api_key = os.getenv("GEMINI_API_KEY")

with open('gemini_models.txt', 'w') as f:
    if not api_key:
        f.write("No GEMINI_API_KEY found in environment or .env\n")
    else:
        f.write(f"Using API Key: {api_key[:10]}...\n")
        genai.configure(api_key=api_key)
        try:
            for m in genai.list_models():
                f.write(f"{m.name}\n")
        except Exception as e:
            f.write(f"Error listing models: {str(e)}\n")

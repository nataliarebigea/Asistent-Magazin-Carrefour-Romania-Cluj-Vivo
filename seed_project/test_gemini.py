import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

print("--- 🔍 Diagnostic Mode ---")
try:
    print("Se caută modelele disponibile...")
    for model in client.models.list():
        print(f"✅ Model găsit: {model.name}")
except Exception as e:
    print(f"❌ Eroare la listare: {e}")
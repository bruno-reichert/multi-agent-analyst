import os
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

load_dotenv()

# --- 1. GROQ MODELS ---
print("=" * 40)
print("🔍 CHECKING GROQ MODELS...")
print("=" * 40)
groq_key = os.getenv("GROQ_API_KEY", "").strip().strip('"').strip("'")

if not groq_key:
    print("❌ GROQ_API_KEY not found in .env")
else:
    try:
        url = "https://api.groq.com/openai/v1/models"
        req = urllib.request.Request(
            url, 
            headers={
                "Authorization": f"Bearer {groq_key}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"  # Bypass Cloudflare blocker
            }
        )
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
            models = sorted([m["id"] for m in data.get("data", [])])
            for m in models:
                if "whisper" not in m and "guard" not in m:
                    print(f"  • {m}")
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error {e.code}: {e.reason}")
        print(f"   Details: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"❌ Error fetching Groq models: {e}")

# --- 2. GEMINI MODELS ---
print("\n" + "=" * 40)
print("🔍 CHECKING GEMINI MODELS...")
print("=" * 40)
gemini_key = os.getenv("GOOGLE_API_KEY", "").strip().strip('"').strip("'")

if not gemini_key:
    print("❌ GOOGLE_API_KEY not found in .env")
else:
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
            for m in data.get("models", []):
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    name = m["name"].replace("models/", "")
                    if "flash" in name or "pro" in name:
                        print(f"  • {name}")
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error {e.code}: {e.reason}")
        print(f"   Details: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"❌ Error fetching Gemini models: {e}")

print("=" * 40)
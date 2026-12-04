
import os
from pathlib import Path
from dotenv import load_dotenv

# Locate backend/.env
ENV_FILE = Path(__file__).resolve().parent / ".env"

# Load environment variables
load_dotenv(dotenv_path=ENV_FILE)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Check backend/.env"
    )

print("TripPilotAI configuration loaded successfully!")
print(f"Groq model: {GROQ_MODEL}")
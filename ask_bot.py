"""
Hoi thu OptiBot dung Gemini + cac file .md da upload.
Chay: python ask_bot.py
Hoac: python ask_bot.py "How do I schedule content?"

Script doc danh sach file_uri tu state/state.json roi truyen vao context.
Chi dung toi da 20 file lien quan nhat (sap xep theo thu tu alphabet de demo).
"""
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
Tone: helpful, factual, concise.
Only answer using the uploaded docs.
Max 5 bullet points; else link to the doc.
Cite up to 3 source URLs per reply."""

STATE_FILE = os.getenv("STATE_FILE", "state/state.json")
MAX_FILES  = int(os.getenv("BOT_MAX_FILES", "20"))

question = sys.argv[1] if len(sys.argv) > 1 else "How do I add a YouTube video?"

# --- Doc state ---
if not Path(STATE_FILE).exists():
    print(f"ERROR: state file not found: {STATE_FILE}")
    print("Run 'python -m src.main' first to upload docs.")
    sys.exit(1)

with open(STATE_FILE, encoding="utf-8") as f:
    state = json.load(f)

file_uris = [
    v["file_uri"]
    for v in state.values()
    if v.get("file_uri")
]

if not file_uris:
    print("ERROR: No file_uri found in state. Run 'python -m src.main' first.")
    sys.exit(1)

# Gioi han so luong file truyen vao context
file_uris = file_uris[:MAX_FILES]

print(f"Question : {question}")
print(f"Doc files: {len(file_uris)} / {len(state)} loaded into context")
print("-" * 60)

# --- Tao parts tu cac file ---
file_parts = [
    types.Part(file_data=types.FileData(file_uri=uri, mime_type="text/plain"))
    for uri in file_uris
]

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

resp = client.models.generate_content(
    model="gemini-2.5-flash",  # models/gemini-2.5-flash
    contents=[
        *file_parts,
        types.Part(text=question),
    ],
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
    ),
)

print(resp.text)

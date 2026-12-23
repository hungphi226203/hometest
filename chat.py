"""
OptiBot chat CLI - gõ câu hỏi, nhận trả lời, gõ 'exit' để thoát.
Chạy: python chat.py
"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
Tone: helpful, factual, concise.
Only answer using the uploaded docs.
Max 5 bullet points; else link to the doc.
Cite up to 3 "Article URL:" lines per reply."""

STATE_FILE  = os.getenv("STATE_FILE", "state/state.json")
MAX_FILES   = int(os.getenv("BOT_MAX_FILES", "20"))

# --- Doc file_uri tu state ---
if not Path(STATE_FILE).exists():
    print("ERROR: state file not found. Run 'python -m src.main' first.")
    raise SystemExit(1)

with open(STATE_FILE, encoding="utf-8") as f:
    state = json.load(f)

file_uris = [v["file_uri"] for v in state.values() if v.get("file_uri")][:MAX_FILES]

if not file_uris:
    print("ERROR: No file_uri in state. Run 'python -m src.main' first.")
    raise SystemExit(1)

file_parts = [
    types.Part(file_data=types.FileData(file_uri=uri, mime_type="text/plain"))
    for uri in file_uris
]

client  = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
history = []  # luu lich su chat

print("=" * 60)
print("  OptiBot — OptiSigns support assistant")
print(f"  Docs loaded: {len(file_uris)} / {len(state)}")
print("  Type 'exit' to quit.")
print("=" * 60)

while True:
    try:
        user_input = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nBye!")
        break

    if not user_input:
        continue
    if user_input.lower() in ("exit", "quit", "q"):
        print("Bye!")
        break

    # Build contents: file parts chi o turn dau, sau do dung history
    if not history:
        contents = [
            types.Content(
                role="user",
                parts=[*file_parts, types.Part(text=user_input)],
            )
        ]
    else:
        contents = history + [
            types.Content(role="user", parts=[types.Part(text=user_input)])
        ]

    try:
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )
        answer = resp.text
    except Exception as exc:
        print(f"Error: {exc}")
        continue

    print(f"\nOptiBot: {answer}")

    # Luu vao history (khong luu file_parts de tranh qua lon)
    if not history:
        history.append(
            types.Content(role="user", parts=[types.Part(text=user_input)])
        )
    else:
        history.append(
            types.Content(role="user", parts=[types.Part(text=user_input)])
        )
    history.append(
        types.Content(role="model", parts=[types.Part(text=answer)])
    )

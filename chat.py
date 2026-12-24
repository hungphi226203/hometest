"""
OptiBot CLI, tra loi tu File Search Store.
  python chat.py "How do I add a YouTube video?"   # mot cau
  python chat.py                                   # chat, go 'exit' de thoat
"""
import os
import sys

from google.genai import types

from src import store

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def with_citations(response) -> str:
    """Chunk giua bai khong chua dong URL, nen lay URL tu metadata khi model khong cite."""
    answer = response.text or "(no answer)"
    if "Article URL:" in answer:
        return answer
    grounding = response.candidates[0].grounding_metadata if response.candidates else None
    urls = []
    for chunk in (grounding and grounding.grounding_chunks) or []:
        context = chunk.retrieved_context
        for meta in (context and context.custom_metadata) or []:
            if meta.key == "url" and meta.string_value not in urls:
                urls.append(meta.string_value)
    return "\n".join([answer, "", *(f"Article URL: {u}" for u in urls[:3])]).rstrip()


def main() -> None:
    client = store.get_client()
    docs = store.find_store(client)
    if not docs:
        sys.exit("No File Search Store yet. Run 'python main.py' first.")

    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[docs.name]))],
        ),
    )

    def ask(question: str) -> None:
        print(f"\nOptiBot: {with_citations(chat.send_message(question))}")

    if len(sys.argv) > 1:
        ask(" ".join(sys.argv[1:]))
        return
    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ("exit", "quit", "q"):
            break
        if question:
            ask(question)


if __name__ == "__main__":
    main()

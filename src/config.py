import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpx2").setLevel(logging.WARNING)

ZENDESK_BASE_URL = os.getenv("ZENDESK_BASE_URL", "https://support.optisigns.com").rstrip("/")

MAX_ARTICLES = int(os.getenv("MAX_ARTICLES", "0"))

DOCS_DIR = os.getenv("DOCS_DIR", "data/docs")

STORE_NAME = os.getenv("STORE_NAME", "optibot-docs")

CHUNK_TOKENS = 400
CHUNK_OVERLAP = 40

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("API_KEY")
if not GEMINI_API_KEY:
    sys.exit("Missing GEMINI_API_KEY (or API_KEY). See .env.sample.")

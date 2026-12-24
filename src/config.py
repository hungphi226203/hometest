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
# Mot dong log moi HTTP request lam loang job log
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpx2").setLevel(logging.WARNING)

# OptiSigns Help Center (public, no auth needed)
ZENDESK_BASE_URL = os.getenv("ZENDESK_BASE_URL", "https://support.optisigns.com").rstrip("/")

# So bai toi da fetch (0 = tat ca)
MAX_ARTICLES = int(os.getenv("MAX_ARTICLES", "0"))

# Thu muc luu file .md local
DOCS_DIR = os.getenv("DOCS_DIR", "data/docs")

# Gemini File Search Store (vector store), tim theo display name
STORE_NAME = os.getenv("STORE_NAME", "optibot-docs")

# Chunking cua File Search
CHUNK_TOKENS = 400
CHUNK_OVERLAP = 40

# Chap nhan ca GEMINI_API_KEY va API_KEY
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("API_KEY")
if not GEMINI_API_KEY:
    sys.exit("Missing GEMINI_API_KEY (or API_KEY). See .env.sample.")

import os
import logging
from dotenv import load_dotenv

load_dotenv()

# OptiSigns Help Center (public, no auth needed)
ZENDESK_BASE_URL = os.getenv(
    "ZENDESK_BASE_URL", "https://support.optisigns.com"
).rstrip("/")

# So bai toi da fetch (0 = tat ca)
MAX_ARTICLES = int(os.getenv("MAX_ARTICLES", "0"))

# Thu muc luu file .md local
DOCS_DIR = os.getenv("DOCS_DIR", "data/docs")

# File state
STATE_FILE = os.getenv("STATE_FILE", "state/state.json")

# Gemini (bat buoc)
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

# Log
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(message)s",
)

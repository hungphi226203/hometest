import json
import hashlib
import logging
import os
from src.config import STATE_FILE

logger = logging.getLogger(__name__)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_state() -> dict:
    """
    Doc state.json. Tra ve:
        { "article_id": { "sha256": "...", "file": "path/to/file.md" }, ... }
    """
    if not os.path.exists(STATE_FILE):
        logger.info("No state file found, starting fresh.")
        return {}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)
    logger.info("Loaded state: %d entries.", len(state))
    return state


def save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    logger.info("Saved state: %d entries.", len(state))


def compute_delta(
    articles: list[dict], state: dict
) -> tuple[list[dict], list[str]]:
    """
    Tra ve:
        to_write  - bai moi hoac noi dung thay doi
        to_delete - article_id khong con tren Zendesk
    """
    current_ids = {str(a["id"]) for a in articles}
    to_delete   = [aid for aid in state if aid not in current_ids]

    to_write = []
    for art in articles:
        aid = str(art["id"])
        sha = _sha256(art["body_md"])
        if state.get(aid, {}).get("sha256") != sha:
            art["_sha256"] = sha
            to_write.append(art)

    logger.info(
        "Delta: %d to write, %d to delete.",
        len(to_write), len(to_delete),
    )
    return to_write, to_delete

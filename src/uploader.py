import logging
import os
import re
from pathlib import Path
from typing import Optional

from google import genai
from google.genai import types

from src.config import DOCS_DIR, GEMINI_API_KEY

logger = logging.getLogger(__name__)


def _safe_filename(title: str, article_id: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{slug[:80] or article_id}.md"


def estimate_chunks(markdown_text: str, chunk_chars: int = 1200) -> int:
    return max(1, (len(markdown_text) + chunk_chars - 1) // chunk_chars)


def _get_client() -> genai.Client:
    return genai.Client(api_key=GEMINI_API_KEY)


def _upload_file(client: genai.Client, file_path: Path, display_name: str) -> str:
    """Upload mot file .md len Gemini Files API, tra ve file URI."""
    uploaded = client.files.upload(
        file=str(file_path),
        config=types.UploadFileConfig(
            display_name=display_name,
            mime_type="text/plain",
        ),
    )
    return uploaded.uri


def _delete_file(client: genai.Client, file_uri: Optional[str]) -> None:
    """Xoa file cu tren Gemini Files API neu con ton tai."""
    if not file_uri:
        return
    # file_uri dang: https://generativelanguage.googleapis.com/v1beta/files/xxx
    # ten file dang: files/xxx
    try:
        file_name = file_uri.split("/v1beta/")[-1]  # "files/xxx"
        client.files.delete(name=file_name)
        logger.debug("Deleted remote file: %s", file_name)
    except Exception as exc:
        logger.warning("Could not delete remote file %s: %s", file_uri, exc)


def sync_files(
    to_write: list[dict],
    to_delete: list[str],
    state: dict,
) -> dict:
    """
    1. Luu file .md local.
    2. Upload delta len Gemini Files API, luu file_uri vao state.
    3. Xoa file cu tren API khi bai bi xoa hoac sua.
    Log: added / updated / skipped / deleted / errors.
    """
    os.makedirs(DOCS_DIR, exist_ok=True)
    client = _get_client()

    added = updated = deleted = errors = 0
    total_chunks = 0
    current_ids = {str(a["id"]) for a in to_write}
    skipped = sum(1 for aid in state if aid not in current_ids)

    for art in to_write:
        aid      = str(art["id"])
        filename = _safe_filename(art["title"], art["id"])
        filepath = Path(DOCS_DIR) / filename
        is_new   = aid not in state
        chunks   = estimate_chunks(art["body_md"])

        # --- luu local ---
        try:
            filepath.write_text(art["body_md"], encoding="utf-8")
        except Exception as exc:
            logger.error("Error writing %s: %s", filename, exc)
            errors += 1
            continue

        # --- xoa file cu tren API neu la update ---
        if not is_new:
            _delete_file(client, state.get(aid, {}).get("file_uri"))

        # --- upload len Gemini ---
        try:
            file_uri = _upload_file(client, filepath, display_name=art["title"])
            state[aid] = {
                "sha256":   art["_sha256"],
                "file":     str(filepath),
                "file_uri": file_uri,
            }
            if is_new:
                added += 1
                total_chunks += chunks
                logger.info("  added:   %s (~%d chunks)", filename, chunks)
            else:
                updated += 1
                total_chunks += chunks
                logger.info("  updated: %s (~%d chunks)", filename, chunks)
        except Exception as exc:
            logger.error("  error uploading %s: %s", filename, exc)
            errors += 1

    for aid in to_delete:
        entry = state.get(aid, {})
        local = entry.get("file")
        if local:
            try:
                Path(local).unlink(missing_ok=True)
            except Exception:
                pass
        _delete_file(client, entry.get("file_uri"))
        state.pop(aid, None)
        deleted += 1
        logger.info("  deleted: article_id=%s", aid)

    logger.info(
        "Result: added=%d | updated=%d | skipped=%d | deleted=%d | errors=%d",
        added, updated, skipped, deleted, errors,
    )
    logger.info(
        "Chunks: total_embedded=%d | chunk_size=1200chars",
        total_chunks,
    )
    return state

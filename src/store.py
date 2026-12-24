"""
Gemini File Search Store. Store la nguon su that cho delta: moi document
mang metadata article_id + sha256, nen job khong can state file local.
"""
import logging
import math
import time
from pathlib import Path

from google import genai
from google.genai import types

from src.config import CHUNK_OVERLAP, CHUNK_TOKENS, GEMINI_API_KEY, STORE_NAME

logger = logging.getLogger(__name__)

UPLOAD_TIMEOUT_S = 300


def get_client() -> genai.Client:
    return genai.Client(api_key=GEMINI_API_KEY)


def find_store(client: genai.Client):
    return next(
        (s for s in client.file_search_stores.list() if s.display_name == STORE_NAME),
        None,
    )


def get_or_create_store(client: genai.Client):
    store = find_store(client)
    if store:
        return store
    logger.info("Creating File Search Store '%s'", STORE_NAME)
    return client.file_search_stores.create(config={"display_name": STORE_NAME})


def list_documents(client: genai.Client, store_name: str) -> dict[str, list[dict]]:
    """{ article_id: [ {name, sha256, failed}, ... ] }"""
    docs: dict[str, list[dict]] = {}
    for doc in client.file_search_stores.documents.list(parent=store_name, config={"page_size": 20}):
        meta = {m.key: m.string_value for m in doc.custom_metadata or []}
        if "article_id" not in meta:
            continue  # khong phai do job nay upload
        docs.setdefault(meta["article_id"], []).append({
            "name":   doc.name,
            "sha256": meta.get("sha256"),
            "failed": "FAILED" in str(doc.state),
        })
    return docs


def upload(client: genai.Client, store_name: str, path: Path, article: dict) -> None:
    """Upload mot file .md va cho den khi index xong."""
    operation = client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store_name,
        file=str(path),
        config=types.UploadToFileSearchStoreConfig(
            display_name=path.name,
            mime_type="text/markdown",
            custom_metadata=[
                types.CustomMetadata(key="article_id", string_value=str(article["id"])),
                types.CustomMetadata(key="sha256", string_value=article["sha256"]),
                types.CustomMetadata(key="url", string_value=article["article_url"]),
            ],
            chunking_config=types.ChunkingConfig(
                white_space_config=types.WhiteSpaceConfig(
                    max_tokens_per_chunk=CHUNK_TOKENS,
                    max_overlap_tokens=CHUNK_OVERLAP,
                )
            ),
        ),
    )
    deadline = time.monotonic() + UPLOAD_TIMEOUT_S
    while not operation.done:
        if time.monotonic() > deadline:
            raise TimeoutError("indexing did not finish in time")
        time.sleep(2)
        operation = client.operations.get(operation)
    if operation.error:
        raise RuntimeError(operation.error)


def delete(client: genai.Client, document_name: str) -> None:
    # force: xoa ca cac chunk cua document
    client.file_search_stores.documents.delete(name=document_name, config={"force": True})


def estimate_chunks(text: str) -> int:
    """API khong tra ve so chunk, nen uoc tinh (~4 ky tu = 1 token)."""
    tokens = len(text) / 4
    return max(1, math.ceil((tokens - CHUNK_OVERLAP) / (CHUNK_TOKENS - CHUNK_OVERLAP)))

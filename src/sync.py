"""Delta sync: articles -> File Search Store."""
import hashlib
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src import store
from src.config import DOCS_DIR, MAX_ARTICLES

logger = logging.getLogger(__name__)

WORKERS = 8


def slug_filename(article: dict) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", article["title"].lower()).strip("-")[:80]
    # id o cuoi de hai bai trung tieu de khong ghi de nhau
    return f"{slug}-{article['id']}.md" if slug else f"{article['id']}.md"


def save_markdown(articles: list[dict]) -> None:
    docs = Path(DOCS_DIR)
    docs.mkdir(parents=True, exist_ok=True)
    for art in articles:
        art["path"] = docs / slug_filename(art)
        art["path"].write_text(art["body_md"], encoding="utf-8")
        art["sha256"] = hashlib.sha256(art["body_md"].encode("utf-8")).hexdigest()


def compute_delta(articles: list[dict], remote: dict) -> tuple[list, list, list, list]:
    """Tra ve (added, updated, skipped, stale_document_names)."""
    added, updated, skipped, stale = [], [], [], []
    for art in articles:
        docs = remote.get(str(art["id"]), [])
        current = next((d for d in docs if d["sha256"] == art["sha256"] and not d["failed"]), None)
        if current:
            skipped.append(art)
            stale += [d["name"] for d in docs if d is not current]  # ban trung
        elif docs:
            art["old"] = [d["name"] for d in docs]
            updated.append(art)
        else:
            added.append(art)
    return added, updated, skipped, stale


def sync(articles: list[dict]) -> int:
    """Upload phan delta. Tra ve so loi."""
    save_markdown(articles)

    client = store.get_client()
    name = store.get_or_create_store(client).name
    remote = store.list_documents(client, name)
    added, updated, skipped, stale = compute_delta(articles, remote)
    logger.info("Delta: added=%d | updated=%d | skipped=%d", len(added), len(updated), len(skipped))

    def push(art: dict) -> bool:
        try:
            store.upload(client, name, art["path"], art)
            # Xoa ban cu sau khi ban moi da index, de loi upload khong lam mat bai
            for old in art.get("old", []):
                store.delete(client, old)
        except Exception as exc:
            logger.error("error uploading %s: %s", art["path"].name, exc)
            return False
        logger.info("%s: %s", "updated" if "old" in art else "added", art["path"].name)
        return True

    pending = added + updated
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(push, pending))
    embedded = [art for art, ok in zip(pending, results) if ok]

    # Bai da bi go khoi Help Center. Bo qua khi MAX_ARTICLES cat bot danh sach.
    if not MAX_ARTICLES:
        ids = {str(a["id"]) for a in articles}
        stale += [d["name"] for aid, docs in remote.items() if aid not in ids for d in docs]

    deleted = 0
    errors = len(pending) - len(embedded)
    for doc in stale:
        try:
            store.delete(client, doc)
            deleted += 1
        except Exception as exc:
            logger.error("error deleting %s: %s", doc, exc)
            errors += 1

    logger.info(
        "Result: added=%d | updated=%d | skipped=%d | deleted=%d | errors=%d",
        sum("old" not in a for a in embedded),
        sum("old" in a for a in embedded),
        len(skipped), deleted, errors,
    )
    logger.info(
        "Embedded: files=%d | chunks~%d (estimated, %d tokens/chunk, %d overlap)",
        len(embedded),
        sum(store.estimate_chunks(a["body_md"]) for a in embedded),
        store.CHUNK_TOKENS, store.CHUNK_OVERLAP,
    )
    return errors

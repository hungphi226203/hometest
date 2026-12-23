import logging
import sys

import src.config  # noqa: F401 - khoi dong logging truoc

from src.scraper  import fetch_articles
from src.state    import load_state, save_state, compute_delta
from src.uploader import sync_files

logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("=== zk-bot-sync-8h start ===")

    # 1. Scrape OptiSigns Help Center
    articles = fetch_articles()
    if not articles:
        logger.warning("No articles found. Exiting.")
        sys.exit(0)

    # 2. Tinh delta voi state cu
    state               = load_state()
    to_write, to_delete = compute_delta(articles, state)

    skipped = len(articles) - len(to_write)
    logger.info("Articles: total=%d | to_write=%d | skipped=%d | to_delete=%d",
                len(articles), len(to_write), skipped, len(to_delete))

    if not to_write and not to_delete:
        logger.info("Nothing changed. Exiting.")
        sys.exit(0)

    # 3. Luu local + upload Gemini File Search Store
    updated_state = sync_files(to_write, to_delete, state)

    # 4. Luu state
    save_state(updated_state)

    logger.info("=== zk-bot-sync-8h done ===")
    sys.exit(0)


if __name__ == "__main__":
    main()

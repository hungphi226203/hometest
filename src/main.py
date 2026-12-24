import logging
import sys

import src.config  # noqa: F401 - khoi dong logging truoc

from src.scraper import fetch_articles
from src.sync import sync

logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("=== zk-bot-sync start ===")

    articles = fetch_articles()
    if not articles:
        # Khong sync: danh sach rong se xoa sach store
        logger.error("No articles found.")
        sys.exit(1)

    errors = sync(articles)
    logger.info("=== zk-bot-sync done ===")
    sys.exit(1 if errors else 0)

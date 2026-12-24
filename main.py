import logging
import sys

import src.config
from src.scraper import fetch_articles
from src.sync import sync

logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("=== zk-bot-sync start ===")

    articles = fetch_articles()
    if not articles:
        logger.error("No articles found.")
        sys.exit(1)

    errors = sync(articles)
    logger.info("=== zk-bot-sync done ===")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

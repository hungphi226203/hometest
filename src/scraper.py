import logging
import re
import requests
from markdownify import markdownify as md
from src.config import ZENDESK_BASE_URL, MAX_ARTICLES

logger = logging.getLogger(__name__)

API_URL = f"{ZENDESK_BASE_URL}/api/v2/help_center/articles.json"


def _clean_md(html: str, title: str, url: str) -> str:
    """Chuyen HTML -> Markdown, them header + source URL."""
    body = md(html or "", heading_style="ATX").strip()
    body = re.sub(r"\n{3,}", "\n\n", body)
    return f"# {title}\n\nArticle URL: {url}\n\n{body}\n"


def fetch_articles() -> list[dict]:
    """
    Goi public Zendesk API, phan trang het.
    Tra ve list dict: id, title, body_md, article_url, updated_at
    """
    logger.info("Fetching articles from %s ...", API_URL)
    results = []
    url = API_URL
    params = {"per_page": 100, "sort_by": "updated_at", "sort_order": "desc"}

    while url:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        for art in data.get("articles", []):
            article_url = (
                art.get("html_url")
                or f"{ZENDESK_BASE_URL}/hc/{art.get('locale','en-us')}/articles/{art['id']}"
            )
            results.append({
                "id":         art["id"],
                "title":      (art.get("title") or "").strip(),
                "body_md":    _clean_md(art.get("body", ""), (art.get("title") or "").strip(), article_url),
                "article_url": article_url,
                "updated_at": art.get("updated_at", ""),
            })
            if MAX_ARTICLES and len(results) >= MAX_ARTICLES:
                logger.info("Dat gioi han MAX_ARTICLES=%d, dung fetch.", MAX_ARTICLES)
                return results
        # params chi dung cho request dau, next_page da co san params
        params = {}
        url = data.get("next_page")

    logger.info("Fetch xong: %d bai.", len(results))
    return results

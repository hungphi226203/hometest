# hometest - mini clone bot

Scrapes the OptiSigns Help Center through the Zendesk API, saves each article as Markdown, and syncs the delta into a **Gemini File Search Store**. `chat.py` answers questions from that store.

## Setup

```bash
cp .env.sample .env        # set GEMINI_API_KEY (https://aistudio.google.com/apikey)
pip install -r requirements.txt
```

## Run

```bash
python main.py                                  # scrape + upload delta, exits 0 (1 on errors)
python chat.py "How do I add a YouTube video?"  # ask the bot
```

Docker:

```bash
docker build -t hometest .
docker run --rm -e API_KEY=... hometest         # same as: ... hometest main.py
```

## Sample answer

Asked through `chat.py`, which queries the File Search Store:

![OptiBot answering "How do I add a YouTube video?" with an Article URL](docs/youtube-answer.png)

## Delta detection

Each document in the store carries `article_id` and `sha256` of its Markdown as metadata. Every run compares the scraped articles against that:

- **added**: id not in the store
- **updated**: hash differs; the new version is indexed, then the old one is deleted
- **skipped**: hash matches
- **deleted**: article no longer in the Help Center (not applied when `MAX_ARTICLES` is set)

The job needs no local state or volume.

## Chunking strategy

One article per document. File Search splits it into chunks of up to **400 tokens** with **40 tokens** of overlap: large enough to keep a step-by-step section together, small enough to retrieve precisely. The run logs the number of files embedded and an **estimated** chunk count (~4 characters per token), because the API does not report the real one.

## Daily job

Railway cron `0 10 * * *` (10:00 UTC, 17:00 Vietnam).

Last run: [docs/last-run.txt](docs/last-run.txt).

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` / `API_KEY` | required | Google AI Studio key |
| `ZENDESK_BASE_URL` | `https://support.optisigns.com` | Help Center URL |
| `MAX_ARTICLES` | `0` (all) | Cap on fetched articles |
| `DOCS_DIR` | `data/docs` | Output directory for `.md` files |
| `STORE_NAME` | `optibot-docs` | File Search Store display name |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model used by `chat.py` |
| `LOG_LEVEL` | `INFO` | Log level |

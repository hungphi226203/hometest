# zk-bot-sync-8h

Scrapes the OptiSigns public Help Center, converts articles to Markdown, uploads them to **Gemini Files API**, and tracks changes with a local state file. Runs once and exits — designed for a daily cron job.

---

## Setup

```bash
cp .env.sample .env
# Dien GEMINI_API_KEY vao .env
# Lay key tai: https://aistudio.google.com/apikey
pip install -r requirements.txt
```

## Run locally

**Lan 1** (scrape + upload tat ca):
```bash
python -m src.main
# Result: added=399 | updated=0 | skipped=0 | deleted=0 | errors=0
```

**Lan 2+** (chi upload bai thay doi):
```bash
python -m src.main
# Result: added=0 | updated=0 | skipped=399 | deleted=0 | errors=0
```

**Hoi thu bot:**
```bash
python ask_bot.py "How do I add a YouTube video?"
```

## Run with Docker

```bash
docker build -t zk-bot-sync-8h .

docker run --rm \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/state:/app/state \
  zk-bot-sync-8h
```

## Log example

```
2024-01-15 10:00:01 [INFO] === zk-bot-sync-8h start ===
2024-01-15 10:00:09 [INFO] Fetch done: 399 articles.
2024-01-15 10:00:09 [INFO] Articles: total=399 | to_write=399 | skipped=0 | to_delete=0
2024-01-15 10:00:09 [INFO]   added: how-to-use-youtube-with-optisigns.md (~8 chunks)
...
2024-01-15 10:04:21 [INFO] Result: added=399 | updated=0 | skipped=0 | deleted=0 | errors=0
2024-01-15 10:04:21 [INFO] === zk-bot-sync-8h done ===
```

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | _(required)_ | Google AI Studio API key |
| `ZENDESK_BASE_URL` | `https://support.optisigns.com` | Help Center URL |
| `MAX_ARTICLES` | `0` (all) | Cap fetch count, 0 = unlimited |
| `DOCS_DIR` | `data/docs` | Local output directory for `.md` files |
| `STATE_FILE` | `state/state.json` | Delta state manifest (sha256 + file_uri) |
| `BOT_MAX_FILES` | `20` | Max doc files passed into bot context |
| `LOG_LEVEL` | `INFO` | `DEBUG` / `INFO` / `WARNING` |

## Daily job

Chạy tự động lúc 02:00 UTC mỗi ngày qua GitHub Actions (`.github/workflows/daily-sync.yml`).

Thêm secret `GEMINI_API_KEY` vào repo: **Settings → Secrets → Actions → New repository secret**.

Chạy thủ công: **Actions → daily-sync → Run workflow**.

_(Thêm link Actions run sau khi push repo)_

## Bot screenshot

_(Them anh output ask_bot.py sau khi chay thu)_

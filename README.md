# hometest

Scrapes the OptiSigns Help Center, syncs it to a Gemini File Search Store and answers questions from it.

## Setup

```bash
cp .env.sample .env    # set GEMINI_API_KEY
pip install -r requirements.txt
```

## Run locally

```bash
python main.py
python chat.py "How do I add a YouTube video?"
```

Docker: `docker build -t hometest . && docker run --rm -e API_KEY=... hometest main.py`

## Chunking

One article per document, split by File Search into 400-token chunks with 40 tokens of overlap, which keeps step-by-step sections together. The chunk count in the log is an estimate.

## Daily job logs

Railway runs the job daily at 10:00 UTC: [last run log](docs/last-run.txt).

## Sample answer

![OptiBot answering "How do I add a YouTube video?" with an Article URL](docs/youtube-answer.png)

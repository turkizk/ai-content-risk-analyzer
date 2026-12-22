# AI Content Risk Analyzer

A generic, cost-aware prototype for screening free-text notes, address descriptions, and item descriptions.

## What this project does

- Provides a Streamlit user interface (`app.py`).
- Exposes a FastAPI endpoint (`service.py`).
- Runs a local rule-based pre-filter before any paid API call.
- Calls the configured OpenAI model only when the local rules detect a potential risk.
- Caches flagged-text results by SHA-256 hash; raw text is not stored in the cache.
- Tracks API calls and token usage at `/metrics/usage`.

## Architecture

`Streamlit UI -> FastAPI -> Local pre-filter -> Cache -> OpenAI API (only if flagged)`

A benign result from the local pre-filter is **not proof of safety**. It means only that this starter rule list did not match the text.

## Setup (Windows / Anaconda)

```bash
conda create -n content-risk python=3.11 -y
conda activate content-risk
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then add a newly generated API key if API review is enabled. Never commit `.env`.

## Run

Terminal 1 — API:

```bash
uvicorn service:app --reload
```

API docs: http://127.0.0.1:8000/docs

Terminal 2 — UI:

```bash
streamlit run app.py
```

## API example

`POST /analyze`

```json
{
  "note": "Please leave the package with reception.",
  "address": "Blue building, next to the pharmacy.",
  "item_descriptions": ["Sample household item"]
}
```

## Monitoring

- `GET /health`
- `GET /metrics/usage`

The usage endpoint reports API call and token totals. It deliberately does not hard-code currency prices because model prices can change.

## Cost optimization and limitations

1. Normal text that does not match the local indicator list does not call the API.
2. Repeated flagged text can be served from the SQLite cache.
3. The cache stores a hash key and result, not the raw input text.
4. The current rule list is a basic prototype. It can miss indirect threats, misspellings, slang, coded language, and context-dependent cases.
5. Before bypassing AI for unflagged content in any real workflow, validate the pre-filter on a large, representative, manually labeled dataset and measure recall and false negatives.
6. SQLite is for local development and a single process. It is not a shared, high-throughput cache for production-scale traffic. High-volume deployment needs a queue/stream, horizontally scaled workers, shared cache, rate limits, observability, load testing, and security review.
7. Do not automatically reject or block a person or transaction based only on a model result. Use human review for consequential decisions.

## Privacy and public repository checklist

- This repository contains generic names and synthetic examples only.
- No company name, internal endpoint, real payload, customer record, or API key should be committed.
- Do not send personal, customer, or confidential text to an external API without authorization.
- Keep `.env` local; only `.env.example` belongs in Git.

# Quotation Microservice (FastAPI)

Features:
- POST `/quote` calculates line totals and grand total.
- Returns English and Arabic email drafts summarizing prices, delivery, and notes.
- Optional OpenAI integration: if `OPENAI_API_KEY` is set, the service will attempt to craft nicer emails. Otherwise it uses a deterministic mock (no keys required).
- Tests included (pytest).
- Dockerfile included.

## Run locally (no OpenAI key needed)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# ensure mock mode (no OPENAI_API_KEY) or set MOCK_LLM=1
uvicorn app.main:app --reload

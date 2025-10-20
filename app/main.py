from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.utils import compute_line_totals, format_currency
from app.llm import generate_email_drafts
from app.schemas import QuoteRequest, QuoteResponse, LineResult

app = FastAPI(title="Quotation Microservice")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# --- Endpoint ---
@app.post("/quote", response_model=QuoteResponse)
async def create_quote(req: QuoteRequest):
    if not req.items:
        raise HTTPException(status_code=400, detail="items must be a non-empty list")
    line_results = compute_line_totals(req.items)
    grand_total = round(sum(l["line_total"] for l in line_results), 2)

    # Prepare a plain payload for the LLM (or mock)
    llm_input = {
        "client_name": req.client.name,
        "contact": req.client.contact,
        "currency": req.currency,
        "delivery_terms": req.delivery_terms,
        "notes": req.notes,
        "items": line_results,
        "grand_total": grand_total,
    }

    en_subject, en_body, ar_subject, ar_body = await generate_email_drafts(llm_input)

    # build response
    items_out = [LineResult(**{
        "sku": l["sku"],
        "qty": l["qty"],
        "unit_cost": round(l["unit_cost"], 2),
        "margin_pct": round(l["margin_pct"], 2),
        "line_total": round(l["line_total"], 2),
    }) for l in line_results]

    return QuoteResponse(
        client=req.client,
        currency=req.currency,
        items=items_out,
        grand_total=round(grand_total, 2),
        email_draft_en=en_subject + "\n\n" + en_body,
        email_draft_ar=ar_subject + "\n\n" + ar_body,
    )

# Root health check
@app.get("/")
def root():
    return {"service": "quotation-microservice", "status": "ok"}

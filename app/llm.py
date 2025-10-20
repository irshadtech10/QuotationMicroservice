import os
import asyncio
from typing import Tuple, Dict, Any
import openai
from app.schemas import ModelResponse
from dotenv import load_dotenv

load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
USE_MOCK = not bool(OPENAI_API_KEY)
print(USE_MOCK)

if not USE_MOCK:
    openai.api_key = OPENAI_API_KEY
async def generate_email_drafts(payload: Dict[str, Any]) -> Tuple[str, str]:
    if USE_MOCK:
        return _mock_email(payload)
    items_text = "\n".join(
    [f"- {i['sku']}: qty {i['qty']}, unit {i['unit_cost']}, margin {i['margin_pct']}%, line_total {i['line_total']}" 
     for i in payload["items"]])

    system = "You are an assistant that writes concise business quotation emails in English and Arabic."
    user_prompt = f"""
    Client: {payload['client_name']} ({payload['contact']})
    Currency: {payload['currency']}
    Delivery: {payload['delivery_terms']}
    Notes: {payload['notes']}
    Items: {items_text}
    Grand total: {payload['grand_total']}
    Requirements:
    - English: brief subject, 3 short paragraphs (greeting, summary & next steps, closing)
    - Arabic: same structure in Modern Standard Arabic
    - Each draft under ~200 words
    """
    completion = openai.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        response_format=ModelResponse,
        max_tokens=500,
    )
    response = completion.choices[0].message.parsed
    return response.en_subject, response.en_body,response.ar_subject, response.ar_body
    
def _mock_email(payload):
    """
    Deterministic simple templates used when OpenAI key is not available.
    """
    total = payload["grand_total"]
    currency = payload["currency"]
    client = payload["client_name"]
    delivery = payload.get("delivery_terms", "")
    notes = payload.get("notes", "")

    en_subject = f"Quotation for {client} — Total {total:,.2f} {currency}"
    en_body = (
        f"Hello {client},\n\n"
        f"Please find our quotation below. Grand total: {total:,.2f} {currency}.\n"
        f"Delivery terms: {delivery}.\n"
        f"Notes: {notes or '—'}\n\n"
        "If you would like to proceed, please confirm and we'll prepare the proforma invoice.\n\n"
        "Best regards,\nSales Team"
    )

    ar_subject = f"عرض سعر لـ {client} — الإجمالي {total:,.2f} {currency}"
    ar_body = (
        f"السلام عليكم {client}،\n\n"
        f"نرفق عرض السعر. الإجمالي: {total:,.2f} {currency}.\n"
        f"شروط التسليم: {delivery}.\n"
        f"ملاحظات: {notes or '—'}\n\n"
        "للمتابعة، يرجى تأكيدكم لنقوم بإعداد الفاتورة المبدئية.\n\n"
        "مع التحية،\nفريق المبيعات"
    )
    

    return en_subject, en_body, ar_subject, ar_body

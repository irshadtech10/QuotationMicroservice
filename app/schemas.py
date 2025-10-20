import pydantic
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
class Client(BaseModel):
    name: str
    contact: EmailStr
    lang: Optional[str] = Field("en", description="preferred language: 'en' or 'ar'")

class Item(BaseModel):
    sku: str
    qty: int = Field(..., ge=0)
    unit_cost: float = Field(..., ge=0)
    margin_pct: float = Field(..., ge=0)

class QuoteRequest(BaseModel):
    client: Client
    currency: str = Field(..., min_length=1)
    items: List[Item]
    delivery_terms: Optional[str] = ""
    notes: Optional[str] = ""

class LineResult(BaseModel):
    sku: str
    qty: int
    unit_cost: float
    margin_pct: float
    line_total: float

class QuoteResponse(BaseModel):
    client: Client
    currency: str
    items: List[LineResult]
    grand_total: float
    email_draft_en: str
    email_draft_ar: str
    
class ModelResponse(BaseModel):
    en_subject: str
    en_body: str
    ar_subject: str
    ar_body: str
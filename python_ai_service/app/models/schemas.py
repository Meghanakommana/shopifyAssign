from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class ProcessQuestionRequest(BaseModel):
    question: str
    store_id: str

class ProcessQuestionResponse(BaseModel):
    answer: str
    confidence: str
    shopifyql_query: Optional[str] = None
    data_insights: Optional[Dict[str, Any]] = None
    processing_time_ms: Optional[float] = None
    timestamp: datetime = datetime.utcnow()

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

class IntentAnalysis(BaseModel):
    category: str  # 'sales', 'inventory', 'customers'
    time_period: Optional[str] = None
    metrics: list[str]
    products: Optional[list[str]] = None
    confidence: float

class ShopifyQLQuery(BaseModel):
    query: str
    intent: IntentAnalysis
    validation_result: Optional[Dict[str, Any]] = None

class QueryResult(BaseModel):
    success: bool
    data: Optional[list[Dict[str, Any]]] = None
    error_message: Optional[str] = None
    row_count: Optional[int] = None

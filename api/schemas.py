from pydantic import BaseModel
from typing import Dict, Any, Optional

class HumanizeRequest(BaseModel):
    text: str
    tone: str = "Natural"

class HumanizeResponse(BaseModel):
    original_text: str
    humanized_text: str
    tone_detected: str
    input_metrics: Optional[Dict[str, Any]] = None
    output_metrics: Optional[Dict[str, Any]] = None
    readability_score: float
    comparison: Dict[str, Any]
    processing_time: float

class IngestionResponse(BaseModel):
    status: str
    processed_human_texts: int

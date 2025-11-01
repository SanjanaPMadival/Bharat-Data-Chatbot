from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class QueryCreate(BaseModel):
    """Model for incoming query requests"""
    email: str
    message: str
    provider: Optional[str] = None  # For specifying LLM provider (e.g., 'gemini')

class QueryResponse(BaseModel):
    """Model for query responses"""
    answer: str
    sources: List[str] = []
    suggested_topics: List[str] = []  # Follow-up topics based on the current query

class QueryInDB(BaseModel):
    """Model for how queries are stored in MongoDB"""
    email: str
    question: str
    response: str
    sources: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    topic: Optional[str] = None  # General topic area (e.g., "rainfall", "crop_production")

# Pre-defined topic suggestions for agriculture and climate patterns
AGRICULTURE_CLIMATE_TOPICS = [
    "Crop Production Trends",
    "Rainfall Patterns",
    "State-wise Agriculture",
    "Climate Impact on Crops",
    "Seasonal Variations",
    "Agricultural Economy",
    "Weather Patterns",
    "Production Statistics",
    "Regional Analysis",
    "Historical Trends"
]

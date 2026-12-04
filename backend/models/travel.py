from typing import List, Optional
from pydantic import BaseModel

class TravelRequest(BaseModel):
    origin: str
    destination: Optional[str] = None
    budget: float
    days: int
    interests: List[str] = []
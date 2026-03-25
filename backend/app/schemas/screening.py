from pydantic import BaseModel
from typing import Optional, List
from app.models.candidate import Scores, Insights

class ScreeningRequest(BaseModel):
    candidate_name: str
    email: Optional[str] = None
    resume_text: str
    job_description_text: str
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None

class ScreeningResponse(BaseModel):
    candidate_id: Optional[str] = None
    level_processed: str
    scores: Scores
    insights: Insights
    
    # Final reasoning/explanation from Decision Agent
    explanation: Optional[str] = None

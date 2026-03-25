from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class Scores(BaseModel):
    match_score: Optional[float] = None
    profile_quality_score: Optional[float] = None
    activity_score: Optional[float] = None
    authenticity_score: Optional[float] = None

class Insights(BaseModel):
    strengths: List[str] = []
    weaknesses: List[str] = []
    missing_skills: List[str] = []
    risk_level: Optional[str] = None # Low, Medium, High

class CandidateDB(BaseModel):
    candidate_name: str
    email: Optional[str] = None
    resume_text: str
    jd_id: Optional[str] = None
    level_processed: str # basic, intermediate, advanced
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    
    scores: Scores = Field(default_factory=Scores)
    insights: Insights = Field(default_factory=Insights)
    raw_analysis: Dict[str, Any] = {}
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class JobDescriptionDB(BaseModel):
    title: str
    description_text: str
    required_skills: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

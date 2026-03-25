from typing import TypedDict, Optional, List, Dict, Any
from typing_extensions import Annotated
import operator

class AgentState(TypedDict):
    # Inputs
    candidate_name: str
    resume_text: str
    job_description_text: str
    github_url: Optional[str]
    linkedin_url: Optional[str]
    portfolio_url: Optional[str]
    level: str # basic, intermediate, advanced
    
    # Outputs from specific agents
    resume_analysis: Dict[str, Any]
    jd_analysis: Dict[str, Any]
    github_analysis: Dict[str, Any]
    linkedin_analysis: Dict[str, Any]
    portfolio_analysis: Dict[str, Any]
    verification_results: Dict[str, Any]
    
    # Final Decision
    final_output: Dict[str, Any]

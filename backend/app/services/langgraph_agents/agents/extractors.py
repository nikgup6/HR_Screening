import os
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.config import settings
from app.services.langgraph_agents.state import AgentState

def get_llm():
    # Will use Groq with fallback logic, e.g., to Gemini API if rate limits are hit
    groq_api_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY")
    google_api_key = settings.GOOGLE_API_KEY or os.getenv("GOOGLE_API_KEY")
    
    primary_llm = None
    fallback_llm = None
    
    if groq_api_key:
        primary_llm = ChatGroq(temperature=0, model_name="llama-3.3-70b-versatile", api_key=groq_api_key)
        
    if google_api_key:
        fallback_llm = ChatGoogleGenerativeAI(temperature=0, model="gemini-1.5-pro", google_api_key=google_api_key)
        
    if primary_llm and fallback_llm:
        return primary_llm.with_fallbacks([fallback_llm])
    elif primary_llm:
        return primary_llm
    elif fallback_llm:
        return fallback_llm
        
    return None

def extract_resume_node(state: AgentState):
    llm = get_llm()
    if not llm:
        return {"resume_analysis": {"error": "LLM not configured"}}

    prompt = ChatPromptTemplate.from_template(
        "Extract key skills, years of experience, and role titles from the following resume. "
        "Return the output strictly in JSON format with keys: 'skills' (list), 'experience_years' (number), 'roles' (list). \n\n"
        "Resume:\n{resume_text}"
    )

    parser = JsonOutputParser()
    chain = prompt | llm | parser
    
    try:
        res = chain.invoke({"resume_text": state["resume_text"]})
        return {"resume_analysis": res}
    except Exception as e:
        print(f"Error in extract_resume_node: {str(e)}")
        return {"resume_analysis": {"error": str(e)}}

def extract_jd_node(state: AgentState):
    llm = get_llm()
    if not llm:
        return {"jd_analysis": {"error": "LLM not configured"}}

    prompt = ChatPromptTemplate.from_template(
        "Extract the required skills, minimum experience years, and core responsibilities from this Job Description. "
        "Return the output strictly in JSON format with keys: 'required_skills' (list), 'min_experience_years' (number), 'responsibilities' (list). \n\n"
        "Job Description:\n{jd_text}"
    )

    parser = JsonOutputParser()
    chain = prompt | llm | parser
    
    try:
        res = chain.invoke({"jd_text": state["job_description_text"]})
        return {"jd_analysis": res}
    except Exception as e:
        print(f"Error in extract_jd_node: {str(e)}")
        return {"jd_analysis": {"error": str(e)}}

def extract_github_node(state: AgentState):
    # Dummy representation for GH analysis, ideally fetches from GitHub API or does an LLM summary
    url = state.get("github_url")
    if not url:
        return {"github_analysis": {"status": "skipped", "reason": "No URL provided"}}
    
    return {"github_analysis": {"repo_activity": "High", "languages_used": ["Python", "JavaScript"]}}

def extract_linkedin_node(state: AgentState):
    url = state.get("linkedin_url")
    if not url:
        return {"linkedin_analysis": {"status": "skipped", "reason": "No URL provided"}}
    
    return {"linkedin_analysis": {"profile_completeness": "High", "consistency": "Good"}}

def extract_portfolio_node(state: AgentState):
    url = state.get("portfolio_url")
    if not url:
        return {"portfolio_analysis": {"status": "skipped", "reason": "No URL provided"}}
    
    return {"portfolio_analysis": {"relevance": "Medium", "quality": "Good"}}

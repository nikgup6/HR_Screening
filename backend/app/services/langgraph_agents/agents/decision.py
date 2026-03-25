from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.services.langgraph_agents.state import AgentState
from app.services.langgraph_agents.agents.extractors import get_llm

def decision_node(state: AgentState):
    llm = get_llm()
    if not llm:
        return {"final_output": {"error": "LLM not configured"}}

    prompt = ChatPromptTemplate.from_template(
        "You are an expert HR AI Agent. Review the following data and provide a final evaluation.\n"
        "Candidate Data:\n"
        "Resume Analysis: {resume_analysis}\n"
        "JD Analysis: {jd_analysis}\n"
        "GitHub: {github_analysis}, LinkedIn: {linkedin_analysis}, Portfolio: {portfolio_analysis}\n"
        "Verification: {verification_results}\n\n"
        "Return the output STRICTLY in JSON format with exactly these keys:\n"
        "{{ 'match_score': (0-100 integer), 'strengths': [list of str], 'weaknesses': [list of str], "
        "'explanation': 'string', 'authenticity_score': (0-100 integer, if applicable), "
        "'risk_level': 'Low/Medium/High' }}\n"
    )

    parser = JsonOutputParser()
    chain = prompt | llm | parser

    try:
        res = chain.invoke({
            "resume_analysis": state.get("resume_analysis"),
            "jd_analysis": state.get("jd_analysis"),
            "github_analysis": state.get("github_analysis"),
            "linkedin_analysis": state.get("linkedin_analysis"),
            "portfolio_analysis": state.get("portfolio_analysis"),
            "verification_results": state.get("verification_results")
        })
        return {"final_output": res}
    except Exception as e:
        print(f"Error in decision_node: {str(e)}")
        return {"final_output": {"error": str(e)}}

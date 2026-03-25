from langgraph.graph import StateGraph, END
from app.services.langgraph_agents.state import AgentState
from app.services.langgraph_agents.agents.extractors import (
    extract_resume_node, extract_jd_node, extract_github_node,
    extract_linkedin_node, extract_portfolio_node
)
from app.services.langgraph_agents.agents.validators import verify_companies_node
from app.services.langgraph_agents.agents.decision import decision_node

def build_graph():
    workflow = StateGraph(AgentState)

    # Add Nodes
    workflow.add_node("extract_resume", extract_resume_node)
    workflow.add_node("extract_jd", extract_jd_node)
    workflow.add_node("extract_github", extract_github_node)
    workflow.add_node("extract_linkedin", extract_linkedin_node)
    workflow.add_node("extract_portfolio", extract_portfolio_node)
    workflow.add_node("verify_companies", verify_companies_node)
    workflow.add_node("decision", decision_node)

    # Set Entry Point
    workflow.set_entry_point("extract_resume")

    # Resume extracts features -> JD extracts features
    workflow.add_edge("extract_resume", "extract_jd")

    # Conditional routing after JD node based on level
    def route_after_jd(state: AgentState):
        if state["level"] == "basic":
            return "decision"
        elif state["level"] in ["intermediate", "advanced"]:
            return "extract_github"
        return "decision"

    workflow.add_conditional_edges("extract_jd", route_after_jd)

    # Intermediate flow
    workflow.add_edge("extract_github", "extract_linkedin")
    workflow.add_edge("extract_linkedin", "extract_portfolio")

    # Conditional routing after Portfolio node based on level
    def route_after_portfolio(state: AgentState):
        if state["level"] == "advanced":
            return "verify_companies"
        return "decision"

    workflow.add_conditional_edges("extract_portfolio", route_after_portfolio)

    # Advanced flow ends at Verification, then to Decision
    workflow.add_edge("verify_companies", "decision")
    
    # Final output
    workflow.add_edge("decision", END)

    return workflow.compile()

screening_graph = build_graph()

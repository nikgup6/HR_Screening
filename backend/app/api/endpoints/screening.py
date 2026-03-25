from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.schemas.screening import ScreeningResponse
from app.services.langgraph_agents.graph import screening_graph
from app.models.candidate import CandidateDB, Scores, Insights
from app.services.db import db_worker

router = APIRouter()

async def process_candidate(
    candidate_name: str,
    level: str,
    email: str = None,
    job_description_text: str = None,
    resume_file: UploadFile = None
):
    if not resume_file:
        raise HTTPException(status_code=400, detail="Resume file is required")
        
    file_bytes = await resume_file.read()
    from app.services.pdf_parser import extract_from_pdf
    pdf_data = extract_from_pdf(file_bytes)

    # Initialize state
    initial_state = {
        "candidate_name": candidate_name,
        "resume_text": pdf_data["text"],
        "job_description_text": job_description_text or "",
        "github_url": pdf_data["github_url"],
        "linkedin_url": pdf_data["linkedin_url"],
        "portfolio_url": pdf_data["portfolio_url"],
        "level": level
    }

    try:
        # Run graph
        result = screening_graph.invoke(initial_state)
        final_output = result.get("final_output", {})
        
        if "error" in final_output:
            print(f"Final Decision Error: {final_output['error']}")
            raise HTTPException(status_code=500, detail=f"LLM Agent Error: {final_output['error']}")
            
        for key, val in result.items():
            if isinstance(val, dict) and "error" in val:
                print(f"Agent Warning in {key}: {val['error']}")

        # Prepare DB Model
        candidate_db = CandidateDB(
            candidate_name=candidate_name,
            email=email,
            resume_text=pdf_data["text"],
            level_processed=level,
            github_url=pdf_data["github_url"],
            linkedin_url=pdf_data["linkedin_url"],
            portfolio_url=pdf_data["portfolio_url"],
            scores=Scores(
                match_score=final_output.get("match_score"),
                authenticity_score=final_output.get("authenticity_score")
            ),
            insights=Insights(
                strengths=final_output.get("strengths", []),
                weaknesses=final_output.get("weaknesses", []),
                risk_level=final_output.get("risk_level")
            ),
            raw_analysis={
                "resume": result.get("resume_analysis"),
                "jd": result.get("jd_analysis"),
                "github": result.get("github_analysis"),
                "linkedin": result.get("linkedin_analysis"),
                "portfolio": result.get("portfolio_analysis"),
                "verification": result.get("verification_results")
            }
        )
        
        # Save to DB
        insert_result = await db_worker.db["candidates"].insert_one(candidate_db.model_dump(by_alias=True, exclude={"id"}))
        
        return ScreeningResponse(
            candidate_id=str(insert_result.inserted_id),
            level_processed=level,
            scores=candidate_db.scores,
            insights=candidate_db.insights,
            explanation=final_output.get("explanation")
        )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/basic", response_model=ScreeningResponse)
async def screen_basic(
    resume_file: UploadFile = File(...),
    candidate_name: str = Form(...),
    email: str = Form(None),
    job_description_text: str = Form(...)
):
    return await process_candidate(candidate_name, "basic", email, job_description_text, resume_file)


@router.post("/intermediate", response_model=ScreeningResponse)
async def screen_intermediate(
    resume_file: UploadFile = File(...),
    candidate_name: str = Form(...),
    email: str = Form(None),
    job_description_text: str = Form(...)
):
    return await process_candidate(candidate_name, "intermediate", email, job_description_text, resume_file)


@router.post("/advanced", response_model=ScreeningResponse)
async def screen_advanced(
    resume_file: UploadFile = File(...),
    candidate_name: str = Form(...),
    email: str = Form(None),
    job_description_text: str = Form(...)
):
    return await process_candidate(candidate_name, "advanced", email, job_description_text, resume_file)

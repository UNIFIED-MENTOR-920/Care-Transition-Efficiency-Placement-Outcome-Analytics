from fastapi import APIRouter, Query
from pydantic import BaseModel
from app.services.data_service import data_service
from app.ml.copilot_engine import generate_executive_briefing, answer_copilot_question

router = APIRouter()


class CopilotQueryRequest(BaseModel):
    query: str


@router.get("/briefing", summary="Generate Executive Briefing")
def get_executive_briefing():
    df = data_service.get_df_engineered()
    return generate_executive_briefing(df)


@router.post("/query", summary="Ask CareFlow AI Copilot")
def ask_copilot(request: CopilotQueryRequest):
    df = data_service.get_df_engineered()
    return answer_copilot_question(request.query, df)

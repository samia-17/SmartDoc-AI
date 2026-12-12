from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from database import engine
from models import Document
from schemas import AIAnalysisResponse, AgentRequest, AgentResponse
from services.agent_service import ask_agent
from services.gemini_service import analyze_document


router = APIRouter(tags=["AI"])


@router.post(
    "/documents/{document_id}/analyze",
    response_model=AIAnalysisResponse,
)
def analyze_document_endpoint(document_id: int):
    with Session(engine) as db:
        document = db.get(Document, document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        try:
            result = analyze_document(document.content)

            document.ai_summary = result["summary"]
            db.commit()
            db.refresh(document)

            return result

        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail="AI analysis failed",
            )


@router.post("/agent/ask", response_model=AgentResponse)
def agent_ask(request: AgentRequest):
    with Session(engine) as db:
        try:
            answer = ask_agent(db, request.message)
            return AgentResponse(answer=answer)

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Agent request failed",
            )
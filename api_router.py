"""FastAPI routes for transcript RAG operations."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from auth import require_api_key
from rag.answering import answer_question
from rag.ingestion.pipeline import ingest_transcripts

# Protect all RAG endpoints using the existing API-key authentication.
router = APIRouter(
    prefix="/rag",
    tags=["RAG"],
    dependencies=[Depends(require_api_key)]
)

class QuestionRequest(BaseModel):
    """Request schema for transcript questions."""
    
    question: str = Field(min_length=1)
    
@router.post("/ask")
def ask_transcripts(request: QuestionRequest) -> dict:
    """Answer a question using the indexed transcripts."""
    
    try:
        return answer_question(request.question)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail = str(error),
        ) from error
        
@router.post("/ingest")
def ingest_transcript_files() -> dict:
    """Ingest local transcript files into the RAG indexes."""
    
    try:
        chunk_count = ingest_transcripts()
        
        return {
            "status": "success",
            "chunked_indexed": chunk_count,
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail = "Transcript ingestion failed.",
        ) from error
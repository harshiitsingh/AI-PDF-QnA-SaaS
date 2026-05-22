from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database import Document, Chunk
from app.models.schemas import DocumentResponse, ChunkResponse, SummarizeRequest, SummarizeResponse
from app.services.summarizer import DocumentSummarizer

router = APIRouter()

document_summarizer = DocumentSummarizer()


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str, db: Session = Depends(get_db)):
    """Get document details by ID."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all documents."""
    documents = db.query(Document).offset(skip).limit(limit).all()
    return documents


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str, db: Session = Depends(get_db)):
    """Delete a document and all its chunks."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db.delete(document)
    db.commit()
    return {"message": "Document deleted successfully"}


@router.get("/documents/{document_id}/chunks", response_model=list[ChunkResponse])
async def get_document_chunks(document_id: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all chunks for a document."""
    chunks = db.query(Chunk).filter(Chunk.document_id == document_id).offset(skip).limit(limit).all()
    return chunks


@router.post("/documents/{document_id}/summarize", response_model=SummarizeResponse)
async def summarize_document(document_id: str, request: SummarizeRequest, db: Session = Depends(get_db)):
    """Summarize a document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if document.status != "completed":
        raise HTTPException(status_code=400, detail="Document is not ready for summarization")
    
    try:
        summary = document_summarizer.summarize_document(
            document_id=document_id,
            db=db,
            summary_type=request.summary_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")
    
    return SummarizeResponse(
        summary=summary,
        document_id=document_id
    )

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database import Document, Chunk
from app.models.schemas import DocumentResponse
from app.core.config import settings
from app.services.pdf_processor import PDFProcessor
from app.services.chunker import TextChunker
from app.services.embeddings import EmbeddingGenerator
from app.services.vector_store import VectorStore
import os
import uuid
from pathlib import Path

router = APIRouter()

pdf_processor = PDFProcessor()
text_chunker = TextChunker()
embedding_generator = EmbeddingGenerator()
vector_store = VectorStore(embedding_generator)


def process_pdf_document(document_id: str, file_path: str, db: Session):
    """Background task to process PDF and create chunks with embeddings."""
    try:
        # Extract text from PDF
        pages_text = pdf_processor.extract_text(file_path)
        
        # Chunk the text
        chunks_data = text_chunker.chunk_pages(pages_text)
        
        # Validate chunks
        if not text_chunker.validate_chunks(chunks_data):
            raise Exception("Chunk validation failed")
        
        # Save chunks to database
        chunks = []
        for chunk_data in chunks_data:
            chunk = Chunk(
                document_id=document_id,
                text=chunk_data["text"],
                page_number=chunk_data.get("page_number"),
                chunk_index=chunk_data["chunk_index"]
            )
            db.add(chunk)
            chunks.append(chunk)
        
        db.commit()
        
        # Generate embeddings for chunks
        for chunk in chunks:
            db.refresh(chunk)
            vector_store.add_embeddings_to_chunk(chunk, db)
        
        # Update document status
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "completed"
            document.total_chunks = len(chunks_data)
        
        db.commit()
    except Exception as e:
        # Update document status to failed
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "failed"
        db.commit()
        raise e


@router.post("/upload", response_model=DocumentResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Upload a PDF file for processing."""
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size
    file_content = await file.read()
    if len(file_content) > settings.max_file_size:
        raise HTTPException(status_code=400, detail="File size exceeds maximum limit")
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    
    # Save file
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    # Create document record in database
    document = Document(
        filename=file.filename,
        file_path=file_path,
        file_size=len(file_content),
        status="processing"
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    
    # Add background task to process PDF
    background_tasks.add_task(process_pdf_document, document.id, file_path, db)
    
    return document


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str, db: Session = Depends(get_db)):
    """Get document by ID."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all documents."""
    documents = db.query(Document).offset(skip).limit(limit).all()
    return documents

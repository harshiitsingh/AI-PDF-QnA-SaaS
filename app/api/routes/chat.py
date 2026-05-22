from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.schemas import ChatRequest, ChatResponse, ChatSessionCreate, ChatSessionResponse, MessageResponse
from app.models.database import ChatSession, Message
from app.services.rag_pipeline import RAGPipeline
from typing import List

router = APIRouter()

rag_pipeline = RAGPipeline()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message and get AI response using RAG pipeline."""
    # Get session to retrieve document_id
    session = db.query(ChatSession).filter(ChatSession.id == request.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Save user message
    user_message = Message(
        session_id=request.session_id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    
    # Generate response using RAG pipeline
    try:
        result = rag_pipeline.generate_response(
            query=request.message,
            document_id=session.document_id,
            db=db
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")
    
    # Save assistant message
    assistant_message = Message(
        session_id=request.session_id,
        role="assistant",
        content=result["response"],
        citations=result["citations"]
    )
    db.add(assistant_message)
    db.commit()
    
    return ChatResponse(
        message=result["response"],
        citations=result["citations"],
        session_id=request.session_id
    )


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message and get streaming AI response using RAG pipeline."""
    # Get session to retrieve document_id
    session = db.query(ChatSession).filter(ChatSession.id == request.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Save user message
    user_message = Message(
        session_id=request.session_id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    db.commit()
    
    async def generate():
        try:
            full_response = ""
            for chunk in rag_pipeline.generate_streaming_response(
                query=request.message,
                document_id=session.document_id,
                db=db
            ):
                full_response += chunk
                yield chunk
            
            # Save assistant message after streaming completes
            assistant_message = Message(
                session_id=request.session_id,
                role="assistant",
                content=full_response,
                citations=[]
            )
            db.add(assistant_message)
            db.commit()
        except Exception as e:
            yield f"\n[Error: {str(e)}]"
    
    return StreamingResponse(generate(), media_type="text/plain")


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_session(session: ChatSessionCreate, db: Session = Depends(get_db)):
    """Create a new chat session."""
    new_session = ChatSession(
        document_id=session.document_id
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all chat sessions."""
    sessions = db.query(ChatSession).offset(skip).limit(limit).all()
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """Get a specific chat session."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(session_id: str, db: Session = Depends(get_db)):
    """Get all messages for a session."""
    messages = db.query(Message).filter(Message.session_id == session_id).all()
    return messages

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DocumentBase(BaseModel):
    filename: str
    file_size: Optional[int] = None


class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: str
    upload_date: datetime
    status: str
    total_chunks: int
    
    class Config:
        from_attributes = True


class ChunkResponse(BaseModel):
    id: str
    document_id: str
    text: str
    page_number: Optional[int]
    chunk_index: int
    
    class Config:
        from_attributes = True


class ChatSessionBase(BaseModel):
    document_id: str


class ChatSessionCreate(ChatSessionBase):
    pass


class ChatSessionResponse(ChatSessionBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class MessageBase(BaseModel):
    role: str
    content: str
    citations: Optional[dict] = None


class MessageCreate(MessageBase):
    session_id: str


class MessageResponse(MessageBase):
    id: str
    session_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    message: str
    citations: Optional[List[dict]] = None
    session_id: str


class SummarizeRequest(BaseModel):
    document_id: str
    summary_type: str = "medium"  # short, medium, long


class SummarizeResponse(BaseModel):
    summary: str
    document_id: str


class HealthResponse(BaseModel):
    status: str
    version: str

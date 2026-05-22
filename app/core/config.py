from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    app_name: str = "AI PDF Q&A SaaS"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/pdf_qa_db"
    postgres_user: str = "user"
    postgres_password: str = "password"
    postgres_db: str = "pdf_qa_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Groq API
    groq_api_key: Optional[str] = None
    
    # Hugging Face
    huggingface_api_key: Optional[str] = None
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # File Upload
    max_file_size: int = 10485760  # 10MB
    upload_dir: str = "./uploads"
    
    # Chunking
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # RAG
    top_k_results: int = 5
    temperature: float = 0.7
    max_tokens: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

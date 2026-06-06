from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate
from sqlalchemy.orm import Session
from app.models.database import Chunk, Document
from app.core.config import settings
from typing import List
import os


class DocumentSummarizer:
    """Service for summarizing PDF documents using LangChain and map-reduce approach."""
    
    def __init__(self):
        self.llm = None
        self._init_llm()
    
    def _init_llm(self):
        """Initialize LangChain LLM with Groq API."""
        if settings.groq_api_key:
            # Configure OpenAI-compatible client for Groq
            os.environ["OPENAI_API_KEY"] = settings.groq_api_key
            os.environ["OPENAI_API_BASE"] = "https://api.groq.com/openai/v1"
            
            self.llm = OpenAI(
                model="llama3-8b-8192",
                temperature=0.3,
                max_tokens=500,
                openai_api_key=settings.groq_api_key,
                openai_api_base="https://api.groq.com/openai/v1"
            )
        else:
            raise Exception("GROQ_API_KEY not set in environment variables")
    
    def summarize_document(
        self,
        document_id: str,
        db: Session,
        summary_type: str = "medium"
    ) -> str:
        """
        Summarize a document using map-reduce approach.
        
        Args:
            document_id: Document ID to summarize
            db: Database session
            summary_type: Type of summary (short, medium, long)
            
        Returns:
            Document summary
        """
        # Get document chunks
        chunks = db.query(Chunk).filter(Chunk.document_id == document_id).all()
        
        if not chunks:
            raise Exception("No chunks found for document")
        
        # Set summary length based on type
        max_length = self._get_summary_length(summary_type)
        
        # If document is small enough, summarize directly
        if len(chunks) <= 3:
            full_text = "\n\n".join([chunk.text for chunk in chunks])
            return self._generate_summary(full_text, max_length)
        
        # Map-reduce summarization for larger documents
        return self._map_reduce_summarize(chunks, max_length)
    
    def _get_summary_length(self, summary_type: str) -> int:
        """Get max tokens for summary based on type."""
        lengths = {
            "short": 200,
            "medium": 500,
            "long": 1000
        }
        return lengths.get(summary_type, 500)
    
    def _map_reduce_summarize(self, chunks: List[Chunk], max_length: int) -> str:
        """
        Perform map-reduce summarization.
        
        Args:
            chunks: List of document chunks
            max_length: Maximum length of final summary
            
        Returns:
            Document summary
        """
        # Map: Summarize each chunk
        chunk_summaries = []
        for chunk in chunks:
            chunk_summary = self._generate_summary(chunk.text, 150)
            chunk_summaries.append(chunk_summary)
        
        # Reduce: Combine chunk summaries
        combined_summaries = "\n\n".join(chunk_summaries)
        final_summary = self._generate_summary(combined_summaries, max_length)
        
        return final_summary
    
    def _generate_summary(self, text: str, max_tokens: int) -> str:
        """
        Generate summary for given text using LangChain.
        
        Args:
            text: Text to summarize
            max_tokens: Maximum tokens for summary
            
        Returns:
            Generated summary
        """
        # Create prompt template for summarization
        prompt_template = PromptTemplate(
            template="You are a helpful assistant that creates concise, accurate summaries of text.\n\nPlease summarize the following text in {max_tokens} tokens or less:\n\n{text}\n\nSummary:",
            input_variables=["max_tokens", "text"]
        )
        
        # Format the prompt
        formatted_prompt = prompt_template.format(
            max_tokens=max_tokens,
            text=text
        )
        
        try:
            response = self.llm(formatted_prompt)
            return response
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")

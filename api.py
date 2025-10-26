"""
FastAPI backend for RAGScope.

This module provides REST API endpoints for the RAG pipeline,
enabling the frontend to interact with the system.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

from src.pipeline import RAGPipeline
from src.utils import log_pipeline_step

# Initialize FastAPI app
app = FastAPI(
    title="RAGScope API",
    description="Glass Box RAG Analysis Framework",
    version="0.1.0-iteration-1",
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Global pipeline instance (initialized on startup)
pipeline: Optional[RAGPipeline] = None


class QueryRequest(BaseModel):
    """Request model for /query endpoint."""
    question: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What was Nvidia's revenue in 2025?"
            }
        }


class IngestRequest(BaseModel):
    """Request model for /ingest endpoint."""
    force_reingest: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "force_reingest": False
            }
        }


@app.on_event("startup")
async def startup_event():
    """
    Initialize the RAG pipeline on server startup.
    
    This ensures the system is ready to handle queries immediately.
    If embeddings are cached, this will be very fast (~1-2 seconds).
    If first run, this will take ~60-90 seconds to process the PDF.
    """
    global pipeline
    
    log_pipeline_step("Starting RAGScope API", "Initializing pipeline...")
    
    try:
        pipeline = RAGPipeline()
        ingestion_result = pipeline.ingest_document(force_reingest=False)
        
        log_pipeline_step(
            "Startup complete",
            f"Status: {ingestion_result['status']}, "
            f"Chunks: {ingestion_result['chunk_count']}, "
            f"Time: {ingestion_result['ingestion_time_ms']}ms"
        )
        
    except Exception as e:
        log_pipeline_step("Startup error", str(e))
        raise


@app.get("/")
async def root():
    """Serve the main frontend HTML page."""
    return FileResponse("frontend/index.html")


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Dictionary containing system status and readiness
    """
    if pipeline is None or not pipeline.is_initialized:
        return {
            "status": "initializing",
            "ready": False,
            "message": "Pipeline is still initializing...",
        }
    
    return {
        "status": "healthy",
        "ready": True,
        "message": "RAGScope is ready to process queries",
        "version": "0.1.0-iteration-1",
    }


@app.post("/query")
async def query(request: QueryRequest):
    """
    Execute a RAG query.
    
    This is the main endpoint for querying the system. It returns the answer,
    sources, and comprehensive metadata for glass box visualization.
    
    Args:
        request: QueryRequest containing the user's question
    
    Returns:
        Dictionary containing answer, sources, retrieval scores, and metadata
    
    Raises:
        HTTPException: If pipeline is not initialized or query fails
    """
    if pipeline is None or not pipeline.is_initialized:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized. Please wait for startup to complete."
        )
    
    if not request.question or len(request.question.strip()) == 0:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )
    
    try:
        result = pipeline.query(request.question)
        return result
        
    except Exception as e:
        log_pipeline_step("Query error", str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )


@app.post("/ingest")
async def ingest(request: IngestRequest):
    """
    Trigger document ingestion.
    
    This endpoint allows manual re-ingestion of documents, useful for:
    - Testing different chunking strategies (future iterations)
    - Updating the document
    - Forcing a refresh of embeddings
    
    Args:
        request: IngestRequest with force_reingest flag
    
    Returns:
        Dictionary containing ingestion metadata
    
    Raises:
        HTTPException: If ingestion fails
    """
    if pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized"
        )
    
    try:
        result = pipeline.ingest_document(force_reingest=request.force_reingest)
        return result
        
    except Exception as e:
        log_pipeline_step("Ingestion error", str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@app.get("/chunks")
async def get_chunks():
    """
    Retrieve all document chunks for inspection.
    
    This endpoint supports the "Chunk Inspector" UI feature,
    allowing users to see exactly how the document was split.
    
    Returns:
        Dictionary containing all chunks with metadata
    
    Raises:
        HTTPException: If pipeline is not initialized
    """
    if pipeline is None or not pipeline.is_initialized:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized"
        )
    
    try:
        result = pipeline.get_all_chunks()
        return result
        
    except Exception as e:
        log_pipeline_step("Chunks retrieval error", str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve chunks: {str(e)}"
        )


if __name__ == "__main__":
    # Run the server
    # Use reload=False in production for better performance
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to True for development
        log_level="info",
    )

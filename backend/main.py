from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import json
import logging
from typing import List

from config import get_settings
from database import db
from models import (
    UserStoryInput,
    RetrievalRequest,
    RetrievalResponse,
    IngestionResponse,
    QualityAnalysisRequest,
    QualityAnalysisResponse
)
from retrieval import retrieval_service
from ingestion import ingestion_service
from quality import quality_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("Starting up application...")
    await db.connect_to_database()
    yield
    # Shutdown
    logger.info("Shutting down application...")
    await db.close_database_connection()


# Initialize FastAPI app
app = FastAPI(
    title="RAG User Stories API",
    description="API for RAG-based user story retrieval and management",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RAG User Stories API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "retrieve": "/api/retrieve",
            "ingest": "/api/ingest",
            "ingest_file": "/api/ingest/file",
            "clear": "/api/clear"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check database connection
        collection = db.get_collection()
        count = await collection.count_documents({})
        
        return {
            "status": "healthy",
            "database": "connected",
            "collection": settings.collection_name,
            "total_stories": count,
            "embedding_provider": settings.embedding_provider,
            "embedding_model": settings.embedding_model
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


@app.post("/api/retrieve", response_model=RetrievalResponse)
async def retrieve_stories(request: RetrievalRequest):
    """
    Retrieve relevant user stories based on a new user story input.
    
    Performs hybrid retrieval using:
    - Vector similarity search (semantic)
    - BM25 keyword search (lexical)
    
    Returns ranked results with combined scores.
    """
    try:
        logger.info(f"Retrieval request for story: {request.user_story.summary}")
        logger.info(f"Search config - Vector: {request.vector_weight}, BM25: {request.bm25_weight}, Top K: {request.top_k}")
        
        # Perform retrieval
        results = await retrieval_service.retrieve_relevant_stories(
            query_story=request.user_story,
            top_k=request.top_k,
            vector_weight=request.vector_weight,
            bm25_weight=request.bm25_weight
        )
        
        # Build response
        response = RetrievalResponse(
            query_story=request.user_story,
            results=results,
            total_found=len(results)
        )
        
        logger.info(f"Retrieval complete: {len(results)} results returned")
        return response
        
    except Exception as e:
        logger.error(f"Error in retrieval: {e}")
        error_msg = str(e)
        
        # Provide specific error messages for common issues
        if "rate limit" in error_msg.lower() or "429" in error_msg:
            raise HTTPException(
                status_code=429, 
                detail="API rate limit exceeded. Please wait a moment and try again."
            )
        elif "data" in error_msg and len(error_msg) < 10:
            raise HTTPException(
                status_code=500,
                detail="Embedding service error. The API may be rate limited. Please try again in a few seconds."
            )
        else:
            raise HTTPException(status_code=500, detail=f"Retrieval error: {error_msg}")


@app.post("/api/ingest", response_model=IngestionResponse)
async def ingest_stories(stories: List[dict]):
    """
    Ingest a list of user stories into the database.
    
    Each story will:
    1. Be normalized
    2. Get an embedding generated
    3. Be stored in MongoDB with the embedding
    """
    try:
        logger.info(f"Ingestion request for {len(stories)} stories")
        
        # Perform ingestion
        count = await ingestion_service.ingest_stories(stories)
        
        response = IngestionResponse(
            success=True,
            message=f"Successfully ingested {count} user stories",
            stories_ingested=count
        )
        
        logger.info(f"Ingestion complete: {count} stories ingested")
        return response
        
    except Exception as e:
        logger.error(f"Error in ingestion: {e}")
        raise HTTPException(status_code=500, detail=f"Ingestion error: {str(e)}")


@app.post("/api/ingest/file", response_model=IngestionResponse)
async def ingest_stories_from_file(file: UploadFile = File(...)):
    """
    Ingest user stories from an uploaded JSON file.
    
    The JSON file should contain an array of user story objects.
    """
    try:
        # Verify file type
        if not file.filename.endswith('.json'):
            raise HTTPException(status_code=400, detail="File must be a JSON file")
        
        logger.info(f"Processing uploaded file: {file.filename}")
        
        # Read file content
        content = await file.read()
        stories_data = json.loads(content)
        
        if not isinstance(stories_data, list):
            raise HTTPException(status_code=400, detail="JSON must contain an array of user stories")
        
        # Perform ingestion
        count = await ingestion_service.ingest_stories(stories_data)
        
        response = IngestionResponse(
            success=True,
            message=f"Successfully ingested {count} user stories from {file.filename}",
            stories_ingested=count
        )
        
        logger.info(f"File ingestion complete: {count} stories ingested")
        return response
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON file: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
    except Exception as e:
        logger.error(f"Error in file ingestion: {e}")
        raise HTTPException(status_code=500, detail=f"Ingestion error: {str(e)}")


@app.delete("/api/clear")
async def clear_collection():
    """
    Clear all user stories from the database.
    
    WARNING: This will delete all data!
    """
    try:
        logger.warning("Clearing collection - all data will be deleted")
        
        count = await ingestion_service.clear_collection()
        
        return {
            "success": True,
            "message": f"Cleared {count} documents from collection",
            "documents_deleted": count
        }
        
    except Exception as e:
        logger.error(f"Error clearing collection: {e}")
        raise HTTPException(status_code=500, detail=f"Clear error: {str(e)}")


@app.post("/api/analyze-quality", response_model=QualityAnalysisResponse)
async def analyze_story_quality(request: QualityAnalysisRequest):
    """
    Analyze the quality of a user story and provide a refined version.
    
    Evaluates:
    - Title/Summary quality
    - Description quality
    - Acceptance criteria quality
    - Overall clarity
    - Completeness
    
    Returns quality scores, strengths, weaknesses, and a refined story.
    """
    try:
        logger.info(f"Quality analysis request for story: {request.user_story.summary}")
        
        # Perform quality analysis
        analysis_response = quality_service.analyze_story(request.user_story)
        
        logger.info(f"Quality analysis complete. Overall score: {analysis_response.analysis.overall_score}/100")
        return analysis_response
        
    except Exception as e:
        logger.error(f"Error in quality analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Quality analysis error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True
    )

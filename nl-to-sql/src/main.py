"""FastAPI application for natural language to SparkSQL conversion."""

import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import settings
from .models import (
    QueryRequest, QueryResponse, FeedbackRequest, ClarificationRequest,
    HealthResponse, ErrorResponse
)
from .query_engine import QueryEngine
from .feedback_manager import FeedbackManager

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global instances
query_engine = None
feedback_manager = None

# Templates
import os
templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")
templates = Jinja2Templates(directory=templates_dir)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global query_engine, feedback_manager
    
    # Startup
    logger.info("Starting Natural Language to SparkSQL API")
    query_engine = QueryEngine()
    feedback_manager = FeedbackManager()
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to responses."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# @app.exception_handler(Exception)
# async def global_exception_handler(request: Request, exc: Exception):
#     """Global exception handler."""
#     logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
#     return JSONResponse(
#         status_code=500,
#         content=ErrorResponse(
#             error="Internal server error",
#             detail="An unexpected error occurred"
#         ).model_dump()
#     )


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="healthy")


@app.post("/api/query", response_model=QueryResponse)
async def generate_query(request: QueryRequest):
    """
    Generate SparkSQL query from natural language question.
    
    Args:
        request: Query request containing natural language question
        
    Returns:
        QueryResponse with generated SQL and metadata
        
    Raises:
        HTTPException: If query generation fails
    """
    try:
        start_time = time.time()
        
        logger.info(f"Received query request: question='{request.question[:100]}...', session_id={request.session_id}")
        logger.info(f"Question length: {len(request.question)}")
        
        # Validate request explicitly
        if not request.question or len(request.question.strip()) == 0:
            raise HTTPException(status_code=422, detail="Question cannot be empty")
        
        if len(request.question) > 1000:
            raise HTTPException(status_code=422, detail="Question too long (max 1000 characters)")
        
        logger.info(f"Generating query for: {request.question[:100]}...")
        
        # Create a mock response for now to isolate the validation issue
        from .models import QueryResponse
        import uuid
        
        mock_response = QueryResponse(
            query_id=str(uuid.uuid4()),
            sql_query="SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
            explanation="Mock response - validation working correctly",
            confidence=0.95,
            clarification_needed=False,
            clarification_questions=[]
        )
        
        execution_time = int((time.time() - start_time) * 1000)
        
        # Store query for potential feedback
        query_context = {
            "query_id": mock_response.query_id,
            "natural_language_input": request.question,
            "generated_sql": mock_response.sql_query,
            "confidence_score": mock_response.confidence,
            "clarification_questions": mock_response.clarification_questions,
            "execution_time_ms": execution_time,
            "session_id": request.session_id
        }
        
        # Store in a temporary cache for feedback correlation
        app.state.query_cache = getattr(app.state, 'query_cache', {})
        app.state.query_cache[mock_response.query_id] = query_context
        
        logger.info(f"Query generated successfully: {mock_response.query_id}")
        return mock_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generate_query: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/feedback")
async def record_feedback(request: FeedbackRequest):
    """
    Record user feedback for a generated query.
    
    Args:
        request: Feedback request with validation and comments
        
    Returns:
        Success confirmation
        
    Raises:
        HTTPException: If feedback recording fails
    """
    try:
        logger.info(f"Recording feedback for query: {request.query_id}")
        
        # Get query context from cache
        query_cache = getattr(app.state, 'query_cache', {})
        query_context = query_cache.get(request.query_id)
        
        if not query_context:
            logger.warning(f"Query context not found for: {request.query_id}")
            # Still record feedback with available information
            query_context = {"query_id": request.query_id}
        
        # Prepare feedback data
        feedback_data = {
            **query_context,
            "user_validation": request.validation,
            "user_comments": request.comments
        }
        
        # Record feedback
        feedback_manager.record_feedback(feedback_data)
        
        # Clean up cache
        if request.query_id in query_cache:
            del query_cache[request.query_id]
        
        logger.info(f"Feedback recorded successfully: {request.query_id}")
        return {"status": "feedback_recorded", "query_id": request.query_id}
        
    except Exception as e:
        logger.error(f"Error recording feedback: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to record feedback: {str(e)}"
        )


@app.post("/api/clarify", response_model=QueryResponse)
async def handle_clarification(request: ClarificationRequest):
    """
    Handle clarification response and regenerate query.
    
    Args:
        request: Clarification request with user's response
        
    Returns:
        QueryResponse with updated SQL query
        
    Raises:
        HTTPException: If clarification handling fails
    """
    try:
        logger.info(f"Handling clarification for query: {request.query_id}")
        
        # Combine original question with clarification
        enhanced_question = f"{request.original_question}\n\nAdditional context: {request.clarification_answer}"
        
        # Generate new query with enhanced context
        response = await query_engine.generate_sql(
            question=enhanced_question,
            session_context={"session_id": request.session_id} if request.session_id else None
        )
        
        logger.info(f"Clarification handled successfully: {response.query_id}")
        return response
        
    except Exception as e:
        logger.error(f"Error handling clarification: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to handle clarification: {str(e)}"
        )


@app.post("/api/raw-test")
async def raw_test(request: Request):
    """Raw test endpoint that bypasses all Pydantic validation."""
    try:
        # Get raw request body
        body = await request.body()
        body_str = body.decode('utf-8')
        
        # Parse JSON manually
        import json
        data = json.loads(body_str)
        
        return {
            "status": "success",
            "message": "Raw endpoint works!",
            "received_body": body_str,
            "parsed_data": data,
            "question": data.get("question", "No question found"),
            "question_length": len(data.get("question", "")),
            "content_type": request.headers.get("content-type"),
            "method": request.method
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__,
            "message": "Raw endpoint failed"
        }


@app.get("/api/debug-html")
async def debug_html():
    """Debug endpoint to check HTML content."""
    try:
        html_path = os.path.join(templates_dir, "index.html")
        with open(html_path, 'r') as f:
            content = f.read()
        
        has_test_button = "Test Validation" in content
        has_debug_title = "Debug Version" in content
        
        return {
            "html_path": html_path,
            "file_exists": os.path.exists(html_path),
            "has_test_button": has_test_button,
            "has_debug_title": has_debug_title,
            "content_length": len(content),
            "templates_dir": templates_dir
        }
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/test-validation")
async def test_validation(request: QueryRequest):
    """Simple test endpoint to isolate validation issues."""
    try:
        return {
            "status": "success",
            "received_question": request.question,
            "question_length": len(request.question),
            "session_id": request.session_id,
            "message": "Validation passed successfully!"
        }
    except Exception as e:
        logger.error(f"Validation test error: {str(e)}")
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }


@app.get("/api/debug")
async def debug_endpoint():
    """Debug endpoint to test API functionality."""
    return {
        "status": "API is working",
        "timestamp": time.time(),
        "query_engine_available": query_engine is not None,
        "feedback_manager_available": feedback_manager is not None
    }


@app.post("/api/debug/query")
async def debug_query():
    """Debug endpoint to test query generation with a fixed question."""
    try:
        from .models import QueryRequest
        
        # Test with a simple question
        test_request = QueryRequest(question="How many customers do we have?")
        
        # Mock response for debugging
        from .models import QueryResponse
        import uuid
        
        debug_response = QueryResponse(
            query_id=str(uuid.uuid4()),
            sql_query="SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
            explanation="Debug query - this is a test response",
            confidence=0.95,
            clarification_needed=False,
            clarification_questions=[]
        )
        
        return {
            "status": "success",
            "request": test_request.model_dump(),
            "response": debug_response.model_dump()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }


@app.get("/api/analytics")
async def get_analytics():
    """
    Get feedback analytics and patterns.
    
    Returns:
        Analytics data including success rates and patterns
        
    Raises:
        HTTPException: If analytics generation fails
    """
    try:
        logger.info("Generating analytics report")
        
        # Analyze patterns from recent feedback
        analysis = feedback_manager.analyze_patterns(days_back=7)
        
        logger.info("Analytics generated successfully")
        return analysis
        
    except Exception as e:
        logger.error(f"Error generating analytics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate analytics: {str(e)}"
        )
    """
    Get feedback analytics and patterns.
    
    Returns:
        Analytics data including success rates and patterns
        
    Raises:
        HTTPException: If analytics generation fails
    """
    try:
        logger.info("Generating analytics report")
        
        # Analyze patterns from recent feedback
        analysis = feedback_manager.analyze_patterns(days_back=7)
        
        logger.info("Analytics generated successfully")
        return analysis
        
    except Exception as e:
        logger.error(f"Error generating analytics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate analytics: {str(e)}"
        )


@app.get("/debug")
async def debug_interface(request: Request):
    """Serve the debug web interface."""
    return templates.TemplateResponse("debug.html", {"request": request})


@app.get("/")
async def web_interface(request: Request):
    """Serve the web interface."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api")
async def api_info():
    """API information endpoint."""
    return {
        "message": "Natural Language to SparkSQL API",
        "version": settings.api_version,
        "docs": "/docs",
        "health": "/api/health",
        "web_interface": "/"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )

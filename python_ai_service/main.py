from fastapi import FastAPI, HTTPException, Depends  # type: ignore[import]
from fastapi.middleware.cors import CORSMiddleware  # type: ignore[import]
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import os
from contextlib import asynccontextmanager

from app.services.llm_service import LLMService
from app.services.shopifyql_generator import ShopifyQLGenerator
from app.services.shopify_api_client import ShopifyAPIClient
from app.services.question_processor import QuestionProcessor
from app.models.schemas import (
    ProcessQuestionRequest,
    ProcessQuestionResponse,
    HealthResponse
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting AI-Powered Shopify Analytics Service")
    yield
    # Shutdown
    logger.info("Shutting down AI-Powered Shopify Analytics Service")

app = FastAPI(
    title="AI-Powered Shopify Analytics API",
    description="Service for processing natural language questions and generating ShopifyQL queries",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency injection
def get_llm_service():
    return LLMService()

def get_shopify_api_client():
    return ShopifyAPIClient()

def get_shopifyql_generator():
    return ShopifyQLGenerator()

def get_question_processor():
    return QuestionProcessor()

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp="2024-01-01T00:00:00Z",
        version="1.0.0"
    )

@app.post("/api/v1/process-question", response_model=ProcessQuestionResponse)
async def process_question(
    request: ProcessQuestionRequest,
    llm_service: LLMService = Depends(get_llm_service),
    shopify_api: ShopifyAPIClient = Depends(get_shopify_api_client),
    shopifyql_generator: ShopifyQLGenerator = Depends(get_shopifyql_generator),
    question_processor: QuestionProcessor = Depends(get_question_processor)
):
    """
    Process a natural language question and return insights
    """
    try:
        logger.info(f"Processing question: {request.question[:100]}...")
        
        # Step 1: Understand intent using LLM
        intent = await llm_service.analyze_intent(request.question)
        logger.info(f"Detected intent: {intent}")
        
        # Step 2: Generate ShopifyQL query
        shopifyql_query = await shopifyql_generator.generate_query(
            question=request.question,
            intent=intent,
            store_id=request.store_id
        )
        logger.info(f"Generated ShopifyQL: {shopifyql_query[:200]}...")
        
        # Step 3: Execute query against Shopify
        query_result = await shopify_api.execute_query(
            query=shopifyql_query,
            store_id=request.store_id
        )
        
        # Step 4: Generate business-friendly response
        response = await question_processor.generate_response(
            question=request.question,
            intent=intent,
            query_result=query_result,
            shopifyql_query=shopifyql_query
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process question: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

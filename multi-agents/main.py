#!/usr/bin/env python3
"""
AI Multi-Agents Framework
Main entry point for the multi-agent system
"""

import asyncio
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from core.framework import MultiAgentFramework
from core.config import Settings
from agents.devops_agent import DevOpsAgent
from agents.testcase_agent import TestcaseGeneratorAgent
from api.routes import router as api_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global framework instance
framework = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global framework
    
    # Initialize framework
    settings = Settings()
    framework = MultiAgentFramework(settings)
    
    # Register agents
    devops_agent = DevOpsAgent("devops-agent", "DevOps automation and K8S management")
    testcase_agent = TestcaseGeneratorAgent("testcase-agent", "API contract-based testcase generation")
    
    await framework.register_agent(devops_agent)
    await framework.register_agent(testcase_agent)
    
    # Start framework
    await framework.start()
    
    # Set framework instance in API routes
    import api.routes
    api.routes.framework = framework
    
    logger.info("Multi-Agents Framework started successfully")
    
    yield
    
    # Cleanup
    await framework.stop()
    logger.info("Multi-Agents Framework stopped")

# Create FastAPI app
app = FastAPI(
    title="AI Multi-Agents Framework",
    description="A framework for managing multiple AI agents with specialized skills",
    version="1.0.0",
    lifespan=lifespan
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "framework": "running"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Multi-Agents Framework",
        "agents": ["devops-agent", "testcase-agent"],
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

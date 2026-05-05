"""
API routes for the multi-agents framework
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import asyncio

from core.framework import MultiAgentFramework
from core.config import Settings

# Pydantic models for API requests/responses
class AgentInfo(BaseModel):
    agent_id: str
    name: str
    description: str
    status: str
    skills: List[Dict[str, Any]]

class SkillExecutionRequest(BaseModel):
    agent_id: str
    skill_name: str
    parameters: Dict[str, Any] = {}

class SkillExecutionResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None

class FrameworkStatus(BaseModel):
    framework_name: str
    version: str
    running: bool
    agents: Dict[str, Any]
    mcp_enabled: bool
    total_skills: int

# Global framework instance (will be set by main.py)
framework: Optional[MultiAgentFramework] = None

def get_framework() -> MultiAgentFramework:
    """Get the framework instance"""
    global framework
    if framework is None:
        raise HTTPException(status_code=500, detail="Framework not initialized")
    return framework

router = APIRouter()

@router.get("/agents", response_model=List[AgentInfo])
async def get_agents(framework: MultiAgentFramework = Depends(get_framework)):
    """Get all registered agents"""
    agents = await framework.get_all_agents()
    return [
        AgentInfo(
            agent_id=agent.agent_id,
            name=agent.name,
            description=agent.description,
            status=agent.status,
            skills=[skill.dict() for skill in await agent.get_skills()]
        )
        for agent in agents
    ]

@router.get("/agents/{agent_id}", response_model=AgentInfo)
async def get_agent(agent_id: str, framework: MultiAgentFramework = Depends(get_framework)):
    """Get a specific agent"""
    agent = await framework.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    
    return AgentInfo(
        agent_id=agent.agent_id,
        name=agent.name,
        description=agent.description,
        status=agent.status,
        skills=[skill.dict() for skill in await agent.get_skills()]
    )

@router.post("/agents/{agent_id}/skills/{skill_name}/execute", response_model=SkillExecutionResponse)
async def execute_skill(
    agent_id: str, 
    skill_name: str, 
    request: SkillExecutionRequest,
    framework: MultiAgentFramework = Depends(get_framework)
):
    """Execute a skill on an agent"""
    response = await framework.execute_agent_skill(
        agent_id, 
        skill_name, 
        request.parameters
    )
    
    return SkillExecutionResponse(
        success=response.success,
        message=response.message,
        data=response.data,
        error=response.error,
        execution_time=response.execution_time
    )

@router.get("/agents/{agent_id}/skills")
async def get_agent_skills(agent_id: str, framework: MultiAgentFramework = Depends(get_framework)):
    """Get all skills for a specific agent"""
    agent = await framework.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    
    skills = await agent.get_skills()
    return {"skills": [skill.dict() for skill in skills]}

@router.get("/skills")
async def search_skills(query: Optional[str] = None, category: Optional[str] = None, framework: MultiAgentFramework = Depends(get_framework)):
    """Search for skills across all agents"""
    if query:
        skills = await framework.skill_registry.search_skills(query)
    elif category:
        skills = await framework.skill_registry.find_skills_by_category(category)
    else:
        # Get all skills
        skills = []
        for agent in await framework.get_all_agents():
            agent_skills = await agent.get_skills()
            for skill in agent_skills:
                skills.append({
                    "agent_id": agent.agent_id,
                    "skill": skill.dict()
                })
    
    return {"skills": skills}

@router.get("/skills/categories")
async def get_skill_categories(framework: MultiAgentFramework = Depends(get_framework)):
    """Get all skill categories"""
    categories = await framework.skill_registry.get_all_categories()
    return {"categories": categories}

@router.get("/framework/status", response_model=FrameworkStatus)
async def get_framework_status(framework: MultiAgentFramework = Depends(get_framework)):
    """Get framework status"""
    status = await framework.get_framework_status()
    return FrameworkStatus(**status)

@router.get("/framework/stats")
async def get_framework_stats(framework: MultiAgentFramework = Depends(get_framework)):
    """Get framework statistics"""
    stats = await framework.skill_registry.get_registry_stats()
    return stats

# Agent-specific endpoints
@router.post("/agents/devops-agent/skills/generate_helm_chart/execute")
async def generate_helm_chart(request: SkillExecutionRequest, framework: MultiAgentFramework = Depends(get_framework)):
    """Generate Helm chart using DevOps agent"""
    return await execute_skill("devops-agent", "generate_helm_chart", request, framework)

@router.post("/agents/devops-agent/skills/validate_k8s_config/execute")
async def validate_k8s_config(request: SkillExecutionRequest, framework: MultiAgentFramework = Depends(get_framework)):
    """Validate K8S configuration using DevOps agent"""
    return await execute_skill("devops-agent", "validate_k8s_config", request, framework)

@router.post("/agents/testcase-agent/skills/generate_testcases/execute")
async def generate_testcases(request: SkillExecutionRequest, framework: MultiAgentFramework = Depends(get_framework)):
    """Generate test cases using Testcase Generator agent"""
    return await execute_skill("testcase-agent", "generate_testcases", request, framework)

@router.post("/agents/testcase-agent/skills/validate_api_contract/execute")
async def validate_api_contract(request: SkillExecutionRequest, framework: MultiAgentFramework = Depends(get_framework)):
    """Validate API contract using Testcase Generator agent"""
    return await execute_skill("testcase-agent", "validate_api_contract", request, framework)

# MCP endpoints
@router.get("/mcp/servers")
async def get_mcp_servers(framework: MultiAgentFramework = Depends(get_framework)):
    """Get all MCP servers"""
    if not framework.settings.mcp_enabled:
        raise HTTPException(status_code=503, detail="MCP is disabled")
    
    servers = await framework.mcp_manager.get_all_resources()
    return {"servers": servers}

@router.get("/mcp/servers/{server_id}/resources")
async def get_server_resources(server_id: str, framework: MultiAgentFramework = Depends(get_framework)):
    """Get resources from a specific MCP server"""
    if not framework.settings.mcp_enabled:
        raise HTTPException(status_code=503, detail="MCP is disabled")
    
    resources = await framework.mcp_manager.get_server_resources(server_id)
    return {"server_id": server_id, "resources": resources}

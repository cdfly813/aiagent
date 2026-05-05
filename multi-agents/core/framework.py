"""
Multi-agent framework core implementation
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from .config import Settings
from .agent import BaseAgent, AgentStatus, AgentResponse
from .mcp_manager import MCPManager
from .skill_registry import SkillRegistry

logger = logging.getLogger(__name__)


class MultiAgentFramework:
    """Main framework class for managing multiple agents"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.agents: Dict[str, BaseAgent] = {}
        self.mcp_manager = MCPManager(settings)
        self.skill_registry = SkillRegistry()
        self.running = False
        self.logger = logging.getLogger("framework")
        
    async def start(self):
        """Start the framework"""
        self.running = True
        
        # Start MCP manager if enabled
        if self.settings.mcp_enabled:
            await self.mcp_manager.start()
        
        # Initialize all registered agents
        for agent_id, agent in self.agents.items():
            try:
                success = await agent.initialize()
                if success:
                    agent.set_status(AgentStatus.IDLE)
                    self.logger.info(f"Agent {agent_id} initialized successfully")
                else:
                    agent.set_status(AgentStatus.ERROR)
                    self.logger.error(f"Failed to initialize agent {agent_id}")
            except Exception as e:
                agent.set_status(AgentStatus.ERROR)
                self.logger.error(f"Error initializing agent {agent_id}: {e}")
        
        self.logger.info("Framework started successfully")
    
    async def stop(self):
        """Stop the framework"""
        self.running = False
        
        # Shutdown all agents
        for agent_id, agent in self.agents.items():
            try:
                await agent.shutdown()
                agent.set_status(AgentStatus.OFFLINE)
                self.logger.info(f"Agent {agent_id} shutdown successfully")
            except Exception as e:
                self.logger.error(f"Error shutting down agent {agent_id}: {e}")
        
        # Stop MCP manager
        if self.settings.mcp_enabled:
            await self.mcp_manager.stop()
        
        self.logger.info("Framework stopped")
    
    async def register_agent(self, agent: BaseAgent):
        """Register a new agent"""
        if agent.agent_id in self.agents:
            raise ValueError(f"Agent {agent.agent_id} already registered")
        
        self.agents[agent.agent_id] = agent
        self.logger.info(f"Registered agent: {agent.agent_id}")
        
        # Register agent skills with the skill registry
        for skill in await agent.get_skills():
            await self.skill_registry.register_skill(agent.agent_id, skill)
    
    async def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not found")
        
        agent = self.agents[agent_id]
        await agent.shutdown()
        del self.agents[agent_id]
        
        # Remove skills from registry
        await self.skill_registry.unregister_agent_skills(agent_id)
        
        self.logger.info(f"Unregistered agent: {agent_id}")
    
    async def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get an agent by ID"""
        return self.agents.get(agent_id)
    
    async def get_all_agents(self) -> List[BaseAgent]:
        """Get all registered agents"""
        return list(self.agents.values())
    
    async def execute_agent_skill(self, agent_id: str, skill_name: str, parameters: Dict[str, Any]) -> AgentResponse:
        """Execute a skill on a specific agent"""
        agent = await self.get_agent(agent_id)
        if not agent:
            return AgentResponse(
                success=False,
                message=f"Agent {agent_id} not found",
                error="Agent not found"
            )
        
        if agent.status == AgentStatus.OFFLINE:
            return AgentResponse(
                success=False,
                message=f"Agent {agent_id} is offline",
                error="Agent offline"
            )
        
        if agent.status == AgentStatus.BUSY:
            return AgentResponse(
                success=False,
                message=f"Agent {agent_id} is busy",
                error="Agent busy"
            )
        
        try:
            start_time = datetime.now()
            agent.set_status(AgentStatus.BUSY)
            
            response = await agent.execute_skill(skill_name, parameters)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            response.execution_time = execution_time
            
            agent.set_status(AgentStatus.IDLE)
            
            return response
            
        except Exception as e:
            agent.set_status(AgentStatus.ERROR)
            self.logger.error(f"Error executing skill {skill_name} on agent {agent_id}: {e}")
            return AgentResponse(
                success=False,
                message=f"Error executing skill {skill_name}",
                error=str(e)
            )
    
    async def get_framework_status(self) -> Dict[str, Any]:
        """Get framework status"""
        agents_status = {}
        for agent_id, agent in self.agents.items():
            agents_status[agent_id] = {
                "name": agent.name,
                "status": agent.status,
                "skills_count": len(agent.skills),
                "health": await agent.health_check()
            }
        
        return {
            "framework_name": self.settings.framework_name,
            "version": self.settings.version,
            "running": self.running,
            "agents": agents_status,
            "mcp_enabled": self.settings.mcp_enabled,
            "total_skills": await self.skill_registry.get_total_skills_count()
        }

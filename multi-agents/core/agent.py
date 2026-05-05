"""
Base agent class and related components
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from enum import Enum
import asyncio
import logging

logger = logging.getLogger(__name__)


class AgentStatus(str, Enum):
    """Agent status enumeration"""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    OFFLINE = "offline"


class AgentSkill(BaseModel):
    """Agent skill definition"""
    name: str
    description: str
    category: str
    parameters: Dict[str, Any] = {}
    examples: List[str] = []


class AgentResponse(BaseModel):
    """Agent response structure"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, agent_id: str, name: str, description: str = ""):
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.status = AgentStatus.OFFLINE
        self.skills: Dict[str, AgentSkill] = {}
        self.mcp_servers: List[str] = []
        self.logger = logging.getLogger(f"agent.{agent_id}")
        
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the agent"""
        pass
    
    @abstractmethod
    async def shutdown(self) -> bool:
        """Shutdown the agent"""
        pass
    
    @abstractmethod
    async def execute_skill(self, skill_name: str, parameters: Dict[str, Any]) -> AgentResponse:
        """Execute a specific skill"""
        pass
    
    async def register_skill(self, skill: AgentSkill):
        """Register a new skill"""
        self.skills[skill.name] = skill
        self.logger.info(f"Registered skill: {skill.name}")
    
    async def get_skills(self) -> List[AgentSkill]:
        """Get all registered skills"""
        return list(self.skills.values())
    
    async def get_skill(self, skill_name: str) -> Optional[AgentSkill]:
        """Get a specific skill by name"""
        return self.skills.get(skill_name)
    
    def set_status(self, status: AgentStatus):
        """Set agent status"""
        self.status = status
        self.logger.info(f"Agent status changed to: {status}")
    
    def get_info(self) -> Dict[str, Any]:
        """Get agent information"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "skills": [skill.dict() for skill in self.skills.values()],
            "mcp_servers": self.mcp_servers
        }
    
    async def health_check(self) -> bool:
        """Perform health check"""
        return self.status != AgentStatus.OFFLINE

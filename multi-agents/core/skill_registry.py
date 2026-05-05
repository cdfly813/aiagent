"""
Skill Registry for managing agent skills
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from .agent import AgentSkill

logger = logging.getLogger(__name__)


class SkillRegistry:
    """Registry for managing agent skills across the framework"""
    
    def __init__(self):
        self.skills: Dict[str, Dict[str, AgentSkill]] = {}  # agent_id -> skill_name -> skill
        self.skill_categories: Dict[str, List[str]] = {}  # category -> [skill_names]
        self.logger = logging.getLogger("skill_registry")
    
    async def register_skill(self, agent_id: str, skill: AgentSkill):
        """Register a skill for an agent"""
        if agent_id not in self.skills:
            self.skills[agent_id] = {}
        
        self.skills[agent_id][skill.name] = skill
        
        # Update category mapping
        if skill.category not in self.skill_categories:
            self.skill_categories[skill.category] = []
        
        if skill.name not in self.skill_categories[skill.category]:
            self.skill_categories[skill.category].append(skill.name)
        
        self.logger.info(f"Registered skill '{skill.name}' for agent '{agent_id}'")
    
    async def unregister_skill(self, agent_id: str, skill_name: str):
        """Unregister a skill for an agent"""
        if agent_id not in self.skills or skill_name not in self.skills[agent_id]:
            return
        
        skill = self.skills[agent_id][skill_name]
        
        # Remove from agent skills
        del self.skills[agent_id][skill_name]
        
        # Remove from category mapping
        if skill.category in self.skill_categories:
            if skill_name in self.skill_categories[skill.category]:
                self.skill_categories[skill.category].remove(skill_name)
            
            # Clean up empty categories
            if not self.skill_categories[skill.category]:
                del self.skill_categories[skill.category]
        
        self.logger.info(f"Unregistered skill '{skill_name}' for agent '{agent_id}'")
    
    async def unregister_agent_skills(self, agent_id: str):
        """Unregister all skills for an agent"""
        if agent_id not in self.skills:
            return
        
        skill_names = list(self.skills[agent_id].keys())
        for skill_name in skill_names:
            await self.unregister_skill(agent_id, skill_name)
        
        del self.skills[agent_id]
        self.logger.info(f"Unregistered all skills for agent '{agent_id}'")
    
    async def get_agent_skills(self, agent_id: str) -> List[AgentSkill]:
        """Get all skills for a specific agent"""
        if agent_id not in self.skills:
            return []
        
        return list(self.skills[agent_id].values())
    
    async def get_skill(self, agent_id: str, skill_name: str) -> Optional[AgentSkill]:
        """Get a specific skill for an agent"""
        if agent_id not in self.skills:
            return None
        
        return self.skills[agent_id].get(skill_name)
    
    async def find_skills_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Find all skills in a specific category"""
        if category not in self.skill_categories:
            return []
        
        result = []
        for skill_name in self.skill_categories[category]:
            for agent_id, agent_skills in self.skills.items():
                if skill_name in agent_skills:
                    result.append({
                        "agent_id": agent_id,
                        "skill": agent_skills[skill_name]
                    })
        
        return result
    
    async def search_skills(self, query: str) -> List[Dict[str, Any]]:
        """Search skills by name, description, or category"""
        query = query.lower()
        results = []
        
        for agent_id, agent_skills in self.skills.items():
            for skill_name, skill in agent_skills.items():
                if (query in skill.name.lower() or 
                    query in skill.description.lower() or 
                    query in skill.category.lower()):
                    results.append({
                        "agent_id": agent_id,
                        "skill": skill
                    })
        
        return results
    
    async def get_all_categories(self) -> List[str]:
        """Get all skill categories"""
        return list(self.skill_categories.keys())
    
    async def get_total_skills_count(self) -> int:
        """Get total number of registered skills"""
        total = 0
        for agent_skills in self.skills.values():
            total += len(agent_skills)
        return total
    
    async def get_registry_stats(self) -> Dict[str, Any]:
        """Get registry statistics"""
        agent_counts = {agent_id: len(skills) for agent_id, skills in self.skills.items()}
        category_counts = {category: len(skills) for category, skills in self.skill_categories.items()}
        
        return {
            "total_agents": len(self.skills),
            "total_skills": await self.get_total_skills_count(),
            "total_categories": len(self.skill_categories),
            "skills_per_agent": agent_counts,
            "skills_per_category": category_counts
        }

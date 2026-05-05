#!/usr/bin/env python3
"""
Example: Get framework status and agent information
"""

import asyncio
import httpx
import json

async def main():
    """Get framework status and agent information"""
    
    async with httpx.AsyncClient() as client:
        # Get framework status
        print("🏗️  Framework Status")
        print("=" * 50)
        
        response = await client.get("http://localhost:8000/api/v1/framework/status")
        if response.status_code == 200:
            status = response.json()
            print(f"Name: {status['framework_name']}")
            print(f"Version: {status['version']}")
            print(f"Running: {status['running']}")
            print(f"MCP Enabled: {status['mcp_enabled']}")
            print(f"Total Skills: {status['total_skills']}")
            print(f"Agents: {len(status['agents'])}")
        else:
            print(f"❌ Error getting status: {response.status_code}")
        
        print("\n🤖 Registered Agents")
        print("=" * 50)
        
        # Get all agents
        response = await client.get("http://localhost:8000/api/v1/agents")
        if response.status_code == 200:
            agents = response.json()
            for agent in agents:
                print(f"\n📋 Agent: {agent['name']} ({agent['agent_id']})")
                print(f"   Status: {agent['status']}")
                print(f"   Description: {agent['description']}")
                print(f"   Skills: {len(agent['skills'])}")
                
                for skill in agent['skills']:
                    print(f"     • {skill['name']} ({skill['category']})")
                    print(f"       {skill['description']}")
        else:
            print(f"❌ Error getting agents: {response.status_code}")
        
        print("\n🎯 Skill Categories")
        print("=" * 50)
        
        # Get skill categories
        response = await client.get("http://localhost:8000/api/v1/skills/categories")
        if response.status_code == 200:
            categories = response.json()
            for category in categories['categories']:
                print(f"📁 {category}")
        else:
            print(f"❌ Error getting categories: {response.status_code}")
        
        print("\n📊 Framework Statistics")
        print("=" * 50)
        
        # Get framework stats
        response = await client.get("http://localhost:8000/api/v1/framework/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"Total Agents: {stats['total_agents']}")
            print(f"Total Skills: {stats['total_skills']}")
            print(f"Total Categories: {stats['total_categories']}")
            
            print("\nSkills per Agent:")
            for agent_id, count in stats['skills_per_agent'].items():
                print(f"  {agent_id}: {count} skills")
            
            print("\nSkills per Category:")
            for category, count in stats['skills_per_category'].items():
                print(f"  {category}: {count} skills")
        else:
            print(f"❌ Error getting stats: {response.status_code}")

if __name__ == "__main__":
    asyncio.run(main())

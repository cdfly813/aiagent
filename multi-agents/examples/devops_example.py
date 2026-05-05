#!/usr/bin/env python3
"""
Example usage of the DevOps agent
"""

import asyncio
import httpx
import json

async def main():
    """Example of using the DevOps agent to generate a Helm chart"""
    
    # Generate Helm chart for a web application
    helm_chart_request = {
        "agent_id": "devops-agent",
        "skill_name": "generate_helm_chart",
        "parameters": {
            "app_name": "my-web-app",
            "app_version": "1.0.0",
            "container_image": "nginx:latest",
            "replicas": 3,
            "service_type": "LoadBalancer",
            "container_port": 80,
            "resources": {
                "requests": {
                    "cpu": "100m",
                    "memory": "128Mi"
                },
                "limits": {
                    "cpu": "500m",
                    "memory": "512Mi"
                }
            },
            "environment": "production"
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/agents/devops-agent/skills/generate_helm_chart/execute",
            json=helm_chart_request
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Helm chart generated successfully!")
            print(f"📊 Chart name: {result['data']['chart_name']}")
            print(f"📁 Files generated: {len(result['data']['files'])}")
            
            # Save the generated files
            import os
            chart_dir = f"./generated_charts/{result['data']['chart_name']}"
            os.makedirs(chart_dir, exist_ok=True)
            
            for filename, content in result['data']['files'].items():
                file_path = os.path.join(chart_dir, filename)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                with open(file_path, 'w') as f:
                    f.write(content)
                print(f"💾 Saved: {file_path}")
            
            print("\n📋 Next steps:")
            for step in result['data']['next_steps']:
                print(f"  {step}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)

if __name__ == "__main__":
    asyncio.run(main())

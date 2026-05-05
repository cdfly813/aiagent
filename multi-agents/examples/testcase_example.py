#!/usr/bin/env python3
"""
Example usage of the Testcase Generator agent
"""

import asyncio
import httpx
import json

async def main():
    """Example of using the Testcase Generator agent to create API tests"""
    
    # Generate test cases for an API contract
    testcase_request = {
        "agent_id": "testcase-agent",
        "skill_name": "generate_testcases",
        "parameters": {
            "contract_path": "./contracts/example_user_api.yaml",
            "test_type": "integration",
            "coverage_level": "comprehensive",
            "output_format": "pytest",
            "include_negative_tests": True
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/agents/testcase-agent/skills/generate_testcases/execute",
            json=testcase_request
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test cases generated successfully!")
            if result.get('data'):
                print(f"📊 Total test cases: {result['data'].get('total_testcases', 'N/A')}")
                print(f"📝 Test type: {result['data'].get('test_type', 'N/A')}")
                print(f"🎯 Coverage level: {result['data'].get('coverage_level', 'N/A')}")
            else:
                print("📊 No data returned")
            
            # Save the generated test file
            if result.get('data') and result['data'].get('output'):
                import os
                test_dir = "./generated_tests"
                os.makedirs(test_dir, exist_ok=True)
                
                test_file = os.path.join(test_dir, "test_api.py")
                with open(test_file, 'w') as f:
                    f.write(result['data']['output'])
                print(f"💾 Saved test file: {test_file}")
                
                if result['data'].get('next_steps'):
                    print("\n📋 Next steps:")
                    for step in result['data']['next_steps']:
                        print(f"  {step}")
                    
                    # Show a sample of the generated test
                    print("\n📄 Sample generated test:")
                    lines = result['data']['output'].split('\n')
                    for i, line in enumerate(lines[:20]):  # Show first 20 lines
                        print(f"  {i+1:2d}: {line}")
                    if len(lines) > 20:
                        print(f"  ... ({len(lines)-20} more lines)")
            else:
                print("📄 No output to save")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)

if __name__ == "__main__":
    asyncio.run(main())

"""
Testcase Generator Agent - Generates test cases based on API contracts
"""

import asyncio
import json
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path
import time
from datetime import datetime

from core.agent import BaseAgent, AgentSkill, AgentResponse, AgentStatus
from core.config import Settings


class TestcaseGeneratorAgent(BaseAgent):
    """Testcase generator agent for API contract-based testing"""
    
    def __init__(self, agent_id: str, name: str, description: str = ""):
        super().__init__(agent_id, name, description)
        self.settings = None
        self.api_contracts = {}
        self.testcase_templates = {}
        
    async def initialize(self) -> bool:
        """Initialize the Testcase Generator agent"""
        try:
            self.settings = Settings()
            
            # Load API contracts
            await self._load_api_contracts()
            
            # Load testcase templates
            await self._load_testcase_templates()
            
            # Register skills
            await self._register_skills()
            
            self.set_status(AgentStatus.IDLE)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Testcase Generator agent: {e}")
            return False
    
    async def shutdown(self) -> bool:
        """Shutdown the Testcase Generator agent"""
        try:
            self.set_status(AgentStatus.OFFLINE)
            return True
        except Exception as e:
            self.logger.error(f"Error shutting down Testcase Generator agent: {e}")
            return False
    
    async def execute_skill(self, skill_name: str, parameters: Dict[str, Any]) -> AgentResponse:
        """Execute a specific skill"""
        start_time = time.time()
        
        try:
            if skill_name == "generate_testcases":
                return await self._generate_testcases(parameters)
            elif skill_name == "validate_api_contract":
                return await self._validate_api_contract(parameters)
            elif skill_name == "analyze_api_coverage":
                return await self._analyze_api_coverage(parameters)
            elif skill_name == "generate_test_data":
                return await self._generate_test_data(parameters)
            elif skill_name == "export_testcases":
                return await self._export_testcases(parameters)
            else:
                return AgentResponse(
                    success=False,
                    message=f"Unknown skill: {skill_name}",
                    error="Skill not found"
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Error executing skill {skill_name}",
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _register_skills(self):
        """Register agent skills"""
        skills = [
            AgentSkill(
                name="generate_testcases",
                description="Generate comprehensive test cases based on API contracts (OpenAPI/Swagger)",
                category="testcase_generation",
                parameters={
                    "contract_path": "string (required) - Path to API contract file",
                    "test_type": "string - Type of tests (unit, integration, e2e, performance)",
                    "coverage_level": "string - Coverage level (basic, comprehensive, exhaustive)",
                    "output_format": "string - Output format (json, yaml, pytest, postman)",
                    "include_negative_tests": "boolean - Include negative test scenarios"
                },
                examples=[
                    "Generate test cases for user API contract",
                    "Create comprehensive tests for payment service API"
                ]
            ),
            AgentSkill(
                name="validate_api_contract",
                description="Validate API contract structure and completeness",
                category="validation",
                parameters={
                    "contract_content": "string (required) - API contract content",
                    "contract_format": "string - Contract format (openapi, swagger, raml)",
                    "validation_level": "string - Validation level (basic, strict)"
                },
                examples=[
                    "Validate this OpenAPI specification",
                    "Check API contract completeness"
                ]
            ),
            AgentSkill(
                name="analyze_api_coverage",
                description="Analyze test coverage for API endpoints and methods",
                category="analysis",
                parameters={
                    "contract_path": "string (required) - Path to API contract",
                    "existing_tests": "string - Path to existing test files",
                    "coverage_type": "string - Type of coverage analysis (endpoint, method, scenario)"
                },
                examples=[
                    "Analyze coverage for user management API",
                    "Check test coverage for all endpoints"
                ]
            ),
            AgentSkill(
                name="generate_test_data",
                description="Generate realistic test data based on API schemas",
                category="data_generation",
                parameters={
                    "schema": "object (required) - JSON schema for data generation",
                    "data_type": "string - Type of data (valid, invalid, edge_cases)",
                    "count": "integer - Number of data records to generate",
                    "format": "string - Output format (json, csv, sql)"
                },
                examples=[
                    "Generate test data for user creation",
                    "Create edge case data for validation testing"
                ]
            ),
            AgentSkill(
                name="export_testcases",
                description="Export generated test cases to various formats",
                category="export",
                parameters={
                    "testcases": "object (required) - Generated test cases",
                    "export_format": "string (required) - Export format (pytest, postman, jmeter, k6)",
                    "target_path": "string - Target file path for export"
                },
                examples=[
                    "Export test cases to pytest format",
                    "Convert test cases to Postman collection"
                ]
            )
        ]
        
        for skill in skills:
            await self.register_skill(skill)
    
    async def _load_api_contracts(self):
        """Load API contracts from contracts directory"""
        contracts_path = Path(self.settings.api_contracts_path)
        
        # Create default contracts if directory doesn't exist
        if not contracts_path.exists():
            self.api_contracts = {
                "example_user_api": {
                    "openapi": "3.0.0",
                    "info": {"title": "User API", "version": "1.0.0"},
                    "paths": {
                        "/users": {
                            "get": {
                                "summary": "List users",
                                "responses": {"200": {"description": "Success"}}
                            },
                            "post": {
                                "summary": "Create user",
                                "requestBody": {
                                    "content": {
                                        "application/json": {
                                            "schema": {
                                                "type": "object",
                                                "properties": {
                                                    "name": {"type": "string"},
                                                    "email": {"type": "string", "format": "email"}
                                                },
                                                "required": ["name", "email"]
                                            }
                                        }
                                    }
                                },
                                "responses": {"201": {"description": "Created"}}
                            }
                        }
                    }
                }
            }
        else:
            # Load existing contracts
            try:
                for file_path in contracts_path.glob("*.{json,yaml,yml}"):
                    with open(file_path, 'r') as f:
                        if file_path.suffix == '.json':
                            contract = json.load(f)
                        else:
                            contract = yaml.safe_load(f)
                        
                        contract_name = file_path.stem
                        self.api_contracts[contract_name] = contract
            except Exception as e:
                self.logger.warning(f"Could not load API contracts: {e}")
    
    async def _load_testcase_templates(self):
        """Load testcase templates"""
        self.testcase_templates = {
            "pytest": """import pytest
import requests
from typing import Dict, Any

class Test{class_name}:
    \"\"\"Generated test cases for {class_name}\"\"\"
    
    def setup_method(self):
        \"\"\"Setup test environment\"\"\"
        self.base_url = "{base_url}"
        self.headers = {headers}
        
{test_methods}
""",
            "postman": """{{
    "info": {{
        "name": "{collection_name}",
        "description": "Generated test collection for {collection_name}",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    }},
    "item": [
{postman_items}
    ]
}}""",
            "test_method": """    def test_{test_name}(self):
        \"\"\"Test: {test_description}\"\"\"
        {test_body}
        assert response.status_code == {expected_status}
""",
            "postman_item": """        {{
            "name": "{item_name}",
            "request": {{
                "method": "{method}",
                "header": {headers},
                "url": {{
                    "raw": "{url}",
                    "host": ["{host}"],
                    "path": [{path_parts}]
                }},
                "body": {{
                    "mode": "raw",
                    "raw": {body}
                }}
            }},
            "response": []
        }}"""
        }
    
    async def _generate_testcases(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Generate test cases based on API contract"""
        try:
            contract_path = parameters.get("contract_path")
            test_type = parameters.get("test_type", "unit")
            coverage_level = parameters.get("coverage_level", "basic")
            output_format = parameters.get("output_format", "json")
            include_negative_tests = parameters.get("include_negative_tests", True)
            
            # Load contract
            if contract_path:
                contract = await self._load_contract_from_path(contract_path)
            else:
                # Use example contract
                contract = self.api_contracts.get("example_user_api")
            
            if not contract:
                return AgentResponse(
                    success=False,
                    message="Could not load API contract",
                    error="Contract not found"
                )
            
            # Generate test cases
            testcases = await self._generate_testcases_from_contract(
                contract, test_type, coverage_level, include_negative_tests
            )
            
            # Format output
            if output_format == "json":
                formatted_output = testcases
            elif output_format == "pytest":
                formatted_output = await self._format_as_pytest(testcases, contract)
            elif output_format == "postman":
                formatted_output = await self._format_as_postman(testcases, contract)
            else:
                formatted_output = testcases
            
            return AgentResponse(
                success=True,
                message=f"Generated {len(testcases.get('testcases', []))} test cases",
                data={
                    "contract_info": {
                        "title": contract.get("info", {}).get("title", "Unknown"),
                        "version": contract.get("info", {}).get("version", "1.0.0")
                    },
                    "test_type": test_type,
                    "coverage_level": coverage_level,
                    "total_testcases": len(testcases.get("testcases", [])),
                    "output": formatted_output,
                    "next_steps": [
                        "1. Review generated test cases",
                        "2. Customize test data and assertions as needed",
                        "3. Set up test environment",
                        "4. Run tests and validate results",
                        "5. Integrate with CI/CD pipeline"
                    ]
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to generate test cases",
                error=str(e)
            )
    
    async def _load_contract_from_path(self, contract_path: str) -> Optional[Dict[str, Any]]:
        """Load API contract from file path"""
        try:
            path = Path(contract_path)
            if not path.exists():
                return None
            
            with open(path, 'r') as f:
                if path.suffix == '.json':
                    return json.load(f)
                else:
                    return yaml.safe_load(f)
        except Exception as e:
            self.logger.error(f"Error loading contract from {contract_path}: {e}")
            return None
    
    async def _generate_testcases_from_contract(self, contract: Dict[str, Any], test_type: str, 
                                              coverage_level: str, include_negative_tests: bool) -> Dict[str, Any]:
        """Generate test cases from API contract"""
        testcases = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "test_type": test_type,
                "coverage_level": coverage_level,
                "contract_title": contract.get("info", {}).get("title", "Unknown"),
                "contract_version": contract.get("info", {}).get("version", "1.0.0")
            },
            "testcases": []
        }
        
        paths = contract.get("paths", {})
        
        for path, path_item in paths.items():
            for method, operation in path_item.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    # Generate positive test cases
                    positive_test = await self._generate_positive_testcase(
                        path, method, operation, test_type
                    )
                    testcases["testcases"].append(positive_test)
                    
                    # Generate negative test cases if requested
                    if include_negative_tests:
                        negative_tests = await self._generate_negative_testcases(
                            path, method, operation, test_type
                        )
                        testcases["testcases"].extend(negative_tests)
                    
                    # Generate additional tests based on coverage level
                    if coverage_level in ["comprehensive", "exhaustive"]:
                        additional_tests = await self._generate_additional_testcases(
                            path, method, operation, test_type, coverage_level
                        )
                        testcases["testcases"].extend(additional_tests)
        
        return testcases
    
    async def _generate_positive_testcase(self, path: str, method: str, 
                                        operation: Dict[str, Any], test_type: str) -> Dict[str, Any]:
        """Generate positive test case"""
        test_name = f"test_{method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}_success"
        
        testcase = {
            "name": test_name,
            "description": f"Test successful {method.upper()} {path}",
            "method": method.upper(),
            "path": path,
            "test_type": test_type,
            "category": "positive",
            "expected_status": self._get_success_status(method),
            "headers": {"Content-Type": "application/json"},
            "request_body": await self._generate_valid_request_body(operation),
            "test_data": await self._generate_test_data_for_operation(operation),
            "assertions": [
                "response.status_code == expected_status",
                "response.json() is not None"
            ]
        }
        
        # Add path parameters
        path_params = self._extract_path_parameters(path)
        if path_params:
            testcase["path_parameters"] = {param: f"test_{param}" for param in path_params}
        
        return testcase
    
    async def _generate_negative_testcases(self, path: str, method: str, 
                                         operation: Dict[str, Any], test_type: str) -> List[Dict[str, Any]]:
        """Generate negative test cases"""
        testcases = []
        
        # Test with invalid request body
        if method.upper() in ["POST", "PUT", "PATCH"]:
            testcase = {
                "name": f"test_{method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}_invalid_body",
                "description": f"Test {method.upper()} {path} with invalid request body",
                "method": method.upper(),
                "path": path,
                "test_type": test_type,
                "category": "negative",
                "expected_status": 400,
                "headers": {"Content-Type": "application/json"},
                "request_body": {"invalid": "data"},
                "assertions": ["response.status_code == 400"]
            }
            testcases.append(testcase)
        
        # Test with missing required fields
        request_body = await self._generate_valid_request_body(operation)
        if request_body and isinstance(request_body, dict):
            required_fields = operation.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("required", [])
            
            if required_fields:
                invalid_body = request_body.copy()
                # Remove first required field
                del invalid_body[required_fields[0]]
                
                testcase = {
                    "name": f"test_{method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}_missing_required",
                    "description": f"Test {method.upper()} {path} with missing required field",
                    "method": method.upper(),
                    "path": path,
                    "test_type": test_type,
                    "category": "negative",
                    "expected_status": 400,
                    "headers": {"Content-Type": "application/json"},
                    "request_body": invalid_body,
                    "assertions": ["response.status_code == 400"]
                }
                testcases.append(testcase)
        
        return testcases
    
    async def _generate_additional_testcases(self, path: str, method: str, 
                                           operation: Dict[str, Any], test_type: str, 
                                           coverage_level: str) -> List[Dict[str, Any]]:
        """Generate additional test cases based on coverage level"""
        testcases = []
        
        if coverage_level == "exhaustive":
            # Test with various content types
            if method.upper() in ["POST", "PUT", "PATCH"]:
                for content_type in ["application/xml", "text/plain"]:
                    testcase = {
                        "name": f"test_{method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}_{content_type.replace('/', '_')}",
                        "description": f"Test {method.upper()} {path} with {content_type}",
                        "method": method.upper(),
                        "path": path,
                        "test_type": test_type,
                        "category": "content_type",
                        "expected_status": 415,  # Unsupported Media Type
                        "headers": {"Content-Type": content_type},
                        "request_body": "test data",
                        "assertions": ["response.status_code == 415"]
                    }
                    testcases.append(testcase)
        
        return testcases
    
    async def _generate_valid_request_body(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate valid request body based on schema"""
        request_body = operation.get("requestBody", {})
        content = request_body.get("content", {})
        json_content = content.get("application/json", {})
        schema = json_content.get("schema", {})
        
        if not schema:
            return {}
        
        return await self._generate_data_from_schema(schema)
    
    async def _generate_data_from_schema(self, schema: Dict[str, Any]) -> Any:
        """Generate data based on JSON schema"""
        schema_type = schema.get("type", "object")
        
        if schema_type == "object":
            data = {}
            properties = schema.get("properties", {})
            for prop_name, prop_schema in properties.items():
                data[prop_name] = await self._generate_data_from_schema(prop_schema)
            return data
        
        elif schema_type == "string":
            format_type = schema.get("format", "")
            if format_type == "email":
                return "test@example.com"
            elif format_type == "date":
                return "2023-01-01"
            elif format_type == "date-time":
                return "2023-01-01T00:00:00Z"
            else:
                return "test_string"
        
        elif schema_type == "number":
            return 42.0
        
        elif schema_type == "integer":
            return 42
        
        elif schema_type == "boolean":
            return True
        
        elif schema_type == "array":
            items_schema = schema.get("items", {})
            item_data = await self._generate_data_from_schema(items_schema)
            return [item_data]
        
        else:
            return None
    
    async def _generate_test_data_for_operation(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test data for operation"""
        return {
            "valid_data": await self._generate_valid_request_body(operation),
            "invalid_data": {"invalid": "data"},
            "edge_cases": {}
        }
    
    def _get_success_status(self, method: str) -> int:
        """Get expected success status for HTTP method"""
        method = method.upper()
        if method == "POST":
            return 201
        elif method == "DELETE":
            return 204
        else:
            return 200
    
    def _extract_path_parameters(self, path: str) -> List[str]:
        """Extract path parameters from URL path"""
        import re
        return re.findall(r'\{([^}]+)\}', path)
    
    async def _format_as_pytest(self, testcases: Dict[str, Any], contract: Dict[str, Any]) -> str:
        """Format test cases as pytest code"""
        class_name = contract.get("info", {}).get("title", "API").replace(" ", "").replace("-", "")
        base_url = "http://localhost:8000"
        headers = {"Content-Type": "application/json"}
        
        test_methods = ""
        for testcase in testcases.get("testcases", []):
            test_name = testcase["name"]
            test_description = testcase["description"]
            method = testcase["method"]
            path = testcase["path"]
            expected_status = testcase["expected_status"]
            
            # Generate test body
            test_body = f"""        url = f"{{self.base_url}}{path}"
        response = requests.{method.lower()}(url, headers=self.headers"""
            
            if testcase.get("request_body"):
                test_body += f", json={testcase['request_body']}"
            
            test_body += ")"
            
            test_method = self.testcase_templates["test_method"].format(
                test_name=test_name,
                test_description=test_description,
                test_body=test_body,
                expected_status=expected_status
            )
            test_methods += test_method + "\n\n"
        
        return self.testcase_templates["pytest"].format(
            class_name=class_name,
            base_url=base_url,
            headers=str(headers),
            test_methods=test_methods.rstrip()
        )
    
    async def _format_as_postman(self, testcases: Dict[str, Any], contract: Dict[str, Any]) -> str:
        """Format test cases as Postman collection"""
        collection_name = contract.get("info", {}).get("title", "API Collection")
        
        postman_items = []
        for testcase in testcases.get("testcases", []):
            item_name = testcase["description"]
            method = testcase["method"]
            url = testcase["path"]
            headers = str(testcase.get("headers", {}))
            body = str(testcase.get("request_body", {}))
            
            # Parse URL for Postman format
            url_parts = url.split("/")
            host = url_parts[0] if url_parts else "localhost"
            path_parts = [f'"{part}"' for part in url_parts[1:] if part]
            
            item = self.testcase_templates["postman_item"].format(
                item_name=item_name,
                method=method,
                headers=headers,
                url=url,
                host=host,
                path_parts=", ".join(path_parts),
                body=body
            )
            postman_items.append(item)
        
        return self.testcase_templates["postman"].format(
            collection_name=collection_name,
            postman_items=",\n".join(postman_items)
        )
    
    async def _validate_api_contract(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Validate API contract"""
        try:
            contract_content = parameters.get("contract_content", "")
            contract_format = parameters.get("contract_format", "openapi")
            validation_level = parameters.get("validation_level", "basic")
            
            validation_results = {
                "valid": True,
                "errors": [],
                "warnings": [],
                "suggestions": []
            }
            
            # Parse contract
            try:
                if contract_format in ["openapi", "swagger"]:
                    contract = json.loads(contract_content) if contract_content.strip().startswith("{") else yaml.safe_load(contract_content)
                else:
                    contract = json.loads(contract_content)
            except Exception as e:
                validation_results["valid"] = False
                validation_results["errors"].append(f"Invalid contract format: {e}")
                return AgentResponse(
                    success=True,
                    message="Contract validation completed",
                    data=validation_results
                )
            
            # Basic validation
            if validation_level in ["basic", "strict"]:
                if "paths" not in contract:
                    validation_results["errors"].append("Missing 'paths' section")
                    validation_results["valid"] = False
                
                if "info" not in contract:
                    validation_results["warnings"].append("Missing 'info' section")
                elif "title" not in contract.get("info", {}):
                    validation_results["warnings"].append("Missing API title in 'info' section")
            
            # Strict validation
            if validation_level == "strict":
                paths = contract.get("paths", {})
                for path, path_item in paths.items():
                    for method, operation in path_item.items():
                        if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                            if "summary" not in operation:
                                validation_results["warnings"].append(f"Missing summary for {method.upper()} {path}")
                            
                            if "responses" not in operation:
                                validation_results["errors"].append(f"Missing responses for {method.upper()} {path}")
                                validation_results["valid"] = False
            
            return AgentResponse(
                success=True,
                message="Contract validation completed",
                data=validation_results
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to validate contract",
                error=str(e)
            )
    
    async def _analyze_api_coverage(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Analyze API test coverage"""
        try:
            contract_path = parameters.get("contract_path")
            existing_tests = parameters.get("existing_tests", "")
            coverage_type = parameters.get("coverage_type", "endpoint")
            
            # Load contract
            if contract_path:
                contract = await self._load_contract_from_path(contract_path)
            else:
                contract = self.api_contracts.get("example_user_api")
            
            if not contract:
                return AgentResponse(
                    success=False,
                    message="Could not load API contract",
                    error="Contract not found"
                )
            
            # Analyze coverage
            coverage_analysis = await self._analyze_coverage(contract, existing_tests, coverage_type)
            
            return AgentResponse(
                success=True,
                message="Coverage analysis completed",
                data=coverage_analysis
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to analyze coverage",
                error=str(e)
            )
    
    async def _analyze_coverage(self, contract: Dict[str, Any], existing_tests: str, coverage_type: str) -> Dict[str, Any]:
        """Analyze test coverage"""
        paths = contract.get("paths", {})
        
        total_endpoints = 0
        total_methods = 0
        covered_endpoints = set()
        covered_methods = set()
        
        for path, path_item in paths.items():
            total_endpoints += 1
            for method in path_item.keys():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    total_methods += 1
                    method_key = f"{method.upper()} {path}"
                    
                    # Simple coverage check based on test names (in real implementation, would be more sophisticated)
                    if existing_tests and method.lower() in existing_tests.lower():
                        covered_methods.add(method_key)
                        covered_endpoints.add(path)
        
        endpoint_coverage = len(covered_endpoints) / total_endpoints * 100 if total_endpoints > 0 else 0
        method_coverage = len(covered_methods) / total_methods * 100 if total_methods > 0 else 0
        
        return {
            "coverage_type": coverage_type,
            "total_endpoints": total_endpoints,
            "total_methods": total_methods,
            "covered_endpoints": len(covered_endpoints),
            "covered_methods": len(covered_methods),
            "endpoint_coverage_percentage": round(endpoint_coverage, 2),
            "method_coverage_percentage": round(method_coverage, 2),
            "uncovered_endpoints": list(set(paths.keys()) - covered_endpoints),
            "uncovered_methods": [f"{method} {path}" for path, path_item in paths.items() 
                                 for method in path_item.keys() 
                                 if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]
                                 and f"{method.upper()} {path}" not in covered_methods],
            "recommendations": [
                "Add tests for uncovered endpoints",
                "Consider edge case testing",
                "Implement negative test scenarios",
                "Add performance tests for critical endpoints"
            ]
        }
    
    async def _generate_test_data(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Generate test data based on schema"""
        try:
            schema = parameters.get("schema", {})
            data_type = parameters.get("data_type", "valid")
            count = parameters.get("count", 5)
            format_type = parameters.get("format", "json")
            
            generated_data = []
            
            for i in range(count):
                if data_type == "valid":
                    data = await self._generate_data_from_schema(schema)
                elif data_type == "invalid":
                    data = await self._generate_invalid_data(schema)
                elif data_type == "edge_cases":
                    data = await self._generate_edge_case_data(schema)
                else:
                    data = await self._generate_data_from_schema(schema)
                
                generated_data.append(data)
            
            # Format output
            if format_type == "json":
                output = generated_data
            elif format_type == "csv":
                output = await self._format_as_csv(generated_data)
            elif format_type == "sql":
                output = await self._format_as_sql(generated_data)
            else:
                output = generated_data
            
            return AgentResponse(
                success=True,
                message=f"Generated {count} test data records",
                data={
                    "data_type": data_type,
                    "count": count,
                    "format": format_type,
                    "data": output
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to generate test data",
                error=str(e)
            )
    
    async def _generate_invalid_data(self, schema: Dict[str, Any]) -> Any:
        """Generate invalid data based on schema"""
        schema_type = schema.get("type", "object")
        
        if schema_type == "string":
            return 123  # Invalid type
        elif schema_type == "number":
            return "not_a_number"  # Invalid type
        elif schema_type == "integer":
            return "not_an_integer"  # Invalid type
        elif schema_type == "boolean":
            return "not_a_boolean"  # Invalid type
        else:
            return None
    
    async def _generate_edge_case_data(self, schema: Dict[str, Any]) -> Any:
        """Generate edge case data based on schema"""
        schema_type = schema.get("type", "object")
        
        if schema_type == "string":
            return ""  # Empty string
        elif schema_type == "number":
            return 0  # Zero
        elif schema_type == "integer":
            return -1  # Negative number
        elif schema_type == "boolean":
            return False  # False value
        else:
            return None
    
    async def _format_as_csv(self, data: List[Any]) -> str:
        """Format data as CSV"""
        if not data:
            return ""
        
        import csv
        import io
        
        output = io.StringIO()
        
        if isinstance(data[0], dict):
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        else:
            writer = csv.writer(output)
            for item in data:
                writer.writerow([item])
        
        return output.getvalue()
    
    async def _format_as_sql(self, data: List[Any]) -> str:
        """Format data as SQL insert statements"""
        if not data:
            return ""
        
        sql_statements = []
        table_name = "test_data"
        
        if isinstance(data[0], dict):
            columns = list(data[0].keys())
            for item in data:
                values = []
                for col in columns:
                    value = item.get(col)
                    if isinstance(value, str):
                        values.append(f"'{value}'")
                    else:
                        values.append(str(value))
                
                sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(values)});"
                sql_statements.append(sql)
        
        return "\n".join(sql_statements)
    
    async def _export_testcases(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Export test cases to various formats"""
        try:
            testcases = parameters.get("testcases", {})
            export_format = parameters.get("export_format", "json")
            target_path = parameters.get("target_path", "")
            
            if export_format == "pytest":
                # Need contract info for pytest format
                contract = {"info": {"title": "API"}}
                exported_content = await self._format_as_pytest(testcases, contract)
            elif export_format == "postman":
                contract = {"info": {"title": "API Collection"}}
                exported_content = await self._format_as_postman(testcases, contract)
            elif export_format == "jmeter":
                exported_content = await self._format_as_jmeter(testcases)
            elif export_format == "k6":
                exported_content = await self._format_as_k6(testcases)
            else:
                exported_content = json.dumps(testcases, indent=2)
            
            # Save to file if target path provided
            if target_path:
                try:
                    path = Path(target_path)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    
                    with open(path, 'w') as f:
                        f.write(exported_content)
                    
                    file_saved = True
                except Exception as e:
                    file_saved = False
                    self.logger.error(f"Failed to save file: {e}")
            else:
                file_saved = False
            
            return AgentResponse(
                success=True,
                message=f"Test cases exported to {export_format}",
                data={
                    "format": export_format,
                    "content": exported_content,
                    "file_saved": file_saved,
                    "target_path": target_path if file_saved else None
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to export test cases",
                error=str(e)
            )
    
    async def _format_as_jmeter(self, testcases: Dict[str, Any]) -> str:
        """Format test cases as JMeter plan (simplified)"""
        # This is a simplified JMeter format
        jmeter_xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
        jmeter_xml += '<jmeterTestPlan version="1.2">\n'
        jmeter_xml += '  <hashTree>\n'
        jmeter_xml += '    <TestPlan>\n'
        jmeter_xml += '      <stringProp name="TestPlan.name">Generated Test Plan</stringProp>\n'
        jmeter_xml += '    </TestPlan>\n'
        jmeter_xml += '    <hashTree>\n'
        
        for testcase in testcases.get("testcases", []):
            jmeter_xml += f'      <HTTPSamplerProxy>\n'
            jmeter_xml += f'        <stringProp name="HTTPSampler.domain">localhost</stringProp>\n'
            jmeter_xml += f'        <stringProp name="HTTPSampler.path">{testcase["path"]}</stringProp>\n'
            jmeter_xml += f'        <stringProp name="HTTPSampler.method">{testcase["method"]}</stringProp>\n'
            jmeter_xml += f'      </HTTPSamplerProxy>\n'
            jmeter_xml += f'      <hashTree/>\n'
        
        jmeter_xml += '    </hashTree>\n'
        jmeter_xml += '  </hashTree>\n'
        jmeter_xml += '</jmeterTestPlan>'
        
        return jmeter_xml
    
    async def _format_as_k6(self, testcases: Dict[str, Any]) -> str:
        """Format test cases as k6 script"""
        k6_script = "import http from 'k6/http';\n"
        k6_script += "import { check } from 'k6';\n\n"
        k6_script += "export default function () {\n"
        
        for testcase in testcases.get("testcases", []):
            method = testcase["method"].lower()
            path = testcase["path"]
            url = "`http://localhost:8000" + path + "`"
            
            if testcase.get("request_body"):
                payload = f"JSON.stringify({testcase['request_body']})"
                params = "{ headers: { 'Content-Type': 'application/json' } }"
                k6_script += f"  let response = http.{method}({url}, {payload}, {params});\n"
            else:
                k6_script += f"  let response = http.{method}({url});\n"
            
            k6_script += f"  check(response, {{\n"
            k6_script += f"    'status is {testcase['expected_status']}': (r) => r.status === {testcase['expected_status']},\n"
            k6_script += f"  }});\n\n"
        
        k6_script += "}\n"
        
        return k6_script

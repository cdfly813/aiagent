# AI Multi-Agents Framework

A comprehensive framework for managing multiple AI agents with specialized skills. This framework provides a robust foundation for building and deploying AI agents with MCP (Model Context Protocol) support, skill management, and RESTful API endpoints.

## Features

- **Multi-Agent Management**: Register and manage multiple specialized AI agents
- **MCP Support**: Built-in Model Context Protocol for external resource management
- **Skill Registry**: Centralized skill management across all agents
- **RESTful API**: Complete REST API for agent interaction
- **Async Architecture**: Fully asynchronous implementation for high performance
- **Extensible Design**: Easy to add new agents and skills

## Architecture

```
├── core/                   # Core framework components
│   ├── agent.py           # Base agent class
│   ├── framework.py       # Main framework implementation
│   ├── config.py          # Configuration management
│   ├── mcp_manager.py     # MCP server management
│   └── skill_registry.py  # Skill registration and lookup
├── agents/                # Agent implementations
│   ├── devops_agent.py    # DevOps and K8S automation agent
│   └── testcase_agent.py # API contract-based testcase generator
├── api/                   # REST API endpoints
│   └── routes.py          # FastAPI route definitions
├── knowledge/             # Knowledge bases
│   └── k8s/              # K8S configuration knowledge
├── contracts/             # API contracts for testcase generation
├── helm_templates/        # Helm chart templates
└── testcase_templates/    # Testcase generation templates
```

## Agents

### 1. DevOps Agent (`devops-agent`)

Specialized in Kubernetes configuration management and Helm chart generation.

**Skills:**
- `generate_helm_chart`: Generate Helm charts based on application requirements
- `validate_k8s_config`: Validate K8S configurations against best practices
- `get_k8s_resource_info`: Get information about K8S resources
- `suggest_k8s_optimization`: Suggest optimizations for K8S configurations

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/api/v1/agents/devops-agent/skills/generate_helm_chart/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "devops-agent",
    "skill_name": "generate_helm_chart",
    "parameters": {
      "app_name": "my-web-app",
      "app_version": "1.0.0",
      "container_image": "nginx:latest",
      "replicas": 3,
      "service_type": "LoadBalancer"
    }
  }'
```

### 2. Testcase Generator Agent (`testcase-agent`)

Generates comprehensive test cases based on API contracts (OpenAPI/Swagger).

**Skills:**
- `generate_testcases`: Generate test cases from API contracts
- `validate_api_contract`: Validate API contract structure
- `analyze_api_coverage`: Analyze test coverage for APIs
- `generate_test_data`: Generate realistic test data
- `export_testcases`: Export test cases to various formats

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/api/v1/agents/testcase-agent/skills/generate_testcases/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "testcase-agent",
    "skill_name": "generate_testcases",
    "parameters": {
      "contract_path": "./contracts/user_api.yaml",
      "test_type": "integration",
      "coverage_level": "comprehensive",
      "output_format": "pytest",
      "include_negative_tests": true
    }
  }'
```

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd multi-agents
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the framework:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the framework:**
   ```bash
   python main.py
   ```

The framework will start on `http://localhost:8000` by default.

## API Documentation

Once the framework is running, you can access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

#### Framework Management
- `GET /api/v1/framework/status` - Get framework status
- `GET /api/v1/framework/stats` - Get framework statistics

#### Agent Management
- `GET /api/v1/agents` - List all agents
- `GET /api/v1/agents/{agent_id}` - Get specific agent info
- `GET /api/v1/agents/{agent_id}/skills` - Get agent skills

#### Skill Execution
- `POST /api/v1/agents/{agent_id}/skills/{skill_name}/execute` - Execute agent skill

#### Skills Registry
- `GET /api/v1/skills` - Search skills
- `GET /api/v1/skills/categories` - Get skill categories

#### MCP Management
- `GET /api/v1/mcp/servers` - List MCP servers
- `GET /api/v1/mcp/servers/{server_id}/resources` - Get server resources

## Configuration

The framework uses environment variables for configuration. See `.env.example` for all available options.

### Key Configuration Options

- `FRAMEWORK_NAME`: Name of the framework
- `DEBUG`: Enable debug mode
- `MAX_CONCURRENT_AGENTS`: Maximum concurrent agent executions
- `MCP_ENABLED`: Enable MCP support
- `K8S_CONFIG_PATH`: Path to K8S configuration files
- `API_CONTRACTS_PATH`: Path to API contract files

## Adding New Agents

1. **Create a new agent class:**
   ```python
   from core.agent import BaseAgent, AgentSkill, AgentResponse
   
   class MyAgent(BaseAgent):
       async def initialize(self) -> bool:
           # Initialize your agent
           await self.register_skill(AgentSkill(
               name="my_skill",
               description="Description of my skill",
               category="my_category"
           ))
           return True
       
       async def execute_skill(self, skill_name: str, parameters: dict) -> AgentResponse:
           # Implement skill execution
           return AgentResponse(success=True, message="Skill executed")
   ```

2. **Register the agent in `main.py`:**
   ```python
   my_agent = MyAgent("my-agent", "My Custom Agent")
   await framework.register_agent(my_agent)
   ```

## MCP Integration

The framework supports MCP (Model Context Protocol) for integrating with external resources and services.

### Connecting to MCP Servers

```python
await framework.mcp_manager.register_server(
    server_id="my-server",
    uri="ws://localhost:8081",
    name="My MCP Server"
)
```

### Accessing MCP Resources

```python
resources = await framework.mcp_manager.get_server_resources("my-server")
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Code Style

The project uses Python type hints and follows PEP 8 style guidelines.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For questions and support, please open an issue on the GitHub repository.

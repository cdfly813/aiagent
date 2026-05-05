"""
Configuration settings for the multi-agents framework
"""

from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    """Framework configuration settings"""
    
    # Core settings
    framework_name: str = "AI Multi-Agents Framework"
    version: str = "1.0.0"
    debug: bool = False
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Agent settings
    max_concurrent_agents: int = 10
    agent_timeout: int = 300  # seconds
    
    # MCP settings
    mcp_server_port: int = 8080
    mcp_enabled: bool = True
    
    # DevOps agent settings
    k8s_config_path: Optional[str] = None
    helm_templates_path: str = "./helm_templates"
    internal_k8s_knowledge_base: str = "./knowledge/k8s"
    
    # Testcase agent settings
    api_contracts_path: str = "./contracts"
    testcase_templates_path: str = "./testcase_templates"
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories"""
        directories = [
            self.helm_templates_path,
            self.internal_k8s_knowledge_base,
            self.api_contracts_path,
            self.testcase_templates_path
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)

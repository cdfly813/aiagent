"""
MCP (Model Context Protocol) Manager
Handles MCP server connections and resource management
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from websockets.server import serve
from websockets.client import connect
from websockets.exceptions import ConnectionClosed

from .config import Settings

logger = logging.getLogger(__name__)


class MCPServer:
    """Represents an MCP server connection"""
    
    def __init__(self, server_id: str, uri: str, name: str = ""):
        self.server_id = server_id
        self.uri = uri
        self.name = name or server_id
        self.connected = False
        self.resources: Dict[str, Any] = {}
        self.websocket = None
        
    async def connect(self):
        """Connect to MCP server"""
        try:
            self.websocket = await connect(self.uri)
            self.connected = True
            logger.info(f"Connected to MCP server: {self.server_id}")
            
            # Start listening for messages
            asyncio.create_task(self._listen())
            
        except Exception as e:
            logger.error(f"Failed to connect to MCP server {self.server_id}: {e}")
            self.connected = False
    
    async def disconnect(self):
        """Disconnect from MCP server"""
        if self.websocket:
            await self.websocket.close()
        self.connected = False
        logger.info(f"Disconnected from MCP server: {self.server_id}")
    
    async def _listen(self):
        """Listen for messages from MCP server"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                await self._handle_message(data)
        except ConnectionClosed:
            logger.warning(f"Connection closed to MCP server: {self.server_id}")
            self.connected = False
        except Exception as e:
            logger.error(f"Error listening to MCP server {self.server_id}: {e}")
    
    async def _handle_message(self, data: Dict[str, Any]):
        """Handle incoming message from MCP server"""
        message_type = data.get("type")
        
        if message_type == "resource_update":
            resource_id = data.get("resource_id")
            resource_data = data.get("data")
            self.resources[resource_id] = resource_data
            logger.debug(f"Updated resource {resource_id} from {self.server_id}")
    
    async def send_request(self, request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Send request to MCP server"""
        if not self.connected or not self.websocket:
            return None
        
        try:
            await self.websocket.send(json.dumps(request))
            # For now, we'll handle responses in the listener
            return {"status": "sent"}
        except Exception as e:
            logger.error(f"Error sending request to MCP server {self.server_id}: {e}")
            return None


class MCPManager:
    """Manages MCP server connections and resources"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.servers: Dict[str, MCPServer] = {}
        self.websocket_server = None
        self.logger = logging.getLogger("mcp_manager")
        self.running = False
    
    async def start(self):
        """Start MCP manager"""
        self.running = True
        
        # Start WebSocket server for incoming MCP connections
        if self.settings.mcp_enabled:
            self.websocket_server = await serve(
                self._handle_client_connection,
                "localhost",
                self.settings.mcp_server_port
            )
            self.logger.info(f"MCP WebSocket server started on port {self.settings.mcp_server_port}")
        
        # Connect to configured MCP servers
        await self._connect_to_servers()
    
    async def stop(self):
        """Stop MCP manager"""
        self.running = False
        
        # Disconnect from all servers
        for server in self.servers.values():
            await server.disconnect()
        
        # Close WebSocket server
        if self.websocket_server:
            self.websocket_server.close()
            await self.websocket_server.wait_closed()
        
        self.logger.info("MCP Manager stopped")
    
    async def register_server(self, server_id: str, uri: str, name: str = ""):
        """Register a new MCP server"""
        if server_id in self.servers:
            raise ValueError(f"MCP server {server_id} already registered")
        
        server = MCPServer(server_id, uri, name)
        self.servers[server_id] = server
        
        if self.running:
            await server.connect()
        
        self.logger.info(f"Registered MCP server: {server_id}")
    
    async def unregister_server(self, server_id: str):
        """Unregister an MCP server"""
        if server_id not in self.servers:
            raise ValueError(f"MCP server {server_id} not found")
        
        server = self.servers[server_id]
        await server.disconnect()
        del self.servers[server_id]
        
        self.logger.info(f"Unregistered MCP server: {server_id}")
    
    async def get_server_resources(self, server_id: str) -> Dict[str, Any]:
        """Get resources from a specific MCP server"""
        server = self.servers.get(server_id)
        if not server:
            return {}
        
        return server.resources.copy()
    
    async def get_all_resources(self) -> Dict[str, Dict[str, Any]]:
        """Get resources from all MCP servers"""
        all_resources = {}
        for server_id, server in self.servers.items():
            all_resources[server_id] = server.resources.copy()
        return all_resources
    
    async def _connect_to_servers(self):
        """Connect to all registered MCP servers"""
        for server in self.servers.values():
            await server.connect()
    
    async def _handle_client_connection(self, websocket, path):
        """Handle incoming WebSocket connection from MCP clients"""
        self.logger.info(f"New MCP client connected from {path}")
        
        try:
            async for message in websocket:
                data = json.loads(message)
                await self._handle_client_message(websocket, data)
        except ConnectionClosed:
            self.logger.info("MCP client disconnected")
        except Exception as e:
            self.logger.error(f"Error handling MCP client: {e}")
    
    async def _handle_client_message(self, websocket, data: Dict[str, Any]):
        """Handle message from MCP client"""
        message_type = data.get("type")
        
        if message_type == "register":
            server_id = data.get("server_id")
            name = data.get("name", "")
            
            # Register this as a new server connection
            server = MCPServer(server_id, f"ws://client_{server_id}", name)
            server.websocket = websocket
            server.connected = True
            
            self.servers[server_id] = server
            
            response = {"type": "register_ack", "server_id": server_id}
            await websocket.send(json.dumps(response))
            
        elif message_type == "resource_update":
            server_id = data.get("server_id")
            resource_id = data.get("resource_id")
            resource_data = data.get("data")
            
            if server_id in self.servers:
                self.servers[server_id].resources[resource_id] = resource_data
                
        # Add more message types as needed

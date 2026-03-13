"""
Configuration Schema for Strands Code Generation Engine
Defines the structure and validation for agent/workflow configurations
"""

from typing import Dict, List, Any, Optional, Literal
from dataclasses import dataclass, field, asdict
from enum import Enum


class ModelProvider(str, Enum):
    """Supported model providers"""
    BEDROCK = "bedrock"
    LITELLM = "litellm"
    OPENAI = "openai"


class TopologyType(str, Enum):
    """Workflow topology types"""
    SINGLE_AGENT = "single-agent"
    AGENT_AS_TOOLS = "agent-as-tools"
    SWARM = "swarm"
    GRAPH = "graph"


class MemoryProvider(str, Enum):
    """Memory provider types"""
    AGENTCORE = "agentcore"
    MEM0 = "mem0"
    NONE = "none"


class MCPTransportType(str, Enum):
    """MCP transport types"""
    STDIO = "stdio"
    STREAMABLE_HTTP = "streamable_http"
    AGENTCORE_GATEWAY = "agentcore_gateway"


@dataclass
class ModelConfig:
    """Model configuration"""
    provider: str = "bedrock"
    model_id: str = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
    region: str = "us-east-1"
    temperature: float = 0.3
    max_tokens: int = 4096
    top_p: float = 0.8
    streaming: bool = True
    stop_sequences: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ModelCapabilities:
    """Model capability configurations"""
    prompt_caching: Dict[str, Any] = field(default_factory=lambda: {"enabled": False, "mode": "default"})
    tool_caching: Dict[str, Any] = field(default_factory=lambda: {"enabled": False, "mode": "default"})
    reasoning: Dict[str, Any] = field(default_factory=lambda: {"enabled": False, "budget_tokens": 4096})
    guardrails: Dict[str, Any] = field(default_factory=lambda: {"enabled": False})
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ToolConfig:
    """Tool configuration"""
    tool_id: str
    config_fields: Dict[str, Any] = field(default_factory=dict)
    env_vars: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CustomTool:
    """Custom tool definition"""
    name: str
    description: str
    code: str
    parameters: str = ""
    environment_variables: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MCPClient:
    """MCP client configuration"""
    name: str
    enabled: bool = True
    transport_type: str = "stdio"
    command: str = "uvx"
    args: str = ""
    url: str = ""
    auth_type: str = "none"
    auth_token: str = ""
    discovery_mode: str = "list"
    semantic_query: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MCPConfig:
    """MCP configuration"""
    enabled: bool = False
    clients: List[MCPClient] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "clients": [client.to_dict() for client in self.clients]
        }


@dataclass
class MemoryConfig:
    """Memory configuration"""
    enabled: bool = False
    provider: str = "agentcore"
    memory_id: str = "default"
    collection_name: str = "conversations"
    max_results: int = 10
    namespace: str = ""
    actor_id_config: Dict[str, Any] = field(default_factory=lambda: {"mode": "runtime_dynamic", "value": ""})
    session_id_config: Dict[str, Any] = field(default_factory=lambda: {"mode": "runtime_dynamic", "value": ""})
    mem0_enabled: bool = False
    mem0_env_vars: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ConversationManagerConfig:
    """Conversation manager configuration"""
    enabled: bool = False
    window_size: int = 10
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AgentConfig:
    """Complete agent configuration"""
    # Basic info
    name: str = "MyAgent"
    description: str = "AI Assistant"
    purpose: str = ""
    system_prompt: str = "You are a helpful AI assistant."
    
    # Model configuration
    model: ModelConfig = field(default_factory=ModelConfig)
    model_capabilities: ModelCapabilities = field(default_factory=ModelCapabilities)
    
    # Tools
    selected_tools: List[str] = field(default_factory=list)
    tool_configurations: Dict[str, ToolConfig] = field(default_factory=dict)
    custom_tools: List[CustomTool] = field(default_factory=list)
    marketplace_tools: List[Dict[str, Any]] = field(default_factory=list)
    
    # MCP
    mcp: MCPConfig = field(default_factory=MCPConfig)
    
    # Memory
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    
    # Conversation manager
    conversation_manager: ConversationManagerConfig = field(default_factory=ConversationManagerConfig)
    
    # Runtime
    runtime: str = "local"
    
    # Global env vars
    global_env_vars: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "description": self.description,
            "purpose": self.purpose,
            "system_prompt": self.system_prompt,
            "model": self.model.to_dict(),
            "model_capabilities": self.model_capabilities.to_dict(),
            "selected_tools": self.selected_tools,
            "tool_configurations": {k: v.to_dict() for k, v in self.tool_configurations.items()},
            "custom_tools": [tool.to_dict() for tool in self.custom_tools],
            "marketplace_tools": self.marketplace_tools,
            "mcp": self.mcp.to_dict(),
            "memory": self.memory.to_dict(),
            "conversation_manager": self.conversation_manager.to_dict(),
            "runtime": self.runtime,
            "global_env_vars": self.global_env_vars
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentConfig':
        """Create from dictionary (handles nested structures)"""
        # Handle nested configuration format
        if 'configuration' in data:
            config_data = data['configuration']
            # Merge top-level fields
            for key in ['name', 'description', 'purpose', 'system_prompt', 'runtime']:
                if key in data and data[key]:
                    config_data[key] = data[key]
            data = config_data
        
        # Create model config
        model_data = data.get('model', {})
        # If model is not a dict or is empty, create from top-level fields
        if not isinstance(model_data, dict) or not model_data:
            model_data = {
                'provider': data.get('modelProvider', 'bedrock'),
                'model_id': data.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'),
                'region': data.get('region', 'us-east-1'),
                'temperature': data.get('temperature', 0.3),
                'max_tokens': data.get('maxTokens', 4096),
                'top_p': data.get('topP', 0.8),
                'streaming': data.get('streaming', True),
                'stop_sequences': data.get('stopSequences')
            }
        else:
            # Merge top-level model fields - PRIORITIZE top-level fields over nested model fields
            # Top-level fields (from user selection) always override nested model fields
            if 'modelProvider' in data:
                model_data['provider'] = data.get('modelProvider')
            if 'modelId' in data:
                model_data['model_id'] = data.get('modelId')  # Always override with user's selection
            if 'region' in data:
                model_data['region'] = data.get('region')
            if 'temperature' in data:
                model_data['temperature'] = data.get('temperature')
            if 'maxTokens' in data:
                model_data['max_tokens'] = data.get('maxTokens')
            if 'topP' in data:
                model_data['top_p'] = data.get('topP')
            if 'streaming' in data:
                model_data['streaming'] = data.get('streaming')
            if 'stopSequences' in data:
                model_data['stop_sequences'] = data.get('stopSequences')
        
        model = ModelConfig(**model_data)
        
        # Create model capabilities (normalize camelCase to snake_case)
        capabilities_data = data.get('model_capabilities', data.get('modelCapabilities', {}))
        if capabilities_data:
            # Normalize field names from camelCase to snake_case
            normalized_capabilities = {}
            if 'promptCaching' in capabilities_data:
                normalized_capabilities['prompt_caching'] = capabilities_data['promptCaching']
            elif 'prompt_caching' in capabilities_data:
                normalized_capabilities['prompt_caching'] = capabilities_data['prompt_caching']
            
            if 'toolCaching' in capabilities_data:
                normalized_capabilities['tool_caching'] = capabilities_data['toolCaching']
            elif 'tool_caching' in capabilities_data:
                normalized_capabilities['tool_caching'] = capabilities_data['tool_caching']
            
            if 'reasoning' in capabilities_data:
                normalized_capabilities['reasoning'] = capabilities_data['reasoning']
            
            if 'guardrails' in capabilities_data:
                normalized_capabilities['guardrails'] = capabilities_data['guardrails']
            
            capabilities = ModelCapabilities(**normalized_capabilities)
        else:
            capabilities = ModelCapabilities()
        
        # Create tool configurations
        tool_configs = {}
        for tool_id, config in data.get('tool_configurations', data.get('toolConfigurations', {})).items():
            if isinstance(config, dict):
                tool_configs[tool_id] = ToolConfig(
                    tool_id=tool_id,
                    config_fields=config.get('configFields', config.get('config_fields', {})),
                    env_vars=config.get('envVars', config.get('env_vars', {}))
                )
        
        # Create custom tools
        custom_tools = []
        for tool in data.get('custom_tools', data.get('customTools', [])):
            if isinstance(tool, dict):
                custom_tools.append(CustomTool(
                    name=tool.get('name', 'custom_tool'),
                    description=tool.get('description', ''),
                    code=tool.get('code', ''),
                    parameters=tool.get('parameters', ''),
                    environment_variables=tool.get('environmentVariables', tool.get('environment_variables', {}))
                ))
        
        # Create MCP config
        mcp_data = data.get('mcp', {})
        mcp_clients = []
        for client in mcp_data.get('clients', []):
            if isinstance(client, dict):
                mcp_clients.append(MCPClient(
                    name=client.get('name', 'mcp_client'),
                    enabled=client.get('enabled', True),
                    transport_type=client.get('transportType', client.get('transport_type', 'stdio')),
                    command=client.get('command', 'uvx'),
                    args=client.get('args', ''),
                    url=client.get('url', ''),
                    auth_type=client.get('authType', client.get('auth_type', 'none')),
                    auth_token=client.get('authToken', client.get('auth_token', '')),
                    discovery_mode=client.get('discoveryMode', client.get('discovery_mode', 'list')),
                    semantic_query=client.get('semanticQuery', client.get('semantic_query', ''))
                ))
        
        mcp = MCPConfig(
            enabled=mcp_data.get('enabled', False),
            clients=mcp_clients
        )
        
        # Create memory config
        memory_data = data.get('memory', {})
        memory = MemoryConfig(
            enabled=memory_data.get('enabled', False),
            provider=memory_data.get('provider', 'agentcore'),
            memory_id=memory_data.get('memoryId', memory_data.get('memory_id', 'default')),
            collection_name=memory_data.get('collectionName', memory_data.get('collection_name', 'conversations')),
            max_results=memory_data.get('maxResults', memory_data.get('max_results', 10)),
            namespace=memory_data.get('namespace', ''),
            actor_id_config=memory_data.get('actorIdConfig', memory_data.get('actor_id_config', {"mode": "runtime_dynamic", "value": ""})),
            session_id_config=memory_data.get('sessionIdConfig', memory_data.get('session_id_config', {"mode": "runtime_dynamic", "value": ""})),
            mem0_enabled=memory_data.get('mem0Enabled', memory_data.get('mem0_enabled', False)),
            mem0_env_vars=memory_data.get('mem0EnvVars', memory_data.get('mem0_env_vars', {}))
        )
        
        # Create conversation manager config
        conv_mgr_data = data.get('conversation_manager', data.get('conversationManager', {}))
        conversation_manager = ConversationManagerConfig(
            enabled=conv_mgr_data.get('enabled', False),
            window_size=conv_mgr_data.get('windowSize', conv_mgr_data.get('window_size', 10))
        )
        
        return cls(
            name=data.get('name', 'MyAgent'),
            description=data.get('description', 'AI Assistant'),
            purpose=data.get('purpose', ''),
            system_prompt=data.get('system_prompt', data.get('systemPrompt', 'You are a helpful AI assistant.')),
            model=model,
            model_capabilities=capabilities,
            selected_tools=data.get('selected_tools', data.get('selectedTools', [])),
            tool_configurations=tool_configs,
            custom_tools=custom_tools,
            marketplace_tools=data.get('marketplace_tools', data.get('marketplaceTools', [])),
            mcp=mcp,
            memory=memory,
            conversation_manager=conversation_manager,
            runtime=data.get('runtime', 'local'),
            global_env_vars=data.get('global_env_vars', data.get('globalEnvVars', {}))
        )


@dataclass
class WorkflowConfig:
    """Complete workflow configuration"""
    name: str = "MyWorkflow"
    description: str = ""
    topology: str = "single-agent"
    agents: List[AgentConfig] = field(default_factory=list)
    connections: List[Dict[str, Any]] = field(default_factory=list)
    settings: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "description": self.description,
            "topology": self.topology,
            "agents": [agent.to_dict() for agent in self.agents],
            "connections": self.connections,
            "settings": self.settings
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkflowConfig':
        """Create from dictionary"""
        # Extract configuration if nested
        config_data = data.get('configuration', data)
        
        # Parse agents
        agents = []
        for agent_data in config_data.get('agents', []):
            agents.append(AgentConfig.from_dict(agent_data))
        
        return cls(
            name=data.get('name', 'MyWorkflow'),
            description=data.get('description', ''),
            topology=config_data.get('topology', config_data.get('flowType', 'single-agent')),
            agents=agents,
            connections=config_data.get('connections', []),
            settings=config_data.get('settings', {})
        )


@dataclass
class ProjectStructure:
    """Generated project structure"""
    files: Dict[str, str] = field(default_factory=dict)
    
    def add_file(self, path: str, content: str):
        """Add a file to the structure"""
        self.files[path] = content
    
    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary"""
        return self.files


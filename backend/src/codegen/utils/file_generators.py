"""
Utility file generators
Generates supporting files like main.py, requirements.txt, .env, etc.
"""

from typing import Dict, Any
from ..config.schema import AgentConfig


def generate_main_file(config: AgentConfig, agent_file_name: str) -> str:
    """Generate main.py entry point with AgentCore runtime support"""
    agent_name = config.name
    
    # Check if MCP is enabled
    enabled_clients = [c for c in config.mcp.clients if c.enabled] if config.mcp.enabled else []
    has_mcp = len(enabled_clients) > 0
    
    mcp_client_names = [
        c.name.lower().replace(' ', '_') if c.name else f'mcp_client_{i}'
        for i, c in enumerate(enabled_clients)
    ]
    
    mcp_imports = ""
    exit_stack_import = ""
    if has_mcp and mcp_client_names:
        mcp_imports = f"\n# Import MCP clients generated in tools.py\nfrom tools.tools import {', '.join(mcp_client_names)}"
        exit_stack_import = "\nfrom contextlib import ExitStack"
    
    # Generate agent initialization code (for AgentCore runtime - shared across requests)
    if has_mcp and mcp_client_names:
        discovery_blocks = []
        for name in mcp_client_names:
            discovery_blocks.append(f"""            try:
                stdio_mcp_client = {name}.__enter__()
                tools = stdio_mcp_client.list_tools_sync()
                aggregated_tools.extend(tools)
            except Exception as e:
                print(f"⚠️ MCP '{name}' unavailable: {{e}}", file=sys.stderr)""")
        discovery_str = '\n'.join(discovery_blocks)
        agent_init_code = f'''        # Initialize MCP clients and discover tools
        aggregated_tools = []
        _mcp_context_stack = ExitStack()
        _mcp_context_stack.__enter__()
        try:
{discovery_str}
            _agent_instance = create_agent(aggregated_tools)
        except Exception:
            if _mcp_context_stack:
                try:
                    _mcp_context_stack.__exit__(None, None, None)
                except Exception:
                    pass
            raise'''
    else:
        agent_init_code = '''        _agent_instance = create_agent()'''
    
    # Generate local CLI code (existing interactive loop)
    if has_mcp and mcp_client_names:
        discovery_blocks = []
        for name in mcp_client_names:
            discovery_blocks.append(f"""            try:
                stdio_mcp_client = stack.enter_context({name})
                tools = stdio_mcp_client.list_tools_sync()
                aggregated_tools.extend(tools)
            except Exception as e:
                print(f"⚠️ MCP '{name}' unavailable: {{e}}")""")
        discovery_str = '\n'.join(discovery_blocks)
        local_cli_code = f'''        # Initialize MCP clients and discover tools within active context
        aggregated_tools = []
        with ExitStack() as stack:
{discovery_str}

            # Initialize the agent with MCP tools (inside MCP context)
            agent = create_agent(aggregated_tools)

            print("✅ Agent initialized successfully!")
            print("💬 You can now interact with the agent.")
            print("📝 Type 'exit' or 'quit' to stop the agent.")
            print()
            while True:
                try:
                    user_input = input("👤 You: ")
                    if user_input.lower() in ['exit', 'quit', 'bye']:
                        print("👋 Goodbye!")
                        break
                    if not user_input.strip():
                        continue
                    print("🤖 Agent is thinking...")
                    print("🔄 Streaming response:")
                    agent_stream = agent.stream_async(user_input)
                    async for event in agent_stream:
                        if hasattr(event, 'data'):
                            print(event.data, end='', flush=True)
                        elif hasattr(event, 'current_tool_use') and event.current_tool_use.get('name'):
                            print(f"\\n🔧 USING TOOL: {{event.current_tool_use['name']}}")
                    print()
                except KeyboardInterrupt:
                    print("👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"❌ Error: {{e}}")
                    print("🔄 Please try again.")
                    print()
            return 0'''
    else:
        local_cli_code = '''        # Initialize the agent without MCP tools
        agent = create_agent()
        print("✅ Agent initialized successfully!")
        print("💬 You can now interact with the agent.")
        print("📝 Type 'exit' or 'quit' to stop the agent.")
        print()
        while True:
            try:
                user_input = input("👤 You: ")
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("👋 Goodbye!")
                    break
                if not user_input.strip():
                    continue
                print("🤖 Agent is thinking...")
                print("🔄 Streaming response:")
                agent_stream = agent.stream_async(user_input)
                async for event in agent_stream:
                    if hasattr(event, 'data'):
                        print(event.data, end='', flush=True)
                    elif hasattr(event, 'current_tool_use') and event.current_tool_use.get('name'):
                        print(f"\\n🔧 USING TOOL: {{event.current_tool_use['name']}}")
                print()
            except KeyboardInterrupt:
                print("👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {{e}}")
                print("🔄 Please try again.")
                print()
        return 0'''
    
    return f'''"""
{agent_name} - Main Entry Point
Generated by WeWake Agent Studio
Supports both local CLI and AgentCore runtime deployment
"""

import asyncio
import os
import sys
from dotenv import load_dotenv{exit_stack_import}

# Suppress OpenTelemetry and AWS resource detector warnings for local development
# These warnings are expected when running locally (no OTLP collector, no AWS metadata)
# IMPORTANT: Set these BEFORE any imports that might initialize OpenTelemetry
os.environ.setdefault('OTEL_SDK_DISABLED', 'false')
os.environ.setdefault('OTEL_LOG_LEVEL', 'ERROR')  # Reduce OpenTelemetry logging
os.environ.setdefault('OTEL_EXPORTER_OTLP_ENDPOINT', '')  # Disable OTLP exporter if not set
os.environ.setdefault('OTEL_METRICS_EXPORTER', 'none')  # Completely disable metrics export
os.environ.setdefault('OTEL_TRACES_EXPORTER', 'none')  # Disable traces export for local dev
os.environ.setdefault('OTEL_LOGS_EXPORTER', 'none')  # Disable logs export for local dev

# Suppress AWS resource detector warnings (ECS, EKS, EC2)
os.environ.setdefault('OTEL_RESOURCE_ATTRIBUTES', f'service.name={{agent_name}}')
os.environ.setdefault('OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED', 'false')

# Load environment variables
load_dotenv()

# Import the agent factory
from agents.{agent_file_name} import create_agent{mcp_imports}

# AgentCore Runtime Support
try:
    from bedrock_agentcore.runtime import BedrockAgentCoreApp
    AGENTCORE_AVAILABLE = True
except ImportError:
    AGENTCORE_AVAILABLE = False
    BedrockAgentCoreApp = None

# Initialize AgentCore app (if available)
if AGENTCORE_AVAILABLE:
    app = BedrockAgentCoreApp()

# Global agent instance (for AgentCore runtime - shared across requests)
_agent_instance = None
_mcp_context_stack = None

def get_agent():
    """
    Initialize and return the agent instance.
    Handles MCP clients if configured.
    This function is used by both AgentCore runtime and local CLI.
    """
    global _agent_instance, _mcp_context_stack
    
    if _agent_instance is None:
{agent_init_code}
    
    return _agent_instance

# AgentCore Runtime Entrypoint
# This entrypoint is called by: agentcore invoke '{{"prompt": "Hello"}}'
if AGENTCORE_AVAILABLE:
    @app.entrypoint
    def invoke(payload):
        """
        AgentCore runtime entrypoint.
        Called directly by agentcore invoke command.
        No chat interface - processes payload and returns response.
        
        Args:
            payload: Dict containing 'prompt' key with user message
            
        Returns:
            JSON-serializable response (string)
        """
        user_message = payload.get("prompt", "Hello")
        
        try:
            agent = get_agent()
            
            # Invoke agent directly (non-streaming for AgentCore)
            result = agent(user_message)
            
            # Return JSON-serializable response
            if hasattr(result, 'message'):
                return str(result.message)
            else:
                return str(result)
                
        except Exception as e:
            return {{"error": str(e)}}

# Local CLI Mode
async def main():
    """
    Interactive CLI mode.
    Run with: python main.py
    """
    print("🚀 Starting {agent_name}...")
    
    try:
{local_cli_code}
        
    except Exception as e:
        print(f"❌ Failed to initialize agent: {{e}}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    # Check if running under AgentCore runtime
    # AgentCore uses: agentcore launch --local or agentcore launch
    # This starts the runtime server (app.run()) which listens for invoke requests
    # When using: agentcore invoke '{{"prompt": "Hello"}}' - it calls the @app.entrypoint function
    if AGENTCORE_AVAILABLE and os.getenv("AGENTCORE_RUNTIME"):
        # Running under AgentCore - start the runtime server (no chat interface)
        app.run()
    else:
        # Running locally with python main.py - start interactive CLI
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
'''


def generate_requirements_file(config: AgentConfig) -> str:
    """Generate requirements.txt"""
    requirements = [
        'strands-agents',
        'strands-agents-builder',
        'python-dotenv>=1.0.0',
        'bedrock-agentcore'  # Always include for AgentCore runtime support
    ]
    
    # Add strands-agents-tools with selected tools
    if config.selected_tools:
        requirements.append(f"strands-agents-tools[{','.join(config.selected_tools)}]")
    else:
        requirements.append('strands-agents-tools[rss]')
    
    # Add Mem0 dependencies when Mem0 memory is enabled
    if config.memory.provider == 'mem0' and config.memory.mem0_enabled:
        requirements.append('mem0ai')
        requirements.append('opensearch-py')
    
    # Add uv package when MCP stdio clients are enabled (uv provides uvx command)
    if config.mcp.enabled and config.mcp.clients:
        enabled_clients = [c for c in config.mcp.clients if c.enabled]
        has_mcp_stdio = any(c.transport_type == 'stdio' for c in enabled_clients)
        if has_mcp_stdio:
            requirements.append('uv')  # uv package provides the uvx command
    
    return '\n'.join(requirements)


def generate_env_file(config: AgentConfig, is_public: bool = False) -> str:
    """Generate .env file
    
    Args:
        config: Agent configuration
        is_public: If True, sanitize all environment variable values to prevent exposure
    """
    env_lines = []
    
    def sanitize_value(var_name: str, value: str) -> str:
        """Sanitize environment variable value for public/marketplace"""
        if is_public:
            # For public/marketplace, ALWAYS use placeholders for any value that looks like a secret
            if value == '$placeholder' or value is None:
                return f"your_{var_name.lower().replace('_', '_')}_here"
            # Check if value looks like a real secret (not a placeholder pattern)
            placeholder_patterns = ['your_', '_here', 'placeholder', 'example', 'default']
            is_placeholder = any(pattern in str(value).lower() for pattern in placeholder_patterns)
            # If it's not a placeholder pattern, it's a real value - sanitize it
            if not is_placeholder and value and str(value).strip():
                return f"your_{var_name.lower().replace('_', '_')}_here"
        return value
    
    # AWS Configuration (always included for Bedrock models)
    model_provider = config.model.provider if hasattr(config, 'model') else 'bedrock'
    if model_provider == 'bedrock':
        region = config.model.region if hasattr(config.model, 'region') else 'us-east-1'
        env_lines.extend([
            '# AWS Configuration',
            '# AWS_ACCESS_KEY_ID=your_aws_access_key_id',
            '# AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key',
            f'# AWS_DEFAULT_REGION={region}',
            '# AWS_SESSION_TOKEN=your_session_token_if_using_temporary_credentials',
            ''
        ])
    
    # Essential Strands Tools Configuration (always included)
    # These are safe to include as-is (they're not secrets)
    global_env_vars = config.global_env_vars or {}
    env_lines.extend([
        '# Strands Tools Configuration',
        f"BYPASS_TOOL_CONSENT={global_env_vars.get('BYPASS_TOOL_CONSENT', 'False')}",
        f"STRANDS_TOOL_CONSOLE_MODE={global_env_vars.get('STRANDS_TOOL_CONSOLE_MODE', 'disabled')}",
        f"LOG_LEVEL={global_env_vars.get('LOG_LEVEL', 'WARNING')}",
        ''
    ])
    
    # Global environment variables (user-defined) - SANITIZE for public
    essential_keys = {'BYPASS_TOOL_CONSENT', 'STRANDS_TOOL_CONSOLE_MODE', 'LOG_LEVEL'}
    user_global_vars = {k: v for k, v in (global_env_vars.items() if global_env_vars else []) 
                        if k not in essential_keys and v}
    if user_global_vars:
        env_lines.append('# Global Environment Variables')
        for key, value in user_global_vars.items():
            sanitized = sanitize_value(key, value)
            env_lines.append(f'{key}={sanitized}')
        env_lines.append('')
    
    # Tool-specific environment variables - check both tool_configurations and required API keys
    selected_tools = config.selected_tools or []
    tool_configurations = config.tool_configurations or {}
    
    # Tool environment variables mapping - API keys and critical credentials
    TOOL_ENV_VARS = {
        'slack': {
            'section': 'Slack Configuration',
            'vars': ['SLACK_BOT_TOKEN=your_slack_bot_token_here', 'SLACK_CHANNEL=#general']
        },
        'generate_image_stability': {
            'section': 'Stability AI Configuration',
            'vars': ['STABILITY_API_KEY=your_stability_api_key_here']
        },
        'generate_image': {
            'section': 'OpenAI Configuration',
            'vars': ['OPENAI_API_KEY=your_openai_api_key_here']
        },
        'speak': {
            'section': 'OpenAI Configuration',
            'vars': ['OPENAI_API_KEY=your_openai_api_key_here']
        },
        'tavily_search': {
            'section': 'Tavily Configuration',
            'vars': ['TAVILY_API_KEY=your_tavily_api_key_here']
        },
        'tavily_extract': {
            'section': 'Tavily Configuration',
            'vars': ['TAVILY_API_KEY=your_tavily_api_key_here']
        },
        'tavily_crawl': {
            'section': 'Tavily Configuration',
            'vars': ['TAVILY_API_KEY=your_tavily_api_key_here']
        },
        'tavily_map': {
            'section': 'Tavily Configuration',
            'vars': ['TAVILY_API_KEY=your_tavily_api_key_here']
        },
        'use_aws': {
            'section': 'AWS Service Configuration',
            'vars': [
                '# Note: AWS credentials are typically set globally above',
                '# Additional AWS service-specific variables can be configured here'
            ]
        },
        'editor': {
            'section': 'Editor Configuration',
            'vars': ['EDITOR_PATH=your_editor_path_here', 'EDITOR_ARGS=your_editor_args_here']
        }
    }
    
    # Tools that share the same API key
    openai_tools = ['generate_image', 'speak']
    tavily_tools = ['tavily_search', 'tavily_extract', 'tavily_crawl', 'tavily_map']
    
    tool_vars_map = {}
    tool_sections_map = {}
    
    # Process user-configured tool env vars - SANITIZE for public
    for tool_id, tool_config in tool_configurations.items():
        for key, value in (tool_config.env_vars.items() if hasattr(tool_config, 'env_vars') else []):
            if value and not str(value).startswith('#'):
                # For public config, ALWAYS sanitize values to prevent exposure
                sanitized = sanitize_value(key, value)
                tool_vars_map[key] = sanitized
                if tool_id in TOOL_ENV_VARS:
                    tool_sections_map[key] = TOOL_ENV_VARS[tool_id]['section']
    
    # Add shared API keys
    openai_tools_selected = [t for t in selected_tools if t in openai_tools]
    tavily_tools_selected = [t for t in selected_tools if t in tavily_tools]
    
    if openai_tools_selected and 'OPENAI_API_KEY' not in tool_vars_map:
        tool_vars_map['OPENAI_API_KEY'] = 'your_openai_api_key_here'
        tool_sections_map['OPENAI_API_KEY'] = 'OpenAI Configuration'
    
    if tavily_tools_selected and 'TAVILY_API_KEY' not in tool_vars_map:
        tool_vars_map['TAVILY_API_KEY'] = 'your_tavily_api_key_here'
        tool_sections_map['TAVILY_API_KEY'] = 'Tavily Configuration'
    
    # Add other tool-specific required env vars
    for tool_id in selected_tools:
        if tool_id in TOOL_ENV_VARS:
            tool_config = TOOL_ENV_VARS[tool_id]
            for var_line in tool_config['vars']:
                if var_line.strip().startswith('#'):
                    continue
                if '=' in var_line:
                    var_name, default_value = var_line.split('=', 1)
                    if var_name not in tool_vars_map:
                        tool_vars_map[var_name] = default_value or f'your_{var_name.lower()}_here'
                        tool_sections_map[var_name] = tool_config['section']
    
    # Group tool vars by section
    tool_vars_by_section = {}
    for var_name, value in tool_vars_map.items():
        section = tool_sections_map.get(var_name, 'Additional Tool Configuration')
        if section not in tool_vars_by_section:
            tool_vars_by_section[section] = []
        tool_vars_by_section[section].append(f'{var_name}={value}')
    
    # Add ungrouped vars
    ungrouped_vars = [f'{k}={v}' for k, v in tool_vars_map.items() 
                     if k not in tool_sections_map]
    
    if tool_vars_by_section or ungrouped_vars:
        env_lines.append('# Tool-Specific Environment Variables')
        
        # Add grouped vars by section
        added_sections = set()
        for section, vars_list in tool_vars_by_section.items():
            if section not in added_sections:
                env_lines.append(f'# {section}')
                env_lines.extend(vars_list)
                env_lines.append('')
                added_sections.add(section)
        
        # Add ungrouped vars
        if ungrouped_vars:
            env_lines.append('# Additional Tool Configuration')
            env_lines.extend(ungrouped_vars)
            env_lines.append('')
    
    # Custom tool environment variables - SANITIZE for public
    custom_env_vars = []
    for tool in config.custom_tools:
        for key, value in tool.environment_variables.items():
            if value:
                sanitized = sanitize_value(key, value)
                custom_env_vars.append(f'{key}={sanitized}')
    
    if custom_env_vars:
        env_lines.append('# Custom Tool Environment Variables')
        env_lines.extend(custom_env_vars)
        env_lines.append('')
    
    # Marketplace tool environment variables - SANITIZE for public
    marketplace_env_vars = []
    for tool in config.marketplace_tools:
        if isinstance(tool, dict):
            for key, env_var in tool.get('environmentVariables', {}).items():
                value = env_var.get('value') if isinstance(env_var, dict) else env_var
                if value:
                    sanitized = sanitize_value(key, value)
                    marketplace_env_vars.append(f'{key}={sanitized}')
    
    if marketplace_env_vars:
        env_lines.append('# Marketplace Tool Environment Variables')
        env_lines.extend(marketplace_env_vars)
        env_lines.append('')
    
    # Mem0 environment variables - SANITIZE for public
    if config.memory.provider == 'mem0' and config.memory.mem0_enabled:
        mem0_env_vars = config.memory.mem0_env_vars or {}
        placeholder_config = getattr(config.memory, 'placeholder_config', {}).get('mem0', {}) if hasattr(config.memory, 'placeholder_config') else {}
        
        env_lines.append('# Mem0 Environment Variables')
        
        # MEM0_API_KEY - ALWAYS sanitize for public
        mem0_api_key = mem0_env_vars.get('MEM0_API_KEY', '')
        if is_public or placeholder_config.get('MEM0_API_KEY') or mem0_api_key == '$placeholder' or not mem0_api_key:
            env_lines.append('# MEM0_API_KEY=your_mem0_api_key_here')
        else:
            sanitized = sanitize_value('MEM0_API_KEY', mem0_api_key)
            env_lines.append(f"MEM0_API_KEY={sanitized}")
        
        # OPENSEARCH_HOST - ALWAYS sanitize for public
        opensearch_host = mem0_env_vars.get('OPENSEARCH_HOST', '')
        if is_public or placeholder_config.get('OPENSEARCH_HOST') or opensearch_host == '$placeholder' or not opensearch_host:
            env_lines.append('# OPENSEARCH_HOST=your_opensearch_host_here')
        else:
            sanitized = sanitize_value('OPENSEARCH_HOST', opensearch_host)
            env_lines.append(f"OPENSEARCH_HOST={sanitized}")
        
        # AWS_REGION (for OpenSearch) - ALWAYS sanitize for public
        aws_region = mem0_env_vars.get('AWS_REGION', '')
        if is_public or placeholder_config.get('AWS_REGION') or aws_region == '$placeholder' or not aws_region:
            env_lines.append('# AWS_REGION=your_aws_region_here')
        else:
            sanitized = sanitize_value('AWS_REGION', aws_region)
            env_lines.append(f"AWS_REGION={sanitized or 'us-west-2'}")
        
        # DEV mode (optional) - safe to include as-is
        if mem0_env_vars.get('DEV') == 'true':
            env_lines.append('DEV=true')
        else:
            env_lines.append('# DEV=false')
        
        env_lines.append('')
    
    return '\n'.join(env_lines)


def generate_mcp_utils_file() -> str:
    """Generate utils/mcp_utils.py"""
    return '''"""
MCP Utilities
Generated by WeWake Agent Studio
"""

from typing import Any, List


def get_all_mcp_tools_from_mcp_client(client) -> list:
    """
    Get all tools from an MCP client with pagination support.
    
    Args:
        client: MCP client instance
        
    Returns:
        List of all tools from the MCP client
    """
    more_tools = True
    tools: List[Any] = []
    pagination_token = None
    while more_tools:
        tmp_tools = client.list_tools_sync(pagination_token=pagination_token)
        tools.extend(tmp_tools)
        if getattr(tmp_tools, 'pagination_token', None) is None:
            more_tools = False
        else:
            more_tools = True
            pagination_token = tmp_tools.pagination_token
    return tools
'''


def generate_memory_utils_file() -> str:
    """Generate utils/memory_utils.py"""
    return '''"""
Memory Utilities
Generated by WeWake Agent Studio
"""
from uuid import uuid4
from typing import Optional
from strands.hooks import HookProvider, HookRegistry
from strands.events import AfterInvocationEvent


def resolve_actor_id(mode: str, manual_value: str = '', env_var: str = 'ACTOR_ID', default_value: str = 'anonymous_user') -> str:
    import os
    if mode == 'runtime_dynamic':
        return os.getenv(env_var, default_value)
    if mode == 'manual_constant':
        return manual_value or default_value
    # auto_generate
    return str(uuid4())


def resolve_session_id(mode: str, manual_value: str = '', env_var: str = 'SESSION_ID', default_value: str = 'default_session') -> str:
    import os
    if mode == 'runtime_dynamic':
        return os.getenv(env_var, default_value)
    if mode == 'manual_constant':
        return manual_value or default_value
    # auto_generate (new each run)
    return str(uuid4())


class MemoryHookProvider(HookProvider):
    """Hook provider for automatic memory management"""
    def __init__(self, memory_id: str, client: Optional[object], actor_id: str, session_id: str):
        self.memory_id = memory_id
        self.client = client
        self.actor_id = actor_id
        self.session_id = session_id

    def save_memories(self, event: AfterInvocationEvent):
        try:
            messages = getattr(event.agent, 'messages', [])
            if len(messages) >= 2:
                user_msg = None
                assistant_msg = None
                for msg in reversed(messages):
                    role = msg.get('role')
                    content0 = (msg.get('content') or [{}])[0]
                    if role == 'assistant' and not assistant_msg:
                        assistant_msg = content0.get('text')
                    elif role == 'user' and not user_msg and 'toolResult' not in content0:
                        user_msg = content0.get('text')
                        break
                if user_msg and assistant_msg and self.client is not None:
                    try:
                        self.client.create_event(
                            memory_id=self.memory_id,
                            actor_id=self.actor_id,
                            session_id=self.session_id,
                            messages=[(user_msg, 'USER'), (assistant_msg, 'ASSISTANT')]
                        )
                    except Exception:
                        pass
        except Exception:
            pass

    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(AfterInvocationEvent, self.save_memories)
'''


def generate_iam_utils_file() -> str:
    """Generate utils/iam.py"""
    return '''"""
IAM Utilities
Generated by WeWake Agent Studio
"""
# IAM utilities can be added here as needed
'''


def generate_auth_utils_file() -> str:
    """Generate utils/auth_utils.py"""
    return '''"""
Authentication Utilities
Generated by WeWake Agent Studio
"""
# Authentication utilities can be added here as needed
'''


def generate_readme_file(config: AgentConfig) -> str:
    """Generate README.md"""
    agent_name = config.name
    
    return f'''# {agent_name}

{config.description}

## Generated by WeWake Agent Studio

This agent was automatically generated using WeWake Agent Studio.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your actual values
```

3. Run the agent:
```bash
python main.py
```

## Configuration

- **Model**: {config.model.model_id}
- **Region**: {config.model.region}
- **Temperature**: {config.model.temperature}
- **Tools**: {len(config.selected_tools)} selected tools
- **Memory**: {"Enabled (" + config.memory.provider + ")" if config.memory.enabled else "Disabled"}
- **MCP**: {"Enabled (" + str(len([c for c in config.mcp.clients if c.enabled])) + " clients)" if config.mcp.enabled else "Disabled"}

## Purpose

{config.purpose or "No specific purpose defined"}

## System Prompt

```
{config.system_prompt}
```

## Support

For issues or questions, please refer to the WeWake Agent Studio documentation.
'''


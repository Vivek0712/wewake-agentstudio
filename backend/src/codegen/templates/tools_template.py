"""
Tools.py file template
Generates the tools/tools.py file from configuration
"""

from typing import Dict, Any
from ..config.schema import AgentConfig


def generate_tools_file(config: AgentConfig) -> str:
    """Generate the tools.py file from configuration"""
    
    # Check if any tools have environment variables
    has_env_vars = any(
        tool.environment_variables for tool in config.custom_tools
    ) or any(
        tool.get('environmentVariables', {}) for tool in config.marketplace_tools if isinstance(tool, dict)
    )
    
    # Generate custom tools code
    custom_tools_code = _generate_custom_tools(config)
    
    # Generate marketplace tools code
    marketplace_tools_code = _generate_marketplace_tools(config)
    
    # Generate MCP setup
    mcp_setup, mcp_tools_setup = _generate_mcp_setup(config)
    
    # Assemble the file
    env_import = '\nfrom dotenv import load_dotenv' if has_env_vars else ''
    env_load = '\n# Load environment variables\nload_dotenv()\n' if has_env_vars else ''
    
    return f'''from strands import tool{env_import}

{env_load}{mcp_setup}{mcp_tools_setup}# Custom Tools
# This file contains all custom tools created by the user

{custom_tools_code}

# Marketplace Tools
# These tools are imported from the marketplace

{marketplace_tools_code}'''


def _generate_custom_tools(config: AgentConfig) -> str:
    """Generate custom tools code"""
    if not config.custom_tools:
        return ""
    
    tools_code = []
    for tool in config.custom_tools:
        tools_code.append(tool.code)
    
    return '\n\n'.join(tools_code)


def _generate_marketplace_tools(config: AgentConfig) -> str:
    """Generate marketplace tools code"""
    if not config.marketplace_tools:
        return ""
    
    tools_code = []
    for tool in config.marketplace_tools:
        if not isinstance(tool, dict):
            continue
        
        tool_name = tool.get('name', 'marketplace_tool')
        tool_desc = tool.get('description', 'Marketplace tool')
        tool_code = tool.get('code', '')
        env_vars = tool.get('environmentVariables', {})
        
        if tool_code:
            tools_code.append(f'''# Marketplace Tool: {tool_name}
# This tool is imported from the marketplace
# Environment variables: {', '.join(env_vars.keys())}

{tool_code}''')
        else:
            # Generate placeholder
            tool_func_name = tool_name.replace(' ', '_').lower()
            tools_code.append(f'''# Marketplace Tool: {tool_name}
# This tool is imported from the marketplace
# Environment variables: {', '.join(env_vars.keys())}

@tool
def {tool_func_name}():
    """{tool_desc}"""
    # This is a placeholder for marketplace tool
    # The actual implementation would be imported from the marketplace
    return "Marketplace tool placeholder"''')
    
    return '\n\n'.join(tools_code)


def _generate_mcp_setup(config: AgentConfig) -> tuple:
    """Generate MCP client setup and tools setup"""
    if not config.mcp.enabled or not config.mcp.clients:
        return "", ""
    
    enabled_clients = [c for c in config.mcp.clients if c.enabled]
    if not enabled_clients:
        return "", ""
    
    # Generate client setup
    mcp_setup = '''
# MCP Client Setup
from mcp import StdioServerParameters, stdio_client
from strands.tools.mcp import MCPClient
from utils.mcp_utils import get_all_mcp_tools_from_mcp_client, tool_search
from utils.auth_utils import get_gateway_bearer_token

'''
    
    client_setups = []
    for index, client in enumerate(enabled_clients):
        client_var_name = client.name.lower().replace(' ', '_') if client.name else f'mcp_client_{index}'
        
        if client.transport_type == "stdio":
            args_list = client.args.split(' ') if client.args else ["awslabs.aws-documentation-mcp-server@latest"]
            args_str = ', '.join([f'"{arg}"' for arg in args_list])
            
            client_setups.append(f'''# Connect to an MCP server using stdio transport
{client_var_name} = MCPClient(lambda: stdio_client(
    StdioServerParameters(
        command="{client.command or 'uvx'}", 
        args=[{args_str}]
    )
))''')
        
        elif client.transport_type == "streamable_http":
            client_setups.append(f'''# Connect to an MCP server using streamable HTTP transport
from mcp.client.streamable_http import streamablehttp_client
{client_var_name} = MCPClient(lambda: streamablehttp_client("{client.url or 'http://localhost:8000/mcp'}"))''')
        
        elif client.transport_type == "agentcore_gateway":
            setup_code = f'''# Connect to AgentCore Gateway using streamable HTTP transport with auth
from mcp.client.streamable_http import streamablehttp_client
{client_var_name} = MCPClient(lambda: streamablehttp_client(f"{client.url}", headers={{"Authorization": f"Bearer {{get_gateway_bearer_token()}}"}}))'''
            client_setups.append(setup_code)
    
    mcp_setup += '\n\n'.join(client_setups) + '\n\n'
    
    # Generate tools setup
    client_names = [
        client.name.lower().replace(' ', '_') if client.name else f'mcp_client_{index}'
        for index, client in enumerate(enabled_clients)
    ]
    
    client_meta = []
    for client in enabled_clients:
        meta = {
            "transport": client.transport_type,
            "url": client.url or '',
            "token": client.auth_token if client.auth_type == 'bearer' else '',
            "discovery": client.discovery_mode or ('all' if client.transport_type == 'agentcore_gateway' else 'list'),
            "query": client.semantic_query or ''
        }
        client_meta.append(f'    {meta}')
    
    client_names_str = ', '.join(client_names)
    client_meta_str = ',\n'.join(client_meta)
    
    mcp_tools_setup = f'''
# MCP Tools Setup
# These tools are discovered from MCP servers at runtime

# Aggregate tools from all enabled clients respecting transport & discovery mode
mcp_clients = [{client_names_str}]

# Store client metadata for discovery mode
mcp_client_meta = [
{client_meta_str}
]

def get_mcp_tools():
    all_mcp_tools = []
    for idx, client in enumerate(mcp_clients):
        meta = mcp_client_meta[idx] if idx < len(mcp_client_meta) else {{"transport": "stdio", "discovery": "list"}}
        try:
            with client as stdio_mcp_client:
                # Get the tools from the MCP server (stdio)
                tools = stdio_mcp_client.list_tools_sync()
                all_mcp_tools.extend(tools)
        except Exception as e:
            print(f"Warning: Could not connect to MCP client: {{e}}")
    return all_mcp_tools

# Initialize MCP tools (will be populated at runtime)
mcp_tools = get_mcp_tools()
'''
    
    return mcp_setup, mcp_tools_setup


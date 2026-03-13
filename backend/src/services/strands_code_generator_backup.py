import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from .shared_config import (
    STRANDS_TOOLS, 
    AGENTCORE_TOOLS_MAPPING, 
    TOOLS_REQUIRING_CONFIG, 
    DEFAULT_MODEL_CONFIG, 
    BEDROCK_REASONING_CONSTRAINTS,
    generate_env_file_content
)

class StrandsCodeGenerator:
    """Comprehensive Strands code generator with AgentCore integration"""
    
    def __init__(self):
        # Use shared configuration for consistency
        self.strands_tools = STRANDS_TOOLS
        self.tools_requiring_config = TOOLS_REQUIRING_CONFIG
        self.agentcore_tools_mapping = AGENTCORE_TOOLS_MAPPING

    def _sanitize_name(self, name: str) -> str:
        """Sanitize a name for use as a Python module name"""
        if not name:
            return 'agent'
        
        # Convert to string, lowercase, and trim
        sanitized = str(name).lower().strip()
        
        # Replace non-alphanumeric characters with underscores
        sanitized = ''.join(c if c.isalnum() else '_' for c in sanitized)
        
        # Remove leading/trailing underscores
        sanitized = sanitized.strip('_')
        
        # Prefix with underscore if starts with digit
        if sanitized and sanitized[0].isdigit():
            sanitized = '_' + sanitized
        
        # Return 'agent' if empty after sanitization
        return sanitized if sanitized else 'agent'

    def _convert_decimals(self, obj):
        """Convert Decimal objects to float for JSON serialization"""
        from decimal import Decimal
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: self._convert_decimals(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_decimals(item) for item in obj]
        else:
            return obj

    def generate_single_agent_code(self, agent_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Python code for a single agent using the original structure"""
        try:
            agent_name = agent_data.get('name', 'MyAgent')
            agent_file_name = self._sanitize_name(agent_name)
            
            # Generate the main agent file
            agent_file = self._generate_single_agent_file(agent_data)
            
            # Generate tools file
            tools_file = self._generate_single_agent_tools(agent_data)
            
            # Generate main.py entry point
            main_file = self._generate_single_agent_main(agent_data, agent_file_name)
            
            # Generate requirements.txt
            requirements_file = self._generate_single_agent_requirements(agent_data)
            
            # Generate .env file
            env_file = self._generate_single_agent_env(agent_data)
            
            # Generate README.md
            readme_file = self._generate_single_agent_readme(agent_data)
            
            return {
                f'agents/{agent_file_name}.py': agent_file,
                'tools/__init__.py': '',
                'tools/tools.py': tools_file,
                'utils/__init__.py': '',
                'utils/mcp_utils.py': self._generate_mcp_utils(),
                'utils/memory_utils.py': self._generate_memory_utils(),
                'utils/iam.py': self._generate_iam_utils(),
                'utils/auth_utils.py': self._generate_auth_utils(),
                'main.py': main_file,
                'requirements.txt': requirements_file,
                '.env': env_file,
                'README.md': readme_file
            }
            
        except Exception as e:
            raise Exception(f"Failed to generate single agent code: {str(e)}")

    def generate_complete_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate complete workflow with modular agent directories"""
        try:
            # Generate main workflow orchestration
            main_code = self._generate_main_workflow(workflow_data)
            
            # Generate complete agent directories
            agent_directories = self._generate_complete_agent_directories(workflow_data)
            
            # Generate global configuration
            global_config = self._generate_global_config(workflow_data)
            
            # Generate deployment files (removed for single-agent compatibility)
            deployment_files = {}
            
            return {
                'main.py': main_code,
                '.env': self._generate_global_env_file(workflow_data),
                'requirements.txt': self._generate_global_requirements(workflow_data),
                'README.md': self._generate_workflow_readme(workflow_data),
                **agent_directories,
                **global_config,
                **deployment_files
            }
            
        except Exception as e:
            raise Exception(f"Failed to generate workflow code: {str(e)}")

    def _generate_main_workflow(self, workflow_data: Dict[str, Any]) -> str:
        """Generate main workflow orchestration file"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        agents = workflow_data.get('agents', [])
        topology = workflow_data.get('configuration', {}).get('topology')
        
        # Generate agent imports
        agent_imports = []
        agent_instances = []
        
        # Pre-compute first agent name for use in template
        first_agent_name = agents[0].get('name', 'Agent') if agents else 'Agent'
        first_agent_safe = self._sanitize_name(first_agent_name) or 'agent'
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name', 'Agent')
            safe_name = self._sanitize_name(agent_name) or f"agent_{index+1}"
            agent_imports.append(f"from {safe_name}.agents.{safe_name} import {safe_name}_agent")
            agent_instances.append(f"    {safe_name}_agent = {safe_name}_agent")
        
        return f'''"""
{workflow_name} - Multi-Agent Workflow
Generated by WeWake Agent Studio
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This workflow uses the {topology} pattern with complete agent isolation.
Each agent has its own complete directory structure.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import agents from their respective directories
{chr(10).join(agent_imports)}

class {workflow_name.replace(' ', '_')}Workflow:
    """Multi-agent workflow for {workflow_name}"""
    
    def __init__(self):
        # Initialize agents
{chr(10).join(agent_instances)}
        
        # Validate agent compatibility
        self._validate_compatibility()
    
    def _validate_compatibility(self):
        """Ensure all agents are compatible with the workflow topology"""
        topology = "{topology}"
        print(f"✅ Validating compatibility for {topology} topology...")
    
    async def process_request(self, request: str) -> str:
        """Process request using multi-agent workflow"""
        
        if "{topology}" == "agent-as-tools" and len(self.agents) > 0:
            # Use orchestrator to coordinate tool agents
            orchestrator = self.{first_agent_safe}_agent
            response = await orchestrator(request)
            return response
        elif len(self.agents) > 0:
            # Handle other topologies
            # For now, use the first agent
            first_agent = self.{first_agent_safe}_agent
            response = await first_agent(request)
            return response
        else:
            return "No agents configured in this workflow."

async def main():
    """Main workflow execution"""
    print("🚀 Starting {workflow_name}...")
    
    # Initialize workflow
    workflow = {workflow_name.replace(' ', '_')}Workflow()
    print("✅ Workflow initialized successfully!")
    
    # Example usage
    response = await workflow.process_request(
        "Hello, how can you help me?"
    )
    print(f"📝 Response: {{response}}")

if __name__ == "__main__":
    asyncio.run(main())
'''

    def _generate_agent_as_tools_workflow(self, workflow_data: Dict[str, Any]) -> str:
        """Generate Agent as Tools workflow where main.py = orchestrator code"""
        agents = workflow_data.get('agents', [])
        workflow_name = workflow_data.get('name', 'My Workflow')
        
        if len(agents) < 2:
            raise ValueError("Agent as Tools workflow requires at least 2 agents (orchestrator + tool agent)")
        
        # First agent is the orchestrator
        orchestrator = agents[0]
        tool_agents = agents[1:]
        
        orchestrator_name = orchestrator.get('name', 'Orchestrator')
        orchestrator_safe_name = self._sanitize_name(orchestrator_name) or 'orchestrator'
        
        # Generate tool agent imports for the orchestrator
        tool_imports = []
        tool_functions = []
        
        for index, tool_agent in enumerate(tool_agents):
            tool_agent_name = tool_agent.get('name', f'Tool Agent {index + 1}')
            tool_agent_safe_name = self._sanitize_name(tool_agent_name) or f'tool_agent_{index + 1}'
            
            # Import the tool agent
            tool_imports.append(f"from agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent")
            
            # Create tool function that wraps the agent
            tool_function = f'''@tool
def {tool_agent_safe_name}_tool(query: str) -> str:
    """
    {tool_agent.get('description', f'Tool agent for {tool_agent_name}')}
    
    Args:
        query: The query to send to the {tool_agent_name}
        
    Returns:
        The response from the {tool_agent_name}
    """
    # Initialize the {tool_agent_name} agent
    from agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent
    
    # Use the agent to process the query
    response = {tool_agent_safe_name}_agent(query)
    return response'''
            
            tool_functions.append(tool_function)
        
        # Generate the orchestrator's model configuration
        model_config = self._generate_model_config(orchestrator)
        
        # Generate the orchestrator's tools configuration
        tools_code = self._generate_tools_config(orchestrator)
        
        # Generate the orchestrator's system prompt
        system_prompt = orchestrator.get('systemPrompt', 'You are a helpful AI assistant.')
        
        # Generate the orchestrator's AgentCore configuration
        agentcore_config = self._generate_agentcore_config(orchestrator)
        
        # Generate the orchestrator's global tool settings
        global_settings = self._generate_global_tool_settings(orchestrator)
        
        # Generate the orchestrator's constants
        constants = self._generate_constants(orchestrator)
        
        # Generate conversation management
        conv_config = self._generate_conversation_manager_config(orchestrator)
        
        # Get tool agent tools for the orchestrator
        tool_agent_tools = []
        for tool_agent in tool_agents:
            tool_agent_name = tool_agent.get('name', 'Tool Agent')
            tool_agent_safe_name = self._sanitize_name(tool_agent_name) or 'tool_agent'
            tool_agent_tools.append(f'{tool_agent_safe_name}_tool')
        
        # Combine regular tools with tool agent tools
        regular_tools = self._get_tools_list(orchestrator)
        all_tools = f'[{regular_tools}, {", ".join(tool_agent_tools)}]' if regular_tools else f'[{", ".join(tool_agent_tools)}]'
        
        return f'''"""
{workflow_name} - Agent as Tools Workflow (Orchestrator)
Generated by WeWake Agent Studio
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This is the main orchestrator agent that coordinates tool agents.
The workflow implements the Agent as Tools pattern where:
- This orchestrator coordinates and delegates tasks to tool agents
- Tool agents are wrapped as @tool functions and used by this orchestrator
"""

import os
import asyncio
from strands import Agent, tool
from strands.models import BedrockModel
from strands.agentcore import AgentCore
from dotenv import load_dotenv
from strands.tools import *

# Import tool agents
{chr(10).join(tool_imports)}

# Import tool functions from orchestrator's tools.py file
from agents.{orchestrator_safe_name}_tools import {', '.join([f'{self._sanitize_name(agent.get("name", f"Tool Agent {i+1}")) or f"tool_agent_{i+1}"}_tool' for i, agent in enumerate(tool_agents)])}

# Load environment variables at module import to support tool defaults
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

{global_settings if global_settings.strip() else ''}

{constants if constants.strip() else ''}

{model_config}

{tools_code if tools_code.strip() else ''}

{agentcore_config if agentcore_config.strip() else ''}

{conv_config if conv_config.strip() else ''}

# Create the orchestrator agent instance
{orchestrator_safe_name}_agent = Agent(
    model=bedrock_model,
    system_prompt="""{system_prompt}""",
    tools={all_tools},
    name="{orchestrator_name}",
    description="{orchestrator.get('description', 'AI Assistant')}",
    record_direct_tool_call=True,
    load_tools_from_directory={orchestrator.get("autoLoadTools", False)}{self._get_conversation_manager_param(orchestrator)}
)

async def main():
    """Main Agent as Tools workflow orchestration"""
    print("🚀 Starting {workflow_name} (Agent as Tools pattern)...")
    print(f"✅ Initializing {orchestrator_name} with {len(tool_agents)} tool agents...")
    
    # Load environment variables
    load_env()
    
    # Start workflow
    print("✅ Agent as Tools workflow initialized successfully!")
    
    # Example: Run a simple interaction with the orchestrator
    # The orchestrator will automatically use the appropriate tool agents
    # response = await {orchestrator_safe_name}_agent("Hello, how can you help me?")
    # print(response)

if __name__ == "__main__":
    asyncio.run(main())
'''

    def _generate_complete_agent_directories(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate complete agent directories with full structure"""
        agent_files = {}
        agents = workflow_data.get('agents', [])
        topology = workflow_data.get('configuration', {}).get('topology')
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name') or agent.get('id') or f"agent_{index+1}"
            safe_name = self._sanitize_name(agent_name)
            if not safe_name:
                safe_name = f"agent_{index+1}"
            
            # Determine agent role
            is_orchestrator = topology == 'agent-as-tools' and index == 0
            agent_role = 'orchestrator' if is_orchestrator else 'tool'
            
            # Generate complete agent directory structure
            agent_dir = f"{safe_name}/"
            
            # Main entry point
            agent_files[f"{agent_dir}main.py"] = self._generate_agent_main_entry(agent, agent_role)
            
            # Agents subdirectory
            agent_files[f"{agent_dir}agents/__init__.py"] = ""
            agent_files[f"{agent_dir}agents/{safe_name}.py"] = self._generate_agent_implementation(agent, workflow_data, index)
            
            # Tools subdirectory
            agent_files[f"{agent_dir}tools/__init__.py"] = ""
            if is_orchestrator:
                # For orchestrator, generate tools that wrap other agents
                agent_files[f"{agent_dir}tools/tools.py"] = self._generate_orchestrator_tools(workflow_data)
            else:
                # For tool agents, generate regular tools
                agent_files[f"{agent_dir}tools/tools.py"] = self._generate_agent_tools(agent, workflow_data, index)
            
            # Utils subdirectory
            agent_files[f"{agent_dir}utils/__init__.py"] = ""
            agent_files[f"{agent_dir}utils/mcp_utils.py"] = self._generate_mcp_utils()
            agent_files[f"{agent_dir}utils/memory_utils.py"] = self._generate_memory_utils()
            agent_files[f"{agent_dir}utils/iam.py"] = self._generate_iam_utils()
            agent_files[f"{agent_dir}utils/auth_utils.py"] = self._generate_auth_utils()
            
            # Configuration files
            agent_files[f"{agent_dir}requirements.txt"] = self._generate_agent_requirements(agent)
            agent_files[f"{agent_dir}.env"] = self._generate_agent_env_file(agent)
            agent_files[f"{agent_dir}iam.json"] = self._generate_agent_iam_policy(agent)
            agent_files[f"{agent_dir}README.md"] = self._generate_agent_readme(agent, agent_role)
        
        return agent_files

    def _generate_agent_main_entry(self, agent: Dict[str, Any], role: str) -> str:
        """Generate main.py entry point for individual agent"""
        agent_name = agent.get('name', 'Agent')
        safe_name = self._sanitize_name(agent_name)
        
        return f'''"""
{agent_name} - Agent Entry Point
Generated by WeWake Agent Studio
Role: {role.title()}
"""

import asyncio
import os
import sys
from pathlib import Path

# Add agent directory to Python path
agent_root = Path(__file__).parent
sys.path.insert(0, str(agent_root))

# Import the agent
from agents.{safe_name} import {safe_name}_agent

async def main():
    """Main agent execution"""
    print(f"🚀 Starting {agent_name}...")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Use the agent
    response = await {safe_name}_agent("Hello, how can you help me?")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
'''

    def _generate_agent_implementation(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int) -> str:
        """Generate main agent implementation file"""
        agent_name = agent.get('name', 'Agent')
        safe_name = self._sanitize_name(agent_name)
        description = agent.get('description', 'AI Assistant')
        
        # Check if this is an orchestrator in agent-as-tools workflow
        topology = workflow_data.get('configuration', {}).get('topology')
        is_orchestrator = topology == 'agent-as-tools' and index == 0
        
        # Generate model configuration
        model_config = self._generate_model_config(agent)
        
        # Generate tools configuration
        tools_code = self._generate_tools_config(agent)
        
        # Generate system prompt
        system_prompt = agent.get('systemPrompt', 'You are a helpful AI assistant.')
        
        # Generate agent instance
        tools_list = self._get_tools_list(agent)
        
        # For orchestrator, add tool agent imports
        tool_agent_imports = ""
        if is_orchestrator and workflow_data:
            tool_agents = workflow_data.get('agents', [])[1:]  # Skip orchestrator
            for tool_agent in tool_agents:
                tool_agent_name = tool_agent.get('name', 'Tool Agent')
                tool_agent_safe_name = self._sanitize_name(tool_agent_name) or 'tool_agent'
                tool_agent_imports += f"from ...{tool_agent_safe_name}.agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent\n"
        
        return f'''"""
{agent_name} - Main Agent Implementation
Generated by WeWake Agent Studio
Role: {'Orchestrator' if is_orchestrator else 'Tool Agent'}
Description: {description}
"""

import os
import asyncio
from strands import Agent
from strands.models import BedrockModel
from strands.agentcore import AgentCore
from dotenv import load_dotenv
from strands.tools import *

# Import agent-specific tools
from tools.tools import *

# Import tool agents (for orchestrator)
{tool_agent_imports}

# Load environment variables
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

{model_config}

{tools_code if tools_code.strip() else ''}

# Create agent instance
{safe_name}_agent = Agent(
    model=bedrock_model,
    system_prompt="""{system_prompt}""",
    tools={tools_list},
    name="{agent_name}",
    description="{description}",
    record_direct_tool_call=True,
    load_tools_from_directory={agent.get("autoLoadTools", False)}
)

# Export agent instance
__all__ = ['{safe_name}_agent']

# Example usage
async def run_{safe_name}():
    """Run the {agent_name} agent"""
    response = await {safe_name}_agent("Hello! How can I help you today?")
    return response

if __name__ == "__main__":
    asyncio.run(run_{safe_name}())
'''

    def _generate_orchestrator_tools(self, workflow_data: Dict[str, Any]) -> str:
        """Generate orchestrator's tools.py that wraps other agents as tools"""
        agents = workflow_data.get('agents', [])
        orchestrator = agents[0] if agents else {}
        tool_agents = agents[1:] if len(agents) > 1 else []
        
        # Generate agent imports
        agent_imports = []
        tool_functions = []
        
        for index, tool_agent in enumerate(tool_agents):
            tool_agent_name = tool_agent.get('name', f'Tool Agent {index + 1}')
            tool_agent_safe_name = self._sanitize_name(tool_agent_name) or f'tool_agent_{index + 1}'
            
            # Add import
            agent_imports.append(f"from {tool_agent_safe_name}.agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent")
            
            # Add tool function
            tool_function = f'''@tool
def {tool_agent_safe_name}_tool(query: str) -> str:
    """
    {tool_agent_name} Tool
    
    This tool wraps the {tool_agent_name} agent and allows the orchestrator
    to delegate specific tasks to this specialized agent.
    
    Args:
        query: The query to send to the {tool_agent_name}
        
    Returns:
        The response from the {tool_agent_name} agent
    """
    try:
        # Use the {tool_agent_name} agent to process the query
        response = {tool_agent_safe_name}_agent(query)
        return response
    except Exception as e:
        return f"Error in {tool_agent_safe_name} tool: {{str(e)}}"'''
            
            tool_functions.append(tool_function)
        
        # Generate available tools list
        tool_names = [f'{self._sanitize_name(agent.get("name", f"Tool Agent {i+1}")) or f"tool_agent_{i+1}"}_tool' for i, agent in enumerate(tool_agents)]
        
        return f'''"""
Tools for Orchestrator - Agent as Tools Pattern
Generated by WeWake Agent Studio

This file contains tool functions that wrap other agents as tools for the orchestrator.
In the Agent as Tools pattern, the orchestrator uses other agents as intelligent tools.
"""

import sys
import os
from pathlib import Path
from strands import tool

# Add project root to Python path to import other agents
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import agent instances from their respective directories
{chr(10).join(agent_imports)}

{chr(10).join(tool_functions)}

# List of all available tools for the orchestrator
available_tools = [
    # Agent as Tools
    {', '.join([f"{tool_name}" for tool_name in tool_names]) if tool_names else '# No agent tools'},
]

# Tool descriptions for the orchestrator's system prompt
tool_descriptions = {{
    {', '.join([f"'{tool_name}': 'Use this tool for {agent.get('description', 'specific tasks')}.'" for tool_name, agent in zip(tool_names, tool_agents)]) if tool_names else '# No tool descriptions'}
}}
'''

    def _generate_agent_tools(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int) -> str:
        """Generate agent-specific tools file"""
        agent_name = agent.get('name', 'Agent')
        custom_tools = agent.get('customTools', [])
        marketplace_tools = agent.get('marketplaceTools', [])
        
        # Generate custom tools
        custom_tools_code = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_code = tool.get('code', '')
                if tool_code:
                    custom_tool_functions.append(tool_code)
            
            if custom_tool_functions:
                custom_tools_code = f"""
# Custom Tools for {agent_name}
from strands import tool

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools
        marketplace_tools_code = ""
        if marketplace_tools:
            marketplace_tool_comments = []
            for tool in marketplace_tools:
                tool_name = tool.get("name", "Marketplace Tool")
                tool_desc = tool.get("description", "Marketplace tool")
                marketplace_tool_comments.append(f"# {tool_name} - {tool_desc}\n# TODO: Import and configure marketplace tool")
            
            marketplace_tools_code = f"""
# Marketplace Tools for {agent_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_comments)}
"""
        
        return f'''"""
Tools for {agent_name}
Generated by WeWake Agent Studio

This file contains tool functions specific to {agent_name}.
"""

from strands import tool

{custom_tools_code}

{marketplace_tools_code}

# List of all available tools for {agent_name}
available_tools = [
    # Custom tools
    {', '.join([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools]) if custom_tools else '# No custom tools'},
    # Marketplace tools  
    {', '.join([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools]) if marketplace_tools else '# No marketplace tools'}
]
'''

    def _generate_mcp_utils(self) -> str:
        """Generate MCP utilities"""
        return '''"""
MCP (Model Context Protocol) Utilities
Generated by WeWake Agent Studio
"""

# MCP utilities for agent communication
def setup_mcp_client():
    """Setup MCP client for external tool communication"""
    pass

def handle_mcp_request(request):
    """Handle MCP request"""
    pass
'''

    def _generate_memory_utils(self) -> str:
        """Generate memory utilities"""
        return '''"""
Memory Management Utilities
Generated by WeWake Agent Studio
"""

# Memory utilities for agent state management
def setup_memory():
    """Setup memory for agent"""
    pass

def save_memory(data):
    """Save data to memory"""
    pass

def load_memory():
    """Load data from memory"""
    pass
'''

    def _generate_iam_utils(self) -> str:
        """Generate IAM utilities"""
        return '''"""
AWS IAM Utilities
Generated by WeWake Agent Studio
"""

import boto3

def setup_iam_client():
    """Setup IAM client"""
    return boto3.client('iam')

def check_permissions():
    """Check required permissions"""
    pass
'''

    def _generate_auth_utils(self) -> str:
        """Generate authentication utilities"""
        return '''"""
Authentication Utilities
Generated by WeWake Agent Studio
"""

def setup_auth():
    """Setup authentication"""
    pass

def validate_token(token):
    """Validate authentication token"""
    pass
'''

    def _generate_agent_env_file(self, agent: Dict[str, Any]) -> str:
        """Generate agent-specific environment file"""
        agent_name = agent.get('name', 'Agent')
        
        return f'''# Environment Variables for {agent_name}
# Generated by WeWake Agent Studio

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-west-2

# Bedrock Configuration
BEDROCK_MODEL_ID={agent.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
BEDROCK_REGION={agent.get('configuration', {}).get('region', 'us-west-2')}

# Agent Configuration
AGENT_NAME={agent_name}
AGENT_DESCRIPTION={agent.get('description', 'AI Assistant')}

# Tool Configuration
BYPASS_TOOL_CONSENT=true
'''

    def _generate_agent_iam_policy(self, agent: Dict[str, Any]) -> str:
        """Generate agent-specific IAM policy"""
        agent_name = agent.get('name', 'Agent')
        
        return f'''{{
  "Version": "2012-10-17",
  "Statement": [
    {{
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": "*"
    }},
    {{
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "*"
    }}
  ]
}}'''

    def _generate_agent_readme(self, agent: Dict[str, Any], role: str) -> str:
        """Generate agent-specific README file"""
        agent_name = agent.get('name', 'Agent')
        description = agent.get('description', 'AI Assistant')
        
        return f'''# {agent_name}

## Overview
{description}

## Role
This agent serves as a **{role}** in multi-agent workflows.

## Configuration
- **Model**: {agent.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
- **Provider**: {agent.get('configuration', {}).get('modelProvider', 'bedrock')}
- **Region**: {agent.get('configuration', {}).get('region', 'us-west-2')}

## Tools
This agent has access to the following tools:
- Custom tools: {len(agent.get('customTools', []))}
- Marketplace tools: {len(agent.get('marketplaceTools', []))}

## Usage
```python
from {self._sanitize_name(agent_name)}.agents.{self._sanitize_name(agent_name)} import {self._sanitize_name(agent_name)}_agent

# Use the agent
response = await {self._sanitize_name(agent_name)}_agent("Your query here")
```

## Testing
Run tests with:
```bash
cd {self._sanitize_name(agent_name)}
python -m pytest tests/
```

## Dependencies
Install dependencies with:
```bash
pip install -r requirements.txt
```
'''

    def _generate_global_config(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate global configuration files"""
        return {
            'config/workflow_config.json': self._generate_workflow_config(workflow_data),
            'config/agent_registry.json': self._generate_agent_registry(workflow_data),
            'config/deployment_config.json': self._generate_deployment_config(workflow_data)
        }

    def _generate_workflow_config(self, workflow_data: Dict[str, Any]) -> str:
        """Generate workflow configuration file"""
        return json.dumps(self._convert_decimals({
            'workflow': {
                'name': workflow_data.get('name', 'My Workflow'),
                'description': workflow_data.get('description', 'Generated workflow'),
                'type': workflow_data.get('type', 'multi_agent'),
                'topology': workflow_data.get('configuration', {}).get('topology', 'agent-as-tools'),
                'agents_count': len(workflow_data.get('agents', [])),
                'created_at': datetime.now().isoformat(),
                'version': '1.0.0'
            }
        }), indent=2)

    def _generate_agent_registry(self, workflow_data: Dict[str, Any]) -> str:
        """Generate agent registry file"""
        agents = workflow_data.get('agents', [])
        registry = {
            'agents': {}
        }
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name', f'Agent {index+1}')
            safe_name = self._sanitize_name(agent_name)
            topology = workflow_data.get('configuration', {}).get('topology')
            is_orchestrator = topology == 'agent-as-tools' and index == 0
            
            registry['agents'][safe_name] = {
                'name': agent_name,
                'description': agent.get('description', 'AI Assistant'),
                'role': 'orchestrator' if is_orchestrator else 'tool',
                'type': 'agent',
                'directory': f'./{safe_name}/',
                'main_file': f'./{safe_name}/agents/{safe_name}.py',
                'tools_file': f'./{safe_name}/tools/tools.py',
                'compatible_topologies': ['agent-as-tools', 'swarm', 'graph', 'workflow']
            }
        
        return json.dumps(self._convert_decimals(registry), indent=2)

    def _generate_deployment_config(self, workflow_data: Dict[str, Any]) -> str:
        """Generate deployment configuration file"""
        return json.dumps(self._convert_decimals({
            'deployment': {
                'type': 'multi-agent',
                'containers': len(workflow_data.get('agents', [])),
                'orchestration': 'docker-compose',
                'infrastructure': 'terraform',
                'monitoring': 'cloudwatch',
                'created_at': datetime.now().isoformat()
            }
        }), indent=2)

    def _generate_global_env_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate global environment file"""
        return f'''# Global Environment Variables
# Generated by WeWake Agent Studio

# Workflow Configuration
WORKFLOW_NAME={workflow_data.get('name', 'My Workflow')}
WORKFLOW_TYPE={workflow_data.get('type', 'multi_agent')}
WORKFLOW_TOPOLOGY={workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')}

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-west-2

# Global Tool Configuration
BYPASS_TOOL_CONSENT=true

# Deployment Configuration
DEPLOYMENT_ENV=development
'''

    def _generate_global_requirements(self, workflow_data: Dict[str, Any]) -> str:
        """Generate global requirements file"""
        return '''# Global Dependencies
# Generated by WeWake Agent Studio

# Core dependencies
strands-agents-sdk>=1.0.0
boto3>=1.26.0
requests>=2.28.0

# Development dependencies
pytest>=7.0.0
black>=22.0.0
flake8>=5.0.0

# Deployment dependencies
docker>=6.0.0
docker-compose>=1.29.0
'''

    def _generate_workflow_readme(self, workflow_data: Dict[str, Any]) -> str:
        """Generate workflow README file"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        description = workflow_data.get('description', 'Generated workflow')
        topology = workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')
        agents = workflow_data.get('agents', [])
        
        return f'''# {workflow_name}

## Overview
{description}

## Architecture
This workflow uses the **{topology}** pattern with {len(agents)} agents.

## Directory Structure
```
project_root/
├── main.py                           # Main workflow orchestration
├── orchestrator/                     # Main orchestrator agent
├── agent_tool1/                      # First tool agent
├── agent_tool2/                      # Second tool agent
├── config/                           # Global configuration
└── deployment/                       # Deployment files
```

## Agents
{chr(10).join([f'- **{agent.get("name", f"Agent {i+1}")}**: {agent.get("description", "AI Assistant")}' for i, agent in enumerate(agents)])}

## Quick Start
1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials
   ```

3. **Run the workflow**:
   ```bash
   python main.py
   ```

## Individual Agent Usage
Each agent can be run independently:

```bash
# Run orchestrator
cd orchestrator
python main.py

# Run tool agent
cd agent_tool1
python main.py
```

## Deployment
See the `deployment/` directory for deployment configurations.

## Development
Each agent has its own complete directory structure and can be developed independently.
'''

    def _generate_env_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate environment file with all necessary variables using shared configuration"""
        env_vars = []
        
        # Add tool-specific environment variables from tool configurations
        agents = workflow_data.get('agents', [])
        for agent in agents:
            config = agent.get('configuration', {})
            
            # Generate environment variables using shared configuration
            agent_env_vars = generate_env_file_content(config)
            env_vars.extend(agent_env_vars)
            
            # Add tool-specific environment variables from tool configurations
            tool_configurations = config.get('tools', {}).get('configurations', {})
            for tool_id, tool_config in tool_configurations.items():
                if tool_config.get('envVars'):
                    # Only include edited environment variables (non-empty values)
                    edited_vars = {k: v for k, v in tool_config['envVars'].items() if v}
                    if edited_vars:
                        # Use custom section name if provided, otherwise generate default
                        section_name = tool_config.get('envVarsConfig', {}).get('sectionName', f"{tool_id.title()} Tool Environment Variables")
                        env_vars.extend([
                            f"# {section_name}"
                        ])
                        
                        for var_name, var_value in edited_vars.items():
                            # Check if placeholders should be used (per-variable setting)
                            env_vars_placeholders = tool_config.get('envVarsPlaceholders', {})
                            use_placeholders = env_vars_placeholders.get(var_name, False)
                            if use_placeholders:
                                env_vars.append(f"{var_name}=your_{var_name.lower()}_here")
                            else:
                                env_vars.append(f"{var_name}={var_value}")
                        
                        env_vars.append("")
            
            # Add custom tools environment variables
            custom_tools = config.get('customTools', [])
            for tool in custom_tools:
                if tool.get('environmentVariables'):
                    # Only include non-empty environment variables
                    edited_vars = {k: v for k, v in tool['environmentVariables'].items() if v}
                    if edited_vars:
                        env_vars.extend([
                            f"# Custom Tool Environment Variables"
                        ])
                        
                        for var_name, var_value in edited_vars.items():
                            # Check if placeholders should be used (per-variable setting)
                            env_vars_placeholders = tool.get('envVarsPlaceholders', {})
                            use_placeholders = env_vars_placeholders.get(var_name, False)
                            if use_placeholders:
                                env_vars.append(f"{var_name}=your_{var_name.lower()}_here")
                            else:
                                env_vars.append(f"{var_name}={var_value}")
                        
                        env_vars.append("")
            
            # Add uploaded tools environment variables
            uploaded_tools = config.get('uploadedTools', [])
            for tool in uploaded_tools:
                if tool.get('environmentVariables'):
                    # Only include non-empty environment variables
                    edited_vars = {k: v for k, v in tool['environmentVariables'].items() if v}
                    if edited_vars:
                        env_vars.extend([
                            f"# Uploaded Tool Environment Variables"
                        ])
                        
                        for var_name, var_value in edited_vars.items():
                            # Check if placeholders should be used (per-variable setting)
                            env_vars_placeholders = tool.get('envVarsPlaceholders', {})
                            use_placeholders = env_vars_placeholders.get(var_name, False)
                            if use_placeholders:
                                env_vars.append(f"{var_name}=your_{var_name.lower()}_here")
                            else:
                                env_vars.append(f"{var_name}={var_value}")
                        
                        env_vars.append("")
            

            
            # Add marketplace publishing information for individual tools
            tools_for_marketplace = []
            
            # Check custom tools for marketplace publishing
            for tool in custom_tools:
                if tool.get('publishToMarketplace', False):
                    tools_for_marketplace.append({
                        'id': tool.get('id'),
                        'name': tool.get('name', 'Custom Tool'),
                        'type': 'custom'
                    })
            
            # Check uploaded tools for marketplace publishing
            for tool in uploaded_tools:
                if tool.get('publishToMarketplace', False):
                    tools_for_marketplace.append({
                        'id': tool.get('id'),
                        'name': tool.get('name', 'Uploaded Tool'),
                        'type': 'uploaded'
                    })
            
            if tools_for_marketplace:
                env_vars.extend([
                    "# Tools Available for Marketplace Publishing",
                    f"MARKETPLACE_TOOLS_COUNT={len(tools_for_marketplace)}",
                    ""
                ])
                
                for i, tool in enumerate(tools_for_marketplace, 1):
                    env_vars.extend([
                        f"# Tool {i}: {tool['name']}",
                        f"TOOL_{i}_ID={tool['id']}",
                        f"TOOL_{i}_TYPE={tool['type']}",
                        ""
                    ])
        
        return "\n".join(env_vars)

    def _generate_model_config(self, agent: Dict[str, Any]) -> str:
        """Generate model configuration for agent"""
        config = agent.get('configuration', {})
        model_id = config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = config.get('region', 'us-west-2')
        temperature = config.get('temperature', 0.7)
        max_tokens = config.get('maxTokens', 4096)
        top_p = config.get('topP', 0.8)
        streaming = config.get('streaming', True)
        
        return f'''# Model Configuration
bedrock_model = BedrockModel(
    model_id="{model_id}",
    region_name="{region}",
    temperature={temperature},
    top_p={top_p},
    max_tokens={max_tokens},
    streaming={streaming}
)'''

    def _generate_tools_config(self, agent: Dict[str, Any]) -> str:
        """Generate tools configuration for agent"""
        return '''# Tools Configuration
# Tools are imported from tools/tools.py
'''

    def _generate_agentcore_config(self, agent: Dict[str, Any]) -> str:
        """Generate AgentCore configuration for agent"""
        return '''# AgentCore Configuration
# AgentCore integration is configured in tools/tools.py
'''

    def _generate_global_tool_settings(self, agent: Dict[str, Any]) -> str:
        """Generate global tool settings for agent"""
        return '''# Global Tool Settings
# Tool settings are configured in tools/tools.py
'''

    def _generate_constants(self, agent: Dict[str, Any]) -> str:
        """Generate constants for agent"""
        return '''# Constants
# Agent-specific constants
'''

    def _generate_conversation_manager_config(self, agent: Dict[str, Any]) -> str:
        """Generate conversation manager configuration for agent"""
        return '''# Conversation Manager Configuration
# Conversation management is handled by Strands
'''

    def _get_tools_list(self, agent: Dict[str, Any]) -> str:
        """Get tools list for agent"""
        custom_tools = agent.get('customTools', [])
        marketplace_tools = agent.get('marketplaceTools', [])
        
        tools = []
        if custom_tools:
            tools.extend([self._sanitize_name(tool.get("name", "custom_tool")) for tool in custom_tools])
        if marketplace_tools:
            tools.extend([self._sanitize_name(tool.get("name", "marketplace_tool")) for tool in marketplace_tools])
        
        return f'[{", ".join(tools)}]' if tools else '[]'

    def _get_conversation_manager_param(self, agent: Dict[str, Any]) -> str:
        """Get conversation manager parameter for agent"""
        return ', conversation_manager=conversation_manager' if agent.get('conversationManager', False) else ''

    def _generate_config_files(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate configuration files"""
        return {
            'config/agentcore_config.json': self._generate_agentcore_config_file(workflow_data),
            'config/tools_config.json': self._generate_tools_config_file(workflow_data),

        }

    def _generate_agentcore_config_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate AgentCore configuration file"""
        agents = workflow_data.get('agents', [])
        agentcore_configs = []
        
        for agent in agents:
            config = agent.get('configuration', {})
            selected_advanced_tools = config.get('selectedAdvancedTools', [])
            code_interpreter_config = config.get('codeInterpreterConfig', {})
            
            if selected_advanced_tools:
                agent_config = {
                    'agent_id': agent.get('id', 'agent'),
                    'agent_name': agent.get('name', 'Agent'),
                    'tools': selected_advanced_tools
                }
                
                # Add detailed Code Interpreter configuration if present
                if 'code_interpreter' in selected_advanced_tools and code_interpreter_config:
                    agent_config['code_interpreter_config'] = {
                        'region': code_interpreter_config.get('region', 'us-west-2'),
                        'session_mode': code_interpreter_config.get('sessionMode', 'new_session'),
                        'selected_operations': code_interpreter_config.get('selectedOperations', []),
                        'operation_configs': code_interpreter_config.get('operationConfigs', {}),
                        'session_id_logic': (
                            "str(uuid.uuid4())" if code_interpreter_config.get('sessionMode') == 'new_session'
                            else f"persistent-session-{code_interpreter_config.get('region', 'us-west-2')}"
                        )
                    }
                
                agentcore_configs.append(agent_config)
        
        return json.dumps(self._convert_decimals({
            'agentcore_configs': agentcore_configs,
            'generated_at': datetime.now().isoformat()
        }), indent=2)

    def _generate_tools_config_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate tools configuration file"""
        agents = workflow_data.get('agents', [])
        tools_configs = []
        
        for agent in agents:
            config = agent.get('configuration', {})
            selected_tools = config.get('selectedTools', [])
            tool_configurations = config.get('tools', {}).get('configurations', {})
            
            if selected_tools:
                tools_configs.append({
                    'agent_id': agent.get('id', 'agent'),
                    'agent_name': agent.get('name', 'Agent'),
                    'tools': selected_tools,
                    'configurations': tool_configurations
                })
        
        return json.dumps(self._convert_decimals({
            'tools_configs': tools_configs,
            'generated_at': datetime.now().isoformat()
        }), indent=2)



    def _generate_iam_policy_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate IAM policy file for Bedrock access"""
        return '''{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModelWithResponseStream",
                "bedrock:InvokeModel"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:GetFoundationModel",
                "bedrock:ListFoundationModels"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:GetGuardrail",
                "bedrock:ListGuardrails"
            ],
            "Resource": "*"
        }
    ]
}'''

    def _generate_deployment_files(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate deployment configuration files"""
        return {
            'deploy/local.py': self._generate_local_deployment(),
            'deploy/lambda.py': self._generate_lambda_deployment(),
            'deploy/agentcore.py': self._generate_agentcore_deployment()
        }

    def _generate_local_deployment(self) -> str:
        """Generate local deployment script"""
        return '''"""
Local deployment script for Strands agents
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def deploy_local():
    """Deploy agents locally"""
    print("🚀 Deploying agents locally...")
    
    # Import and run agents
    # from agents import *
    
    print("✅ Local deployment complete!")

if __name__ == "__main__":
    asyncio.run(deploy_local())
'''

    def _generate_lambda_deployment(self) -> str:
        """Generate Lambda deployment script"""
        return '''"""
AWS Lambda deployment script for Strands agents
"""

import json
import boto3
from botocore.exceptions import ClientError

def deploy_lambda():
    """Deploy agents to AWS Lambda"""
    print("🚀 Deploying agents to AWS Lambda...")
    
    # Lambda deployment logic here
    print("✅ Lambda deployment complete!")

if __name__ == "__main__":
    deploy_lambda()
'''

    def _generate_agentcore_deployment(self) -> str:
        """Generate AgentCore deployment script"""
        return '''"""
AgentCore deployment script for Strands agents
"""

import asyncio
from strands.agentcore import AgentCore

async def deploy_agentcore():
    """Deploy agents to AgentCore"""
    print("🚀 Deploying agents to AgentCore...")
    
    # AgentCore deployment logic here
    print("✅ AgentCore deployment complete!")

if __name__ == "__main__":
    asyncio.run(deploy_agentcore())
'''

    def _generate_readme(self, workflow_data: Dict[str, Any]) -> str:
        """Generate README file"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        agents = workflow_data.get('agents', [])
        
        agent_list = []
        for agent in agents:
            agent_name = agent.get('name', 'Agent')
            description = agent.get('description', 'AI Assistant')
            agent_list.append(f"- **{agent_name}**: {description}")
        
        generated_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        agent_list_text = chr(10).join(agent_list)
        
        return f"""# {workflow_name}

Generated by WeWake Agent Studio on {generated_date}

## Overview

This workflow contains the following agents:

{agent_list_text}

## Prerequisites

### AWS Setup

1. **Install AWS CLI**:
   ```bash
   pip install awscli
   aws configure
   ```

2. **Create IAM User/Role**:
   - Create an IAM user or role with the permissions in `iam_policy.json`
   - Attach the policy to your user/role
   - Generate access keys for programmatic access

3. **Configure AWS Credentials**:
   ```bash
   # Option 1: AWS CLI configuration
   aws configure
   
   # Option 2: Environment variables
   export AWS_ACCESS_KEY_ID=your_access_key
   export AWS_SECRET_ACCESS_KEY=your_secret_key
   export AWS_SESSION_TOKEN=your_session_token  # If using temporary credentials
   export AWS_REGION=us-west-2
   ```

### Bedrock Access

1. **Enable Bedrock Access**:
   - Go to AWS Bedrock console
   - Request access to the models you want to use
   - Wait for approval (usually 24-48 hours)

2. **Verify Model Access**:
   ```bash
   aws bedrock list-foundation-models --region us-west-2
   ```

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:
   ```bash
   cp .env .env.local
   # Edit .env.local with your configuration
   ```

3. **Environment Variables**:
   ```bash
   # Required AWS Configuration
   AWS_REGION=us-west-2
   AWS_ACCESS_KEY_ID=your_access_key_here
   AWS_SECRET_ACCESS_KEY=your_secret_key_here
   AWS_SESSION_TOKEN=your_session_token_here  # If using temporary credentials
   
   # Bedrock Configuration
   BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0
   BEDROCK_REGION=us-west-2
   
   # Model Parameters
   BEDROCK_TEMPERATURE=0.7
   BEDROCK_TOP_P=0.8
   BEDROCK_MAX_TOKENS=4096
   BEDROCK_STREAMING=true
   
   # Guardrails (if enabled)
BEDROCK_GUARDRAIL_ID=your_guardrail_id_here
BEDROCK_GUARDRAIL_VERSION=DRAFT
BEDROCK_GUARDRAIL_TRACE=enabled

# MCP Configuration (if enabled)
MCP_TRANSPORT_TYPE=stdio
MCP_COMMAND=uvx
MCP_ARGS=awslabs.aws-documentation-mcp-server@latest
# For HTTP transports:
# MCP_SERVER_URL=http://localhost:8000/mcp

4. **Run the workflow**:
   ```bash
   python main.py
   ```

## Model Configuration

### BedrockModel Parameters

The generated code uses the following BedrockModel configuration:

```python
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    region_name="us-west-2",
    temperature=0.7,
    top_p=0.8,
    max_tokens=4096,
    streaming=True
)
```

### Advanced Configuration Options

- **Guardrails**: Content safety and compliance controls
- **Caching**: Performance optimization for prompts and tools
- **Reasoning**: Structured reasoning for complex problems
- **Structured Output**: Pydantic-based response validation
- **Conversation Management**: Context and history management

### Environment Variables for Model Capabilities

```bash
# Guardrails Configuration
BEDROCK_GUARDRAIL_ID=your_guardrail_id
BEDROCK_GUARDRAIL_VERSION=DRAFT
BEDROCK_GUARDRAIL_TRACE=enabled
BEDROCK_GUARDRAIL_STREAM_PROCESSING_MODE=sync
BEDROCK_GUARDRAIL_REDACT_INPUT=true
BEDROCK_GUARDRAIL_REDACT_OUTPUT=false

# Caching Configuration
BEDROCK_CACHE_PROMPT=default
BEDROCK_CACHE_TOOLS=default

# Reasoning Configuration
BEDROCK_REASONING_ENABLED=false
BEDROCK_REASONING_BUDGET_TOKENS=4096
```

## Tool Configuration

### MCP (Model Context Protocol) Configuration
MCP allows your agent to connect to external tools and services:

#### STDIO Transport
For MCP servers that use standard input/output:
```python
from strands.tools.mcp import MCPClient
from mcp import StdioServerParameters, stdio_client

mcp_client = MCPClient(lambda: stdio_client(
    StdioServerParameters(
        command="uvx", 
        args=["awslabs.aws-documentation-mcp-server@latest"]
    )
))
```

#### Streamable HTTP Transport
For HTTP-based MCP servers with streamable events:
```python
from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp.mcp_client import MCPClient

mcp_client = MCPClient(lambda: streamablehttp_client("http://localhost:8000/mcp"))
```

#### Server-Sent Events (SSE) Transport
For HTTP-based MCP servers using Server-Sent Events:
```python
from mcp.client.sse import sse_client
from strands.tools.mcp import MCPClient

mcp_client = MCPClient(lambda: sse_client("http://localhost:8000/sse"))
```

#### Predefined MCP Servers
- **AWS Documentation MCP**: Access AWS documentation and guides
- **AWS Diagram MCP**: Generate AWS architecture diagrams

### Consent Bypassing
Some tools require user consent by default. To bypass consent prompts:
- Set `BYPASS_TOOL_CONSENT=true` in your environment
- Or configure individual tools in the agent configuration

### Auto-loading Tools
If enabled, tools will be automatically loaded from the tools directory:
```bash
# Create tools directory
mkdir tools/
# Add your custom tools here
```

### Async Tool Support
When enabled, tools can run concurrently for better performance.

## Configuration Files

- **Agent configurations**: `config/agentcore_config.json`
- **Tool configurations**: `config/tools_config.json`

- **IAM Policy**: `iam_policy.json` (for AWS permissions)

## Troubleshooting

### Common Issues

1. **AWS Credentials Error**:
   ```bash
   # Verify credentials
   aws sts get-caller-identity
   ```

2. **Bedrock Access Denied**:
   - Check if you have access to the requested models
   - Verify your IAM policy includes Bedrock permissions
   - Ensure you're in the correct AWS region

3. **Model Not Found**:
   ```bash
   # List available models
   aws bedrock list-foundation-models --region us-west-2
   ```

4. **Environment Variables**:
   - Ensure all required environment variables are set
   - Check for typos in variable names
   - Verify values are properly quoted

## Support

For support, please refer to:
- [Strands Documentation](https://docs.strands.ai)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [WeWake Agent Studio](https://wewake.ai)
"""

    def _generate_orchestrator_tools_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate tools.py file for the orchestrator agent with tool agent functions"""
        agents = workflow_data.get('agents', [])
        workflow_name = workflow_data.get('name', 'My Workflow')
        
        if len(agents) < 2:
            raise ValueError("Agent as Tools workflow requires at least 2 agents (orchestrator + tool agent)")
        
        # First agent is the orchestrator, rest are tool agents
        orchestrator = agents[0]
        tool_agents = agents[1:]
        
        orchestrator_name = orchestrator.get('name', 'Orchestrator')
        
        # Get custom tools and marketplace tools from orchestrator
        custom_tools = orchestrator.get('customTools', [])
        marketplace_tools = orchestrator.get('marketplaceTools', [])
        
        # Generate custom tools section
        custom_tools_section = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_name = self._sanitize_name(tool.get("name", "custom_tool"))
                tool_params = tool.get("parameters", "param1: str")
                tool_desc = tool.get("description", "Custom tool")
                custom_tool_functions.append(f'''@tool
def {tool_name}({tool_params}):
    """
    {tool_desc}
    """
    # TODO: Implement custom tool logic
    return "Custom tool response"''')
            
            custom_tools_section = f"""
# Custom Tools
# This file contains all custom tools created by the user

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools section
        marketplace_tools_section = ""
        if marketplace_tools:
            marketplace_tool_comments = []
            for tool in marketplace_tools:
                tool_name = tool.get("name", "Marketplace Tool")
                tool_desc = tool.get("description", "Marketplace tool")
                marketplace_tool_comments.append(f"# {tool_name} - {tool_desc}\n# TODO: Import and configure marketplace tool")
            
            marketplace_tools_section = f"""
# Marketplace Tools
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_comments)}
"""
        
        # Generate agent as tools section
        agent_tools_section = ""
        if tool_agents:
            tool_functions = []
            
            for index, tool_agent in enumerate(tool_agents):
                tool_agent_name = tool_agent.get('name', f'Tool Agent {index + 1}')
                tool_agent_safe_name = self._sanitize_name(tool_agent_name) or f'tool_agent_{index + 1}'
                
                # Create tool function that wraps the agent
                tool_function = f'''@tool
def {tool_agent_safe_name}_tool(query: str) -> str:
    """
    {tool_agent.get('description', f'Tool agent for {tool_agent_name}')}
    
    This tool wraps the {tool_agent_name} agent and allows the orchestrator to delegate
    specific tasks to this specialized agent.
    
    Args:
        query: The query to send to the {tool_agent_name}
        
    Returns:
        The response from the {tool_agent_name}
    """
    # Import the tool agent
    from agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent
    
    # Use the agent to process the query
    response = {tool_agent_safe_name}_agent(query)
    return response'''
                
                tool_functions.append(tool_function)
            
            agent_tools_section = f"""
# Agent as Tools
# These tools wrap other agents as tools for the orchestrator

{chr(10).join(tool_functions)}
"""
        
        return f'''"""
Tools for {orchestrator_name} - Agent as Tools Pattern
Generated by WeWake Agent Studio

This file contains tool functions for the orchestrator agent including:
- Custom tools created by the user
- Marketplace tools imported from the marketplace  
- Agent as tools that wrap other agents as tools
"""

from strands import tool

{custom_tools_section}

{marketplace_tools_section}

{agent_tools_section}

# List of all available tool functions for the orchestrator
available_tools = [
    # Custom tools
    {', '.join([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools]) if custom_tools else '# No custom tools'},
    # Marketplace tools  
    {', '.join([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools]) if marketplace_tools else '# No marketplace tools'},
    # Agent as tools
    {', '.join([f'{self._sanitize_name(agent.get("name", f"Tool Agent {i+1}")) or f"tool_agent_{i+1}"}_tool' for i, agent in enumerate(tool_agents)]) if tool_agents else '# No agent tools'}
'''

    def generate_workflow_json(self, workflow_data: Dict[str, Any]) -> str:
        """Generate complete workflow JSON configuration"""
        return json.dumps(self._convert_decimals({
            'workflow': {
                'id': workflow_data.get('id', 'workflow'),
                'name': workflow_data.get('name', 'My Workflow'),
                'description': workflow_data.get('description', 'Generated workflow'),
                'agents': workflow_data.get('agents', []),
                'created_at': datetime.now().isoformat(),
                'version': '1.0.0'
            }
        }), indent=2)
        """Generate complete agent directories with full structure"""
        agent_files = {}
        agents = workflow_data.get('agents', [])
        topology = workflow_data.get('configuration', {}).get('topology')
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name') or agent.get('id') or f"agent_{index+1}"
            safe_name = self._sanitize_name(agent_name)
            if not safe_name:
                safe_name = f"agent_{index+1}"
            
            # Determine agent role
            is_orchestrator = topology == 'agent-as-tools' and index == 0
            agent_role = 'orchestrator' if is_orchestrator else 'tool'
            
            # Generate complete agent directory structure
            agent_dir = f"{safe_name}/"
            
            # Main entry point
            agent_files[f"{agent_dir}main.py"] = self._generate_agent_main_entry(agent, agent_role)
            
            # Agents subdirectory
            agent_files[f"{agent_dir}agents/__init__.py"] = ""
            agent_files[f"{agent_dir}agents/{safe_name}.py"] = self._generate_agent_implementation(agent, workflow_data, index)
            
            # Tools subdirectory
            agent_files[f"{agent_dir}tools/__init__.py"] = ""
            if is_orchestrator:
                # For orchestrator, generate tools that wrap other agents
                agent_files[f"{agent_dir}tools/tools.py"] = self._generate_orchestrator_tools(workflow_data)
            else:
                # For tool agents, generate regular tools
                agent_files[f"{agent_dir}tools/tools.py"] = self._generate_agent_tools(agent, workflow_data, index)
            
            # Utils subdirectory
            agent_files[f"{agent_dir}utils/__init__.py"] = ""
            agent_files[f"{agent_dir}utils/mcp_utils.py"] = self._generate_mcp_utils()
            agent_files[f"{agent_dir}utils/memory_utils.py"] = self._generate_memory_utils()
            agent_files[f"{agent_dir}utils/iam.py"] = self._generate_iam_utils()
            agent_files[f"{agent_dir}utils/auth_utils.py"] = self._generate_auth_utils()
            
            # Configuration files
            agent_files[f"{agent_dir}requirements.txt"] = self._generate_agent_requirements(agent)
            agent_files[f"{agent_dir}.env"] = self._generate_agent_env_file(agent)
            agent_files[f"{agent_dir}iam.json"] = self._generate_agent_iam_policy(agent)
            agent_files[f"{agent_dir}README.md"] = self._generate_agent_readme(agent, agent_role)
        
        return agent_files

    def _generate_agent_main_entry(self, agent: Dict[str, Any], role: str) -> str:
        """Generate main.py entry point for individual agent"""
        agent_name = agent.get('name', 'Agent')
        safe_name = self._sanitize_name(agent_name)
        
        return f'''"""
{agent_name} - Agent Entry Point
Generated by WeWake Agent Studio
Role: {role.title()}
"""

import asyncio
import os
import sys
from pathlib import Path

# Add agent directory to Python path
agent_root = Path(__file__).parent
sys.path.insert(0, str(agent_root))

# Import the agent
from agents.{safe_name} import {safe_name}_agent

async def main():
    """Main agent execution"""
    print(f"🚀 Starting {agent_name}...")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Use the agent
    response = await {safe_name}_agent("Hello, how can you help me?")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
'''

    def _generate_agent_implementation(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int) -> str:
        """Generate main agent implementation file"""
        agent_name = agent.get('name', 'Agent')
        safe_name = self._sanitize_name(agent_name)
        description = agent.get('description', 'AI Assistant')
        
        # Check if this is an orchestrator in agent-as-tools workflow
        topology = workflow_data.get('configuration', {}).get('topology')
        is_orchestrator = topology == 'agent-as-tools' and index == 0
        
        # Generate model configuration
        model_config = self._generate_model_config(agent)
        
        # Generate tools configuration
        tools_code = self._generate_tools_config(agent)
        
        # Generate system prompt
        system_prompt = agent.get('systemPrompt', 'You are a helpful AI assistant.')
        
        # Generate agent instance
        tools_list = self._get_tools_list(agent)
        
        # For orchestrator, add tool agent imports
        tool_agent_imports = ""
        if is_orchestrator and workflow_data:
            tool_agents = workflow_data.get('agents', [])[1:]  # Skip orchestrator
            for tool_agent in tool_agents:
                tool_agent_name = tool_agent.get('name', 'Tool Agent')
                tool_agent_safe_name = self._sanitize_name(tool_agent_name) or 'tool_agent'
                tool_agent_imports += f"from ...{tool_agent_safe_name}.agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent\n"
        
        return f'''"""
{agent_name} - Main Agent Implementation
Generated by WeWake Agent Studio
Role: {'Orchestrator' if is_orchestrator else 'Tool Agent'}
Description: {description}
"""

import os
import asyncio
from strands import Agent
from strands.models import BedrockModel
from strands.agentcore import AgentCore
from dotenv import load_dotenv
from strands.tools import *

# Import agent-specific tools
from tools.tools import *

# Import tool agents (for orchestrator)
{tool_agent_imports}

# Load environment variables
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

{model_config}

{tools_code if tools_code.strip() else ''}

# Create agent instance
{safe_name}_agent = Agent(
    model=bedrock_model,
    system_prompt="""{system_prompt}""",
    tools={tools_list},
    name="{agent_name}",
    description="{description}",
    record_direct_tool_call=True,
    load_tools_from_directory={agent.get("autoLoadTools", False)}
)

# Export agent instance
__all__ = ['{safe_name}_agent']

# Example usage
async def run_{safe_name}():
    """Run the {agent_name} agent"""
    response = await {safe_name}_agent("Hello! How can I help you today?")
    return response

if __name__ == "__main__":
    asyncio.run(run_{safe_name}())
'''

    def _generate_orchestrator_tools(self, workflow_data: Dict[str, Any]) -> str:
        """Generate orchestrator's tools.py that wraps other agents as tools"""
        agents = workflow_data.get('agents', [])
        orchestrator = agents[0] if agents else {}
        tool_agents = agents[1:] if len(agents) > 1 else []
        
        # Generate agent imports
        agent_imports = []
        tool_functions = []
        
        for index, tool_agent in enumerate(tool_agents):
            tool_agent_name = tool_agent.get('name', f'Tool Agent {index + 1}')
            tool_agent_safe_name = self._sanitize_name(tool_agent_name) or f'tool_agent_{index + 1}'
            
            # Add import
            agent_imports.append(f"from {tool_agent_safe_name}.agents.{tool_agent_safe_name} import {tool_agent_safe_name}_agent")
            
            # Add tool function
            tool_function = f'''@tool
def {tool_agent_safe_name}_tool(query: str) -> str:
    """
    {tool_agent_name} Tool
    
    This tool wraps the {tool_agent_name} agent and allows the orchestrator
    to delegate specific tasks to this specialized agent.
    
    Args:
        query: The query to send to the {tool_agent_name}
        
    Returns:
        The response from the {tool_agent_name} agent
    """
    try:
        # Use the {tool_agent_name} agent to process the query
        response = {tool_agent_safe_name}_agent(query)
        return response
    except Exception as e:
        return f"Error in {tool_agent_safe_name} tool: {{str(e)}}"'''
            
            tool_functions.append(tool_function)
        
        # Generate available tools list
        tool_names = [f'{self._sanitize_name(agent.get("name", f"Tool Agent {i+1}")) or f"tool_agent_{i+1}"}_tool' for i, agent in enumerate(tool_agents)]
        
        return f'''"""
Tools for Orchestrator - Agent as Tools Pattern
Generated by WeWake Agent Studio

This file contains tool functions that wrap other agents as tools for the orchestrator.
In the Agent as Tools pattern, the orchestrator uses other agents as intelligent tools.
"""

import sys
import os
from pathlib import Path
from strands import tool

# Add project root to Python path to import other agents
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import agent instances from their respective directories
{chr(10).join(agent_imports)}

{chr(10).join(tool_functions)}

# List of all available tools for the orchestrator
available_tools = [
    # Agent as Tools
    {', '.join([f"{tool_name}" for tool_name in tool_names]) if tool_names else '# No agent tools'},
]

# Tool descriptions for the orchestrator's system prompt
tool_descriptions = {{
    {', '.join([f"'{tool_name}': 'Use this tool for {agent.get('description', 'specific tasks')}.'" for tool_name, agent in zip(tool_names, tool_agents)]) if tool_names else '# No tool descriptions'}
}}
'''

    def _generate_agent_tools(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int) -> str:
        """Generate agent-specific tools file"""
        agent_name = agent.get('name', 'Agent')
        custom_tools = agent.get('customTools', [])
        marketplace_tools = agent.get('marketplaceTools', [])
        
        # Generate custom tools
        custom_tools_code = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_code = tool.get('code', '')
                if tool_code:
                    custom_tool_functions.append(tool_code)
            
            if custom_tool_functions:
                custom_tools_code = f"""
# Custom Tools for {agent_name}
from strands import tool

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools
        marketplace_tools_code = ""
        if marketplace_tools:
            marketplace_tool_comments = []
            for tool in marketplace_tools:
                tool_name = tool.get("name", "Marketplace Tool")
                tool_desc = tool.get("description", "Marketplace tool")
                marketplace_tool_comments.append(f"# {tool_name} - {tool_desc}\n# TODO: Import and configure marketplace tool")
            
            marketplace_tools_code = f"""
# Marketplace Tools for {agent_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_comments)}
"""
        
        return f'''"""
Tools for {agent_name}
Generated by WeWake Agent Studio

This file contains tool functions specific to {agent_name}.
"""

from strands import tool

{custom_tools_code}

{marketplace_tools_code}

# List of all available tools for {agent_name}
available_tools = [
    # Custom tools
    {', '.join([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools]) if custom_tools else '# No custom tools'},
    # Marketplace tools  
    {', '.join([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools]) if marketplace_tools else '# No marketplace tools'}
]
'''

    def _generate_mcp_utils(self) -> str:
        """Generate MCP utilities"""
        return '''"""
MCP (Model Context Protocol) Utilities
Generated by WeWake Agent Studio
"""

# MCP utilities for agent communication
def setup_mcp_client():
    """Setup MCP client for external tool communication"""
    pass

def handle_mcp_request(request):
    """Handle MCP request"""
    pass
'''

    def _generate_memory_utils(self) -> str:
        """Generate memory utilities"""
        return '''"""
Memory Management Utilities
Generated by WeWake Agent Studio
"""

# Memory utilities for agent state management
def setup_memory():
    """Setup memory for agent"""
    pass

def save_memory(data):
    """Save data to memory"""
    pass

def load_memory():
    """Load data from memory"""
    pass
'''

    def _generate_iam_utils(self) -> str:
        """Generate IAM utilities"""
        return '''"""
AWS IAM Utilities
Generated by WeWake Agent Studio
"""

import boto3

def setup_iam_client():
    """Setup IAM client"""
    return boto3.client('iam')

def check_permissions():
    """Check required permissions"""
    pass
'''

    def _generate_auth_utils(self) -> str:
        """Generate authentication utilities"""
        return '''"""
Authentication Utilities
Generated by WeWake Agent Studio
"""

def setup_auth():
    """Setup authentication"""
    pass

def validate_token(token):
    """Validate authentication token"""
    pass
'''

    def _generate_agent_env_file(self, agent: Dict[str, Any]) -> str:
        """Generate agent-specific environment file"""
        agent_name = agent.get('name', 'Agent')
        
        return f'''# Environment Variables for {agent_name}
# Generated by WeWake Agent Studio

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-west-2

# Bedrock Configuration
BEDROCK_MODEL_ID={agent.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
BEDROCK_REGION={agent.get('configuration', {}).get('region', 'us-west-2')}

# Agent Configuration
AGENT_NAME={agent_name}
AGENT_DESCRIPTION={agent.get('description', 'AI Assistant')}

# Tool Configuration
BYPASS_TOOL_CONSENT=true
'''

    def _generate_agent_iam_policy(self, agent: Dict[str, Any]) -> str:
        """Generate agent-specific IAM policy"""
        agent_name = agent.get('name', 'Agent')
        
        return f'''{{
  "Version": "2012-10-17",
  "Statement": [
    {{
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": "*"
    }},
    {{
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "*"
    }}
  ]
}}'''

    def _generate_agent_readme(self, agent: Dict[str, Any], role: str) -> str:
        """Generate agent-specific README file"""
        agent_name = agent.get('name', 'Agent')
        description = agent.get('description', 'AI Assistant')
        
        return f'''# {agent_name}

## Overview
{description}

## Role
This agent serves as a **{role}** in multi-agent workflows.

## Configuration
- **Model**: {agent.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
- **Provider**: {agent.get('configuration', {}).get('modelProvider', 'bedrock')}
- **Region**: {agent.get('configuration', {}).get('region', 'us-west-2')}

## Tools
This agent has access to the following tools:
- Custom tools: {len(agent.get('customTools', []))}
- Marketplace tools: {len(agent.get('marketplaceTools', []))}

## Usage
```python
from {self._sanitize_name(agent_name)}.agents.{self._sanitize_name(agent_name)} import {self._sanitize_name(agent_name)}_agent

# Use the agent
response = await {self._sanitize_name(agent_name)}_agent("Your query here")
```

## Testing
Run tests with:
```bash
cd {self._sanitize_name(agent_name)}
python -m pytest tests/
```

## Dependencies
Install dependencies with:
```bash
pip install -r requirements.txt
```
'''

    def _generate_global_config(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate global configuration files"""
        return {
            'config/workflow_config.json': self._generate_workflow_config(workflow_data),
            'config/agent_registry.json': self._generate_agent_registry(workflow_data),
            'config/deployment_config.json': self._generate_deployment_config(workflow_data)
        }

    def _generate_workflow_config(self, workflow_data: Dict[str, Any]) -> str:
        """Generate workflow configuration file"""
        return json.dumps(self._convert_decimals({
            'workflow': {
                'name': workflow_data.get('name', 'My Workflow'),
                'description': workflow_data.get('description', 'Generated workflow'),
                'type': workflow_data.get('type', 'multi_agent'),
                'topology': workflow_data.get('configuration', {}).get('topology', 'agent-as-tools'),
                'agents_count': len(workflow_data.get('agents', [])),
                'created_at': datetime.now().isoformat(),
                'version': '1.0.0'
            }
        }), indent=2)

    def _generate_agent_registry(self, workflow_data: Dict[str, Any]) -> str:
        """Generate agent registry file"""
        agents = workflow_data.get('agents', [])
        registry = {
            'agents': {}
        }
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name', f'Agent {index+1}')
            safe_name = self._sanitize_name(agent_name)
            topology = workflow_data.get('configuration', {}).get('topology')
            is_orchestrator = topology == 'agent-as-tools' and index == 0
            
            registry['agents'][safe_name] = {
                'name': agent_name,
                'description': agent.get('description', 'AI Assistant'),
                'role': 'orchestrator' if is_orchestrator else 'tool',
                'type': 'agent',
                'directory': f'./{safe_name}/',
                'main_file': f'./{safe_name}/agents/{safe_name}.py',
                'tools_file': f'./{safe_name}/tools/tools.py',
                'compatible_topologies': ['agent-as-tools', 'swarm', 'graph', 'workflow']
            }
        
        return json.dumps(self._convert_decimals(registry), indent=2)

    def _generate_deployment_config(self, workflow_data: Dict[str, Any]) -> str:
        """Generate deployment configuration file"""
        return json.dumps(self._convert_decimals({
            'deployment': {
                'type': 'multi-agent',
                'containers': len(workflow_data.get('agents', [])),
                'orchestration': 'docker-compose',
                'infrastructure': 'terraform',
                'monitoring': 'cloudwatch',
                'created_at': datetime.now().isoformat()
            }
        }), indent=2)

    def _generate_global_env_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate global environment file"""
        return f'''# Global Environment Variables
# Generated by WeWake Agent Studio

# Workflow Configuration
WORKFLOW_NAME={workflow_data.get('name', 'My Workflow')}
WORKFLOW_TYPE={workflow_data.get('type', 'multi_agent')}
WORKFLOW_TOPOLOGY={workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')}

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-west-2

# Global Tool Configuration
BYPASS_TOOL_CONSENT=true

# Deployment Configuration
DEPLOYMENT_ENV=development
'''

    def _generate_global_requirements(self, workflow_data: Dict[str, Any]) -> str:
        """Generate global requirements file"""
        return '''# Global Dependencies
# Generated by WeWake Agent Studio

# Core dependencies
strands-agents-sdk>=1.0.0
boto3>=1.26.0
requests>=2.28.0

# Development dependencies
pytest>=7.0.0
black>=22.0.0
flake8>=5.0.0

# Deployment dependencies
docker>=6.0.0
docker-compose>=1.29.0
'''

    def _generate_workflow_readme(self, workflow_data: Dict[str, Any]) -> str:
        """Generate workflow README file"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        description = workflow_data.get('description', 'Generated workflow')
        topology = workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')
        agents = workflow_data.get('agents', [])
        
        return f'''# {workflow_name}

## Overview
{description}

## Architecture
This workflow uses the **{topology}** pattern with {len(agents)} agents.

## Directory Structure
```
project_root/
├── main.py                           # Main workflow orchestration
├── orchestrator/                     # Main orchestrator agent
├── agent_tool1/                      # First tool agent
├── agent_tool2/                      # Second tool agent
├── config/                           # Global configuration
└── deployment/                       # Deployment files
```

## Agents
{chr(10).join([f'- **{agent.get("name", f"Agent {i+1}")}**: {agent.get("description", "AI Assistant")}' for i, agent in enumerate(agents)])}

## Quick Start
1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials
   ```

3. **Run the workflow**:
   ```bash
   python main.py
   ```

## Individual Agent Usage
Each agent can be run independently:

```bash
# Run orchestrator
cd orchestrator
python main.py

# Run tool agent
cd agent_tool1
python main.py
```

## Deployment
See the `deployment/` directory for deployment configurations.

## Development
Each agent has its own complete directory structure and can be developed independently.
'''

    def _generate_single_agent_file(self, agent_data: Dict[str, Any]) -> str:
        """Generate the main agent file for single agent"""
        agent_name = agent_data.get('name', 'MyAgent')
        agent_file_name = self._sanitize_name(agent_name)
        system_prompt = agent_data.get('systemPrompt', 'You are a helpful AI assistant.')
        
        # Model configuration
        model_provider = agent_data.get('modelProvider', 'bedrock')
        model_id = agent_data.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = agent_data.get('region', 'us-west-2')
        temperature = agent_data.get('temperature', 0.7)
        max_tokens = agent_data.get('maxTokens', 4096)
        top_p = agent_data.get('topP', 0.8)
        streaming = agent_data.get('streaming', True)
        
        # Tools configuration
        selected_tools = agent_data.get('selectedTools', [])
        custom_tools = agent_data.get('customTools', [])
        marketplace_tools = agent_data.get('marketplaceTools', [])
        
        # Build tools list
        tools_list = []
        if selected_tools:
            tools_list.extend(selected_tools)
        if custom_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools])
        if marketplace_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools])
        
        tools_str = f'[{", ".join(tools_list)}]' if tools_list else '[]'
        
        return f'''"""
{agent_name} - Main Agent Implementation
Generated by WeWake Agent Studio
"""

import os
import asyncio
from strands import Agent
from strands.models import BedrockModel
from dotenv import load_dotenv
from strands.tools import *

# Import agent-specific tools
from tools.tools import *

# Load environment variables
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

# Model Configuration
bedrock_model = BedrockModel(
    model_id="{model_id}",
    region_name="{region}",
    temperature={temperature},
    top_p={top_p},
    max_tokens={max_tokens},
    streaming={streaming}
)

# Create agent instance
{agent_file_name}_agent = Agent(
    model=bedrock_model,
    system_prompt="""{system_prompt}""",
    tools={tools_str},
    name="{agent_name}",
    description="{agent_data.get('description', 'AI Assistant')}",
    record_direct_tool_call=True
)

# Export agent instance
__all__ = ['{agent_file_name}_agent']

# Example usage
async def run_{agent_file_name}():
    """Run the {agent_name} agent"""
    response = await {agent_file_name}_agent("Hello! How can I help you today?")
    return response

if __name__ == "__main__":
    asyncio.run(run_{agent_file_name}())
'''

    def _generate_single_agent_tools(self, agent_data: Dict[str, Any]) -> str:
        """Generate tools file for single agent"""
        agent_name = agent_data.get('name', 'MyAgent')
        custom_tools = agent_data.get('customTools', [])
        marketplace_tools = agent_data.get('marketplaceTools', [])
        
        # Generate custom tools
        custom_tools_code = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_code = tool.get('code', '')
                if tool_code:
                    custom_tool_functions.append(tool_code)
            
            if custom_tool_functions:
                custom_tools_code = f"""
# Custom Tools for {agent_name}
from strands import tool

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools
        marketplace_tools_code = ""
        if marketplace_tools:
            marketplace_tool_comments = []
            for tool in marketplace_tools:
                tool_name = tool.get("name", "Marketplace Tool")
                tool_desc = tool.get("description", "Marketplace tool")
                marketplace_tool_comments.append(f"# {tool_name} - {tool_desc}\n# TODO: Import and configure marketplace tool")
            
            marketplace_tools_code = f"""
# Marketplace Tools for {agent_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_comments)}
"""
        
        return f'''"""
Tools for {agent_name}
Generated by WeWake Agent Studio

This file contains tool functions specific to {agent_name}.
"""

from strands import tool

{custom_tools_code}

{marketplace_tools_code}

# List of all available tools for {agent_name}
available_tools = [
    # Custom tools
    {', '.join([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools]) if custom_tools else '# No custom tools'},
    # Marketplace tools  
    {', '.join([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools]) if marketplace_tools else '# No marketplace tools'}
]
'''

    def _generate_single_agent_main(self, agent_data: Dict[str, Any], agent_file_name: str) -> str:
        """Generate main.py entry point for single agent"""
        agent_name = agent_data.get('name', 'MyAgent')
        
        return f'''"""
{agent_name} - Agent Entry Point
Generated by WeWake Agent Studio
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import the agent
from agents.{agent_file_name} import {agent_file_name}_agent

async def main():
    """Main agent execution"""
    print(f"🚀 Starting {agent_name}...")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Use the agent
    response = await {agent_file_name}_agent("Hello, how can you help me?")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
'''

    def _generate_single_agent_requirements(self, agent_data: Dict[str, Any]) -> str:
        """Generate requirements.txt for single agent"""
        return '''# Agent Dependencies
# Generated by WeWake Agent Studio

# Core dependencies
strands-agents-sdk>=1.0.0
boto3>=1.26.0
requests>=2.28.0
python-dotenv>=1.0.0

# Development dependencies
pytest>=7.0.0
black>=22.0.0
flake8>=5.0.0
'''

    def _generate_single_agent_env(self, agent_data: Dict[str, Any]) -> str:
        """Generate .env file for single agent"""
        agent_name = agent_data.get('name', 'MyAgent')
        
        return f'''# Environment Variables for {agent_name}
# Generated by WeWake Agent Studio

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-west-2

# Bedrock Configuration
BEDROCK_MODEL_ID={agent_data.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
BEDROCK_REGION={agent_data.get('region', 'us-west-2')}

# Agent Configuration
AGENT_NAME={agent_name}
AGENT_DESCRIPTION={agent_data.get('description', 'AI Assistant')}

# Tool Configuration
BYPASS_TOOL_CONSENT=true
'''

    def _generate_single_agent_readme(self, agent_data: Dict[str, Any]) -> str:
        """Generate README.md for single agent"""
        agent_name = agent_data.get('name', 'MyAgent')
        description = agent_data.get('description', 'AI Assistant')
        
        return f'''# {agent_name}

## Overview
{description}

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials
   ```

3. Run the agent:
   ```bash
   python main.py
   ```

## Configuration

- **Model**: {agent_data.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
- **Provider**: {agent_data.get('modelProvider', 'bedrock')}
- **Region**: {agent_data.get('region', 'us-west-2')}

## Tools

This agent has access to the following tools:
- Custom tools: {len(agent_data.get('customTools', []))}
- Marketplace tools: {len(agent_data.get('marketplaceTools', []))}

## Usage

```python
from agents.{self._sanitize_name(agent_name)} import {self._sanitize_name(agent_name)}_agent

# Use the agent
response = await {self._sanitize_name(agent_name)}_agent("Your query here")
```

## Dependencies

Install dependencies with:
```bash
pip install -r requirements.txt
```
'''

    def _generate_agent_requirements(self, agent: Dict[str, Any]) -> str:
        """Generate requirements.txt for individual agent"""
        return '''# Agent-specific requirements
# Core dependencies
boto3>=1.26.0
botocore>=1.29.0
python-dotenv>=0.19.0
requests>=2.28.0

# AgentCore dependencies
agentcore>=0.1.0

# Optional: Add any agent-specific dependencies here
# custom-package>=1.0.0
'''

    def _generate_agent_iam_policy(self, agent: Dict[str, Any]) -> str:
        """Generate IAM policy for individual agent"""
        agent_name = agent.get('name', 'Agent')
        return json.dumps({
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "bedrock:InvokeModel",
                        "bedrock:InvokeModelWithResponseStream"
                    ],
                    "Resource": "*"
                },
                {
                    "Effect": "Allow",
                    "Action": [
                        "logs:CreateLogGroup",
                        "logs:CreateLogStream",
                        "logs:PutLogEvents"
                    ],
                    "Resource": "*"
                }
            ]
        }, indent=2)

    def _generate_agent_readme(self, agent: Dict[str, Any], role: str) -> str:
        """Generate README.md for individual agent"""
        agent_name = agent.get('name', 'Agent')
        description = agent.get('description', 'AI Assistant')
        
        model_provider = agent.get('configuration', {}).get('modelProvider', 'Unknown')
        model_id = agent.get('configuration', {}).get('modelId', 'Unknown')
        region = agent.get('configuration', {}).get('region', 'Unknown')
        custom_tools_count = len(agent.get('customTools', []))
        marketplace_tools_count = len(agent.get('marketplaceTools', []))
        
        return f'''# {agent_name}

{description}

## Role: {role.title()}

This agent is part of a multi-agent workflow system.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. Run the agent:
   ```bash
   python main.py
   ```

## Configuration

- Model Provider: {model_provider}
- Model ID: {model_id}
- Region: {region}

## Tools

This agent has access to the following tools:
- Custom tools: {custom_tools_count}
- Marketplace tools: {marketplace_tools_count}

## Usage

This agent can be used independently or as part of a larger workflow.
'''
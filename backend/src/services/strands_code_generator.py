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
    TOOL_ENV_VARS,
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
                'agents/__init__.py': '',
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
        """Generate multi-agent workflow based on topology pattern"""
        try:
            agents = workflow_data.get("agents", [])
            workflow_name = workflow_data.get("name", "My Workflow")
            topology = workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')
            
            # Handle single agent workflows
            if len(agents) == 1:
                return self.generate_single_agent_code(agents[0])
            
            # Handle multi-agent workflows
            if topology == 'agent-as-tools':
                return self._generate_agent_as_tools_workflow(workflow_data)
            elif topology == 'swarm':
                return self._generate_swarm_workflow(workflow_data)
            else:
                # Default to agent-as-tools
                return self._generate_agent_as_tools_workflow(workflow_data)
                
        except Exception as e:
            raise Exception(f"Failed to generate workflow code: {str(e)}")

    def _generate_agent_as_tools_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Agent as Tools workflow according to specification"""
        agents = workflow_data.get("agents", [])
        workflow_name = workflow_data.get("name", "My Workflow")
        
        if len(agents) < 2:
            raise ValueError("Agent as Tools workflow requires at least 2 agents (orchestrator + tool agent)")
        
        # First agent is the orchestrator
        orchestrator = agents[0]
        tool_agents = agents[1:]
        
        # Generate project root files (main.py, requirements.txt, .env, README.md)
        project_files = {
            'main.py': self._generate_agent_as_tools_main(workflow_data),
            'requirements.txt': self._generate_global_requirements(workflow_data),
            '.env': self._generate_global_env_file(workflow_data),
            'README.md': self._generate_workflow_readme(workflow_data),
            'iam_policy.json': self._generate_iam_policy_file(workflow_data)
        }
        
        # Generate global configuration directories
        config_files = self._generate_global_config(workflow_data)
        for file_path, content in config_files.items():
            project_files[file_path] = content
        
        # Generate deployment directories
        deployment_files = self._generate_deployment_files(workflow_data)
        for file_path, content in deployment_files.items():
            project_files[file_path] = content
        
        # Generate orchestrator directory structure
        orchestrator_files = self._generate_orchestrator_directory(orchestrator, workflow_data)
        for file_path, content in orchestrator_files.items():
            project_files[f"orchestrator/{file_path}"] = content
        
        # Generate tool agent directories
        for index, agent in enumerate(tool_agents):
            agent_name = agent.get("name", f"Tool Agent {index + 1}")
            agent_safe_name = f"tool_agent_{index + 1}"  # Consistent naming
            
            # Generate complete agent structure for this tool agent
            agent_files = self._generate_agent_directory(agent, workflow_data, index + 1, 'tool')
            
            # Add agent prefix to all files
            for file_path, content in agent_files.items():
                project_files[f"{agent_safe_name}/{file_path}"] = content
        
        return project_files

    def _generate_orchestrator_directory(self, orchestrator: Dict[str, Any], workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate orchestrator directory structure"""
        orchestrator_name = orchestrator.get('name', 'Orchestrator')
        orchestrator_safe_name = self._sanitize_name(orchestrator_name)
        agent_file_name = f"{orchestrator_safe_name}_orchestrator"
        
        return {
            'main.py': self._generate_agent_main_entry(orchestrator, 'orchestrator', agent_file_name),
            'agents/__init__.py': '',
            f'agents/{agent_file_name}.py': self._generate_agent_implementation(orchestrator, workflow_data, 0, agent_file_name),
            'tools/__init__.py': '',
            'tools/tools.py': self._generate_orchestrator_tools(workflow_data),
            'utils/__init__.py': '',
            'utils/mcp_utils.py': self._generate_mcp_utils(),
            'utils/memory_utils.py': self._generate_memory_utils(),
            'utils/iam.py': self._generate_iam_utils(),
            'utils/auth_utils.py': self._generate_auth_utils(),
            'requirements.txt': self._generate_agent_requirements(orchestrator),
            '.env': self._generate_agent_env_file(orchestrator),
            'iam.json': self._generate_agent_iam_policy(orchestrator),
            'README.md': self._generate_agent_readme(orchestrator, 'orchestrator')
        }

    def _generate_strands_tools_imports(self, selected_tools: List[str]) -> str:
        """Generate proper imports for selected Strands tools"""
        if not selected_tools:
            return ""
        
        # Generate import statements for selected tools
        import_statements = []
        for tool in selected_tools:
            if tool in self.strands_tools:
                import_statements.append(f"from strands_tools import {tool}")
        
        return "\n".join(import_statements)

    def _generate_iam_policy_file(self, workflow_data: Dict[str, Any]) -> str:
        """Generate IAM policy file for the workflow"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        
        return f'''{{
    "Version": "2012-10-17",
    "Statement": [
        {{
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream"
            ],
            "Resource": [
                "arn:aws:bedrock:*::foundation-model/*"
            ]
        }},
        {{
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": "arn:aws:logs:*:*:*"
        }}
    ]
}}'''

    def _generate_global_config(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate global configuration files"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        
        return {
            'config/workflow_config.json': f'''{{
    "workflow_name": "{workflow_name}",
    "version": "1.0.0",
    "topology": "{workflow_data.get('configuration', {}).get('topology', 'agent-as-tools')}",
    "created_at": "{datetime.now().isoformat()}",
    "description": "{workflow_data.get('description', 'Generated workflow')}"
}}''',
            'config/agent_registry.json': f'''{{
    "agents": [
        {{
            "name": "orchestrator",
            "type": "orchestrator",
            "description": "Main orchestrator agent"
        }}
    ],
    "tool_agents": [
        {{
            "name": "tool_agent_1",
            "type": "tool",
            "description": "First tool agent"
        }},
        {{
            "name": "tool_agent_2", 
            "type": "tool",
            "description": "Second tool agent"
        }}
    ]
}}''',
            'config/deployment_config.json': f'''{{
    "deployment_targets": [
        "local",
        "lambda",
        "agentcore"
    ],
    "default_target": "local",
    "environment": "development"
}}'''
        }

    def _generate_deployment_files(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate deployment configuration files"""
        workflow_name = workflow_data.get('name', 'My Workflow')
        
        return {
            'deployment/local.py': f'''"""
Local deployment configuration for {workflow_name}
"""

import os
from pathlib import Path

def setup_local_environment():
    """Setup local environment for workflow execution"""
    # Set environment variables
    os.environ.setdefault('AWS_REGION', 'us-west-2')
    os.environ.setdefault('BYPASS_TOOL_CONSENT', 'true')
    
    # Create necessary directories
    Path('logs').mkdir(exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    
    print("✅ Local environment setup complete")

if __name__ == "__main__":
    setup_local_environment()
''',
            'deployment/lambda.py': f'''"""
Lambda deployment configuration for {workflow_name}
"""

import json
import boto3
from pathlib import Path

def deploy_to_lambda():
    """Deploy workflow to AWS Lambda"""
    # Lambda deployment logic would go here
    print("🚀 Deploying to AWS Lambda...")
    print("⚠️  Lambda deployment not yet implemented")

if __name__ == "__main__":
    deploy_to_lambda()
''',
            'deployment/agentcore.py': f'''"""
AgentCore deployment configuration for {workflow_name}
"""

def deploy_to_agentcore():
    """Deploy workflow to AgentCore"""
    # AgentCore deployment logic would go here
    print("🚀 Deploying to AgentCore...")
    print("⚠️  AgentCore deployment not yet implemented")

if __name__ == "__main__":
    deploy_to_agentcore()
'''
        }

    def _generate_model_config(self, agent: Dict[str, Any]) -> str:
        """Generate model configuration for the agent - matching frontend pattern"""
        # Handle both direct agent format and nested configuration format
        config = agent.get('configuration', agent)
        
        model_provider = config.get('modelProvider', 'bedrock')
        model_id = config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = config.get('region', 'us-east-1')
        temperature = config.get('temperature', 0.3) if config.get('temperature') is not None else 0.3
        max_tokens = config.get('maxTokens', 4096)
        top_p = config.get('topP', 0.8) if config.get('topP') is not None else 0.8
        streaming = config.get('streaming', True) if config.get('streaming') is not None else True
        stop_sequences = config.get('stopSequences', '')
        
        # Format stop_sequences for Python
        if stop_sequences:
            stop_sequences_str = f'["{stop_sequences.split(",")[0].strip()}"]' if ',' in str(stop_sequences) else f'["{stop_sequences}"]'
        else:
            stop_sequences_str = 'None'
        
        # Generate constants first, then model instantiation (matching frontend pattern)
        return f'''# Model Configuration Constants
MODEL_ID = "{model_id}"
MODEL_REGION = "{region}"
MODEL_TEMPERATURE = {temperature}
MODEL_MAX_TOKENS = {max_tokens}
MODEL_TOP_P = {top_p}
MODEL_STREAMING = {str(streaming).capitalize()}
MODEL_STOP_SEQUENCES = {stop_sequences_str}

# Model Configuration
model = BedrockModel(
    model_id=MODEL_ID,
    region=MODEL_REGION,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    top_p=MODEL_TOP_P,
    streaming=MODEL_STREAMING,
    stop_sequences=MODEL_STOP_SEQUENCES
)'''

    def _generate_tools_config(self, agent: Dict[str, Any]) -> str:
        """Generate tools configuration for the agent"""
        # This method can be extended to generate additional tool configurations
        # For now, return empty string as tools are handled in the main template
        return ""

    def _get_tools_list(self, agent: Dict[str, Any]) -> str:
        """Get the tools list for the agent"""
        selected_tools = agent.get('selectedTools', [])
        custom_tools = agent.get('customTools', [])
        marketplace_tools = agent.get('marketplaceTools', [])
        
        # Build tools list
        tools_list = []
        if selected_tools:
            tools_list.extend(selected_tools)
        if custom_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools])
        if marketplace_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools])
        
        # Return the list as a string for template insertion
        if tools_list:
            quoted_tools = [f"'{tool}'" for tool in tools_list]
            tools_str = f'[{", ".join(quoted_tools)}]'
        else:
            tools_str = '[]'
        
        return tools_str

    def _generate_agent_directory(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int, role: str) -> Dict[str, str]:
        """Generate agent directory structure"""
        agent_name = agent.get('name', f'Agent {index}')
        agent_safe_name = self._sanitize_name(agent_name)
        
        # Use consistent naming with role suffixes
        if role == 'tool':
            agent_file_name = f'{agent_safe_name}_tool'
        else:
            agent_file_name = f'{agent_safe_name}_orchestrator'
        
        return {
            'main.py': self._generate_agent_main_entry(agent, role, agent_file_name),
            'agents/__init__.py': '',
            f'agents/{agent_file_name}.py': self._generate_agent_implementation(agent, workflow_data, index, agent_file_name),
            'tools/__init__.py': '',
            'tools/tools.py': self._generate_agent_tools(agent, workflow_data, index),
            'utils/__init__.py': '',
            'utils/mcp_utils.py': self._generate_mcp_utils(),
            'utils/memory_utils.py': self._generate_memory_utils(),
            'utils/iam.py': self._generate_iam_utils(),
            'utils/auth_utils.py': self._generate_auth_utils(),
            'requirements.txt': self._generate_agent_requirements(agent),
            '.env': self._generate_agent_env_file(agent),
            'iam.json': self._generate_agent_iam_policy(agent),
            'README.md': self._generate_agent_readme(agent, role)
        }

    def _generate_swarm_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Swarm workflow"""
        agents = workflow_data.get("agents", [])
        workflow_name = workflow_data.get("name", "My Workflow")
        
        # Generate swarm orchestrator files (in project root)
        swarm_files = self._generate_swarm_orchestrator(workflow_data)
        
        # Generate swarm agent directories
        swarm_agent_directories = {}
        for index, agent in enumerate(agents):
            agent_name = agent.get("name", f"Agent {index + 1}")
            agent_safe_name = self._sanitize_name(agent_name)
            
            # Generate complete single-agent structure for this swarm agent
            single_agent_files = self.generate_single_agent_code(agent)
            
            # Add agent prefix to all files
            for file_path, content in single_agent_files.items():
                swarm_agent_directories[f"{agent_safe_name}/{file_path}"] = content
        
        return {
            **swarm_files,  # Swarm files in project root
            **swarm_agent_directories  # Swarm agents in subdirectories
        }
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
            print("📝 Response: " + str(response))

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
            
            # Generate file names with role suffixes
            if is_orchestrator:
                agent_file_name = f"{safe_name}_orchestrator"
                agent_dir = f"{safe_name}_orchestrator/"
            else:
                agent_file_name = f"{safe_name}_tool"
                agent_dir = f"{safe_name}_tool/"
            
            # Generate complete agent directory structure
            agent_files[f"{agent_dir}main.py"] = self._generate_agent_main_entry(agent, agent_role, agent_file_name)
            
            # Agents subdirectory
            agent_files[f"{agent_dir}agents/__init__.py"] = ""
            agent_files[f"{agent_dir}agents/{agent_file_name}.py"] = self._generate_agent_implementation(agent, workflow_data, index, agent_file_name)
            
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

    def _generate_agent_main_entry(self, agent: Dict[str, Any], role: str, agent_file_name: str = None) -> str:
        """Generate main.py entry point for individual agent"""
        agent_name = agent.get('name', 'Agent')
        
        # Use provided agent_file_name or generate from agent name
        if agent_file_name is None:
            if role == 'orchestrator':
                agent_file_name = 'orchestrator'
            else:
                agent_file_name = self._sanitize_name(agent_name)
        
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

    def _generate_agent_implementation(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int, agent_file_name: str = None) -> str:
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
        
        # Get selected tools for proper imports
        selected_tools = agent.get('selectedTools', [])
        
        # Generate agent instance
        tools_list = self._get_tools_list(agent)
        
        # Use provided agent_file_name or generate from agent name
        if agent_file_name is None:
            if is_orchestrator:
                agent_file_name = 'orchestrator'
            else:
                agent_file_name = f'tool_agent_{index}'
        
        # For orchestrator, add tool agent imports
        tool_agent_imports = ""
        if is_orchestrator and workflow_data:
            tool_agents = workflow_data.get('agents', [])[1:]  # Skip orchestrator
            for i, tool_agent in enumerate(tool_agents):
                tool_agent_imports += f"# Tool agent {i+1} will be imported via tools.py\n"
        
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
from dotenv import load_dotenv
from strands.tools import *

# Import configured Strands tools
{self._generate_strands_tools_imports(selected_tools) if selected_tools else ''}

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

# Define tools list for agent initialization
tools_for_agent = {tools_list}
print(f"DEBUG: Tools for {agent_name} initialization: {{tools_for_agent}}")

# Ensure tools are properly defined as functions
# Convert tool names to actual tool functions if they exist
final_tools = []
for tool_name in tools_for_agent:
    if tool_name in globals():
        final_tools.append(globals()[tool_name])
        print(f"DEBUG: Added tool function for {agent_name}: {{tool_name}}")
    else:
        print(f"DEBUG: Tool function not found for {agent_name}: {{tool_name}}")

# If no tools found, use the original list
if not final_tools:
    print(f"DEBUG: No tool functions found for {agent_name}, using original list")
    final_tools = tools_for_agent

# Create agent instance
{agent_file_name}_agent = Agent(
    model=model,
    system_prompt="""{system_prompt}""",
    tools=final_tools,  # Use final tools list with proper function references
    name="{agent_name}",
    description="{description}",
    record_direct_tool_call=True,
    load_tools_from_directory={agent.get("autoLoadTools", False)}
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

    def _get_orchestrator_tools_list(self, workflow_data: Dict[str, Any]) -> List[str]:
        """Get the list of tools for orchestrator initialization"""
        agents = workflow_data.get('agents', [])
        orchestrator = agents[0] if agents else {}
        tool_agents = agents[1:] if len(agents) > 1 else []
        
        # Get orchestrator information
        orchestrator_name = orchestrator.get('name', 'Orchestrator')
        
        # Get custom tools and marketplace tools from orchestrator
        custom_tools = orchestrator.get('customTools', [])
        marketplace_tools = orchestrator.get('marketplaceTools', [])
        selected_tools = orchestrator.get('selectedTools', [])
        
        # Build tools list
        tools_list = []
        if custom_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools])
        if marketplace_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools])
            if selected_tools:
                tools_list.extend(selected_tools)  # Add Strands tools
        if tool_agents:
            for i, agent in enumerate(tool_agents):
                agent_name = agent.get('name', f'Tool Agent {i+1}')
                agent_safe_name = self._sanitize_name(agent_name)
                tools_list.append(f'{agent_safe_name}_tool_tool')
        
        # Fallback: Add some basic tools if none are configured
        if not tools_list:
            print(f"DEBUG: No tools configured for {orchestrator_name}, adding fallback tools")
            tools_list = ['web_search_tool', 'file_reader_tool']
        
        return tools_list

    def _generate_orchestrator_tools(self, workflow_data: Dict[str, Any]) -> str:
        """Generate orchestrator's tools.py that wraps other agents as tools - following single agent pattern"""
        agents = workflow_data.get('agents', [])
        orchestrator = agents[0] if agents else {}
        tool_agents = agents[1:] if len(agents) > 1 else []
        
        # Get orchestrator information - DIRECT (like single agent)
        orchestrator_name = orchestrator.get('name', 'Orchestrator')
        orchestrator_description = orchestrator.get('description', 'Main orchestrator agent')
        
        # Get custom tools and marketplace tools from orchestrator - DIRECT (like single agent)
        custom_tools = orchestrator.get('customTools', [])
        marketplace_tools = orchestrator.get('marketplaceTools', [])
        
        # Generate custom tools section - DIRECT (like single agent)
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
# Custom Tools for {orchestrator_name}
# This file contains all custom tools created by the user

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools section - DIRECT (like single agent)
        marketplace_tools_section = ""
        if marketplace_tools:
            marketplace_tool_comments = []
            for tool in marketplace_tools:
                tool_name = tool.get("name", "Marketplace Tool")
                tool_desc = tool.get("description", "Marketplace tool")
                marketplace_tool_comments.append(f"# {tool_name} - {tool_desc}\n# TODO: Import and configure marketplace tool")
            
            marketplace_tools_section = f"""
# Marketplace Tools for {orchestrator_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_comments)}
"""
        
        # Generate agent as tools section - DIRECT (like single agent)
        agent_tools_section = ""
        if tool_agents:
            tool_functions = []
            
            for index, tool_agent in enumerate(tool_agents):
                tool_agent_name = tool_agent.get('name', f'Tool Agent {index + 1}')
                tool_agent_safe_name = self._sanitize_name(tool_agent_name)
                tool_agent_file_name = f'{tool_agent_safe_name}_tool'
                tool_agent_description = tool_agent.get('description', f'Tool agent for {tool_agent_name}')
                
                # Create tool function that wraps the agent - DIRECT (like single agent)
                tool_agent_index = index + 1
                tool_function = f'''@tool
def {tool_agent_file_name}_tool(query: str) -> str:
    """
    {tool_agent_description}
    
    This tool wraps the {tool_agent_name} agent and allows the orchestrator to delegate
    specific tasks to this specialized agent.
    
    Args:
        query: The query to send to the {tool_agent_name}
        
    Returns:
        The response from the {tool_agent_name}
    """
    # Import the tool agent using absolute path
    import sys
    import os
    from pathlib import Path
    
    # Get the project root (parent of orchestrator directory)
    project_root = Path(__file__).parent.parent
    tool_agent_path = project_root / "{tool_agent_file_name}"
    
    # Add tool agent directory to Python path if it exists
    if tool_agent_path.exists():
        sys.path.insert(0, str(tool_agent_path))
        try:
            from agents.{tool_agent_file_name} import {tool_agent_file_name}_agent
    # Use the agent to process the query
            response = {tool_agent_file_name}_agent(query)
            return response
        except ImportError:
            return f"Error: Could not import {tool_agent_name} agent"
        finally:
            # Remove the path from sys.path to avoid conflicts
            if str(tool_agent_path) in sys.path:
                sys.path.remove(str(tool_agent_path))
    else:
        return f"Error: {tool_agent_name} agent directory not found at {tool_agent_file_name}"'''
                
                tool_functions.append(tool_function)
            
            agent_tools_section = f"""
# Agent as Tools for {orchestrator_name}
# These tools wrap other agents as tools for the orchestrator

{chr(10).join(tool_functions)}
"""
        
        # Get selected Strands tools for orchestrator
        selected_tools = orchestrator.get('selectedTools', [])
        
        # Build tools list - DIRECT (like single agent)
        tools_list = []
        if custom_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "custom_tool"))}' for tool in custom_tools])
        if marketplace_tools:
            tools_list.extend([f'{self._sanitize_name(tool.get("name", "marketplace_tool"))}' for tool in marketplace_tools])
        if selected_tools:
            tools_list.extend(selected_tools)  # Add Strands tools
        if tool_agents:
            for i, agent in enumerate(tool_agents):
                agent_name = agent.get('name', f'Tool Agent {i+1}')
                agent_safe_name = self._sanitize_name(agent_name)
                tools_list.append(f'{agent_safe_name}_tool_tool')
        
        # Ensure tools_list is properly formatted with quotes
        if tools_list:
            quoted_tools = [f"'{tool}'" for tool in tools_list]
            tools_str = f'[{", ".join(quoted_tools)}]'
        else:
            # Fallback: Add some basic tools if none are configured
            print(f"DEBUG: No tools configured for {orchestrator_name}, adding fallback tools")
            tools_str = "['web_search_tool', 'file_reader_tool']"
            tools_list = ['web_search_tool', 'file_reader_tool']
        
        return f'''"""
Tools for {orchestrator_name} - Agent as Tools Pattern
Generated by WeWake Agent Studio

This file contains tool functions for the orchestrator agent including:
- Custom tools created by the user
- Marketplace tools imported from the marketplace  
- Agent as tools that wrap other agents as tools
- Strands tools imported from strands_tools
"""

from strands import tool

# Import selected Strands tools
{self._generate_strands_tools_imports(selected_tools) if selected_tools else '# No Strands tools selected'}

# Import fallback tools if no tools are configured
{self._generate_strands_tools_imports(['web_search_tool', 'file_reader_tool']) if not tools_list and not selected_tools else ''}

{custom_tools_section}

{marketplace_tools_section}

{agent_tools_section}

# List of all available tool functions for the orchestrator
available_tools = {tools_str}

# Debug information
print(f"DEBUG: Available tools for {orchestrator_name}: {{available_tools}}")
print(f"DEBUG: Tools count: {{len({tools_str})}}")

# Tool descriptions for the orchestrator's system prompt
tool_descriptions = {{
    # Tool descriptions will be populated based on available tools
    'web_search_tool': 'Use this tool for web search functionality.',
    'file_reader_tool': 'Use this tool for reading files.'
}}

# Export all tools for easy importing
__all__ = available_tools
'''

    def _generate_agent_tools(self, agent: Dict[str, Any], workflow_data: Dict[str, Any], index: int) -> str:
        """Generate agent-specific tools file with ALL tool types"""
        agent_name = agent.get('name', 'Agent')
        custom_tools = agent.get('customTools', [])
        marketplace_tools = agent.get('marketplaceTools', [])
        selected_tools = agent.get('selectedTools', [])  # Strands tools
        mcp_tools = agent.get('mcp', {}).get('tools', [])  # MCP tools
        
        # Build complete tools list
        tools_list = []
        
        # Generate custom tools
        custom_tools_code = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_name = self._sanitize_name(tool.get("name", "custom_tool"))
                tool_code = tool.get('code', '')
                if tool_code:
                    custom_tool_functions.append(tool_code)
                    tools_list.append(tool_name)
            
            if custom_tool_functions:
                custom_tools_code = f"""
# Custom Tools for {agent_name}
from strands import tool

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools
        marketplace_tools_code = ""
        if marketplace_tools:
            marketplace_tool_functions = []
            for tool in marketplace_tools:
                tool_name = self._sanitize_name(tool.get("name", "marketplace_tool"))
                tool_desc = tool.get("description", "Marketplace tool")
                # Generate actual marketplace tool function
                marketplace_tool_functions.append(f'''@tool
def {tool_name}():
    """
    {tool_desc}
    """
    # TODO: Implement marketplace tool logic
    return "Marketplace tool response"''')
                tools_list.append(tool_name)
            
            marketplace_tools_code = f"""
# Marketplace Tools for {agent_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_functions)}
"""
        
        # Generate MCP tools
        mcp_tools_code = ""
        if mcp_tools:
            mcp_tool_functions = []
            for tool in mcp_tools:
                tool_name = self._sanitize_name(tool.get("name", "mcp_tool"))
                tool_desc = tool.get("description", "MCP tool")
                # Generate actual MCP tool function
                mcp_tool_functions.append(f'''@tool
def {tool_name}():
    """
    {tool_desc}
    """
    # TODO: Implement MCP tool logic
    return "MCP tool response"''')
                tools_list.append(tool_name)
            
            mcp_tools_code = f"""
# MCP Tools for {agent_name}
# These tools use Model Context Protocol

{chr(10).join(mcp_tool_functions)}
"""
        
        # Add selected Strands tools to the list
        if selected_tools:
            tools_list.extend(selected_tools)
        
        # Ensure we have tools
        if not tools_list:
            tools_list = ['web_search_tool', 'file_reader_tool']
        
        # Format tools list for the template
        tools_str = f"""[{", ".join([f"'{tool}'" for tool in tools_list])}]"""
        
        return f'''"""
Tools for {agent_name}
Generated by WeWake Agent Studio

This file contains tool functions specific to {agent_name} including:
- Custom tools created by the user
- Marketplace tools imported from the marketplace
- MCP tools using Model Context Protocol
- Strands tools imported from strands_tools
"""

from strands import tool

# Import selected Strands tools
{self._generate_strands_tools_imports(selected_tools) if selected_tools else '# No Strands tools selected'}

# Import fallback tools if no tools are configured
{self._generate_strands_tools_imports(['web_search_tool', 'file_reader_tool']) if not tools_list and not selected_tools else ''}

{custom_tools_code}

{marketplace_tools_code}

{mcp_tools_code}

# List of all available tool functions for {agent_name}
available_tools = {tools_str}

# Debug information
print(f"DEBUG: Available tools for {agent_name}: {{available_tools}}")
print(f"DEBUG: Tools count: {{len({tools_str})}}")

# Tool descriptions for the agent's system prompt
tool_descriptions = {{
    # Tool descriptions will be populated based on available tools
    'web_search_tool': 'Use this tool for web search functionality.',
    'file_reader_tool': 'Use this tool for reading files.'
}}

# Export all tools for easy importing
__all__ = available_tools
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
        """Generate agent-specific environment file with tool configurations and sanitized variables"""
        agent_name = agent.get('name', 'Agent')
        env_vars = []
        
        # Add header
        env_vars.extend([
            f'# Environment Variables for {agent_name}',
            '# Generated by WeWake Agent Studio',
            '#',
            '# AWS Configuration (COMMENTED OUT - Uses system default credentials)',
            '# Uncomment and set these if you want to use specific credentials in this file',
            '# AWS_ACCESS_KEY_ID=your_access_key_here',
            '# AWS_SECRET_ACCESS_KEY=your_secret_key_here',
            '# AWS_DEFAULT_REGION=us-west-2',
            '#',
            '# Alternative: Use AWS CLI profile or IAM roles instead',
            '# aws configure  # Set up AWS CLI profile',
            '# export AWS_PROFILE=your_profile_name  # Use specific profile',
            ''
        ])
        
        # Add Bedrock Configuration
        env_vars.extend([
            '# Bedrock Configuration',
            f"BEDROCK_MODEL_ID={agent.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}",
            f"BEDROCK_REGION={agent.get('configuration', {}).get('region', 'us-west-2')}",
            ''
        ])
        
        # Add Agent Configuration
        env_vars.extend([
            '# Agent Configuration',
            f"AGENT_NAME={agent_name}",
            f"AGENT_DESCRIPTION={agent.get('description', 'AI Assistant')}",
            ''
        ])
        
        # Add Tool Configuration
        env_vars.extend([
            '# Tool Configuration',
            'BYPASS_TOOL_CONSENT=true',
            ''
        ])
        
        # Process tool configurations and add environment variables
        tool_configurations = agent.get('tools', {}).get('configurations', {})
        selected_tools = agent.get('selectedTools', [])
        
        for tool_id in selected_tools:
            # Process tools that have environment variables defined in TOOL_ENV_VARS
            if tool_id in TOOL_ENV_VARS:
                tool_config = tool_configurations.get(tool_id, {})
                config_fields = tool_config.get('configFields', {})
                env_vars_config = tool_config.get('envVars', {})
                
                # Add tool-specific environment variables
                tool_env_config = TOOL_ENV_VARS[tool_id]
                env_vars.extend([
                    f"# {tool_env_config['section']}",
                ])
                
                for var_line in tool_env_config['vars']:
                    var_name, default_value = var_line.split('=', 1)
                    
                    # Check if user has configured this variable
                    if var_name in env_vars_config and env_vars_config[var_name] != 'undefined':
                        user_value = env_vars_config[var_name]
                        
                        # Check if this variable is marked for placeholder replacement
                        if tool_config.get('replaceWithPlaceholder', False):
                            # Use sanitized placeholder
                            sanitized_value = f"PLACEHOLDER_{var_name.replace('_', '')}"
                            env_vars.append(f"{var_name}={sanitized_value}")
                        else:
                            # Use user's configured value
                            env_vars.append(f"{var_name}={user_value}")
                    else:
                        # Use default value
                        env_vars.append(f"{var_name}={default_value}")
                
                env_vars.append('')
        
        # Add configFields as environment variables if they exist
        for tool_id, tool_config in tool_configurations.items():
            config_fields = tool_config.get('configFields', {})
            if config_fields:
                env_vars.extend([
                    f"# {tool_id.title()} Configuration Fields",
                ])
                
                for field_name, field_value in config_fields.items():
                    if field_value and field_value != '':
                        # Check if this tool is marked for placeholder replacement
                        if tool_config.get('replaceWithPlaceholder', False):
                            # Use sanitized placeholder
                            sanitized_value = f"PLACEHOLDER_{field_name.upper().replace(' ', '_')}"
                            env_vars.append(f"{field_name.upper().replace(' ', '_')}={sanitized_value}")
                        else:
                            # Use actual configured value
                            env_vars.append(f"{field_name.upper().replace(' ', '_')}={field_value}")
                
                env_vars.append('')
        
        # Add security note
        env_vars.extend([
            '# Security Note: AWS credentials are commented out by default',
            '# Uncomment only if you need to override system credentials',
            ''
        ])
        
        return '\n'.join(env_vars)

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

# AWS Configuration (COMMENTED OUT - Uses system default credentials)
# Uncomment and set these if you want to use specific credentials in this file
# AWS_ACCESS_KEY_ID=your_access_key_here
# AWS_SECRET_ACCESS_KEY=your_secret_key_here
# AWS_DEFAULT_REGION=us-west-2
#
# Alternative: Use AWS CLI profile or IAM roles instead
# aws configure  # Set up AWS CLI profile
# export AWS_PROFILE=your_profile_name  # Use specific profile

# Global Tool Configuration
BYPASS_TOOL_CONSENT=true

# Deployment Configuration
DEPLOYMENT_ENV=development

# Security Note: AWS credentials are commented out by default
# Uncomment only if you need to override system credentials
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
        config = agent_data.get('configuration', {})
        model_provider = config.get('modelProvider', 'bedrock')
        model_id = config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = config.get('region', 'us-west-2')
        temperature = config.get('temperature', 0.7)
        max_tokens = config.get('maxTokens', 4096)
        top_p = config.get('topP', 0.8)
        streaming = config.get('streaming', True)
        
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

# Import configured Strands tools
{self._generate_strands_tools_imports(selected_tools) if selected_tools else ''}

# Import agent-specific tools
from tools.tools import *

# Load environment variables
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

# Model Configuration Constants
MODEL_ID = "{model_id}"
MODEL_REGION = "{region}"
MODEL_TEMPERATURE = {temperature}
MODEL_MAX_TOKENS = {max_tokens}
MODEL_TOP_P = {top_p}
MODEL_STREAMING = {streaming}
MODEL_STOP_SEQUENCES = None

# Model Configuration
model = BedrockModel(
    model_id=MODEL_ID,
    region=MODEL_REGION,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    top_p=MODEL_TOP_P,
    streaming=MODEL_STREAMING,
    stop_sequences=MODEL_STOP_SEQUENCES
)

# Define tools list for agent initialization
tools_for_agent = {tools_str}
print(f"DEBUG: Tools for {agent_name} initialization: {{tools_for_agent}}")

# Ensure tools are properly defined as functions
# Convert tool names to actual tool functions if they exist
final_tools = []
for tool_name in tools_for_agent:
    if tool_name in globals():
        final_tools.append(globals()[tool_name])
        print(f"DEBUG: Added tool function for {agent_name}: {{tool_name}}")
    else:
        print(f"DEBUG: Tool function not found for {agent_name}: {{tool_name}}")

# If no tools found, use the original list
if not final_tools:
    print(f"DEBUG: No tool functions found for {agent_name}, using original list")
    final_tools = tools_for_agent

# Create agent instance
{agent_file_name}_agent = Agent(
    model=model,
    system_prompt="""{system_prompt}""",
    tools=final_tools,  # Use final tools list with proper function references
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
        """Generate tools file for single agent with ALL tool types"""
        agent_name = agent_data.get('name', 'MyAgent')
        custom_tools = agent_data.get('customTools', [])
        marketplace_tools = agent_data.get('marketplaceTools', [])
        selected_tools = agent_data.get('selectedTools', [])  # Strands tools
        mcp_tools = agent_data.get('mcp', {}).get('tools', [])  # MCP tools
        
        # Build complete tools list
        tools_list = []
        
        # Generate custom tools
        custom_tools_code = ""
        if custom_tools:
            custom_tool_functions = []
            for tool in custom_tools:
                tool_name = self._sanitize_name(tool.get("name", "custom_tool"))
                tool_code = tool.get('code', '')
                if tool_code:
                    custom_tool_functions.append(tool_code)
                    tools_list.append(tool_name)
            
            if custom_tool_functions:
                custom_tools_code = f"""
# Custom Tools for {agent_name}
from strands import tool

{chr(10).join(custom_tool_functions)}
"""
        
        # Generate marketplace tools
        marketplace_tools_code = ""
        if marketplace_tools:
            marketplace_tool_functions = []
            for tool in marketplace_tools:
                tool_name = self._sanitize_name(tool.get("name", "marketplace_tool"))
                tool_desc = tool.get("description", "Marketplace tool")
                # Generate actual marketplace tool function
                marketplace_tool_functions.append(f'''@tool
def {tool_name}():
    """
    {tool_desc}
    """
    # TODO: Implement marketplace tool logic
    return "Marketplace tool response"''')
                tools_list.append(tool_name)
            
            marketplace_tools_code = f"""
# Marketplace Tools for {agent_name}
# These tools are imported from the marketplace

{chr(10).join(marketplace_tool_functions)}
"""
        
        # Generate MCP tools
        mcp_tools_code = ""
        if mcp_tools:
            mcp_tool_functions = []
            for tool in mcp_tools:
                tool_name = self._sanitize_name(tool.get("name", "mcp_tool"))
                tool_desc = tool.get("description", "MCP tool")
                # Generate actual MCP tool function
                mcp_tool_functions.append(f'''@tool
def {tool_name}():
    """
    {tool_desc}
    """
    # TODO: Implement MCP tool logic
    return "MCP tool response"''')
                tools_list.append(tool_name)
            
            mcp_tools_code = f"""
# MCP Tools for {agent_name}
# These tools use Model Context Protocol

{chr(10).join(mcp_tool_functions)}
"""
        
        # Add selected Strands tools to the list
        if selected_tools:
            tools_list.extend(selected_tools)
        
        # Ensure we have tools
        if not tools_list:
            tools_list = ['web_search_tool', 'file_reader_tool']
        
        # Format tools list for the template
        tools_str = f"""[{", ".join([f"'{tool}'" for tool in tools_list])}]"""
        
        return f'''"""
Tools for {agent_name}
Generated by WeWake Agent Studio

This file contains tool functions specific to {agent_name} including:
- Custom tools created by the user
- Marketplace tools imported from the marketplace
- MCP tools using Model Context Protocol
- Strands tools imported from strands_tools
"""

from strands import tool

# Import selected Strands tools
{self._generate_strands_tools_imports(selected_tools) if selected_tools else '# No Strands tools selected'}

# Import fallback tools if no tools are configured
{self._generate_strands_tools_imports(['web_search_tool', 'file_reader_tool']) if not tools_list and not selected_tools else ''}

{custom_tools_code}

{marketplace_tools_code}

{mcp_tools_code}

# List of all available tool functions for {agent_name}
available_tools = {tools_str}

# Debug information
print(f"DEBUG: Available tools for {agent_name}: {{available_tools}}")
print(f"DEBUG: Tools count: {{len({tools_str})}}")

# Tool descriptions for the agent's system prompt
tool_descriptions = {{
    # Tool descriptions will be populated based on available tools
    'web_search_tool': 'Use this tool for web search functionality.',
    'file_reader_tool': 'Use this tool for reading files.'
}}

# Export all tools for easy importing
__all__ = available_tools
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
BEDROCK_MODEL_ID={agent_data.get('configuration', {}).get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')}
BEDROCK_REGION={agent_data.get('configuration', {}).get('region', 'us-west-2')}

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
        """Generate requirements.txt for individual agent with tool-specific dependencies"""
        requirements = []
        
        # Add header
        requirements.extend([
            f'# Requirements for {agent.get("name", "Agent")}',
            '# Generated by WeWake Agent Studio',
            '#',
            '# Core dependencies',
            'boto3>=1.26.0',
            'botocore>=1.29.0',
            'python-dotenv>=0.19.0',
            'requests>=2.28.0',
            ''
        ])
        
        # Add AgentCore dependencies
        requirements.extend([
            '# AgentCore dependencies',
            'agentcore>=0.1.0',
            ''
        ])
        
        # Add tool-specific dependencies based on selected tools
        selected_tools = agent.get('selectedTools', [])
        tool_dependencies = {
            'slack': ['slack-sdk>=3.21.0'],
            'http_request': ['requests>=2.28.0', 'urllib3>=1.26.0'],
            'generate_image_stability': ['stability-sdk>=0.8.0'],
            'generate_image': ['openai>=1.0.0'],
            'speak': ['openai>=1.0.0', 'pyttsx3>=2.90'],
            'use_aws': ['boto3>=1.26.0', 'botocore>=1.29.0'],
            'python_repl': ['jupyter>=1.0.0', 'ipython>=8.0.0'],
            'editor': ['click>=8.0.0'],
            'file_read': ['pathlib2>=2.3.0'],
            'file_write': ['pathlib2>=2.3.0'],
            'environment': ['python-dotenv>=0.19.0'],
            'shell': ['subprocess32>=3.5.0'],
            'cron': ['schedule>=1.1.0'],
            'calculator': ['sympy>=1.10.0'],
            'current_time': ['pytz>=2022.1'],
            'image_reader': ['Pillow>=9.0.0', 'pytesseract>=0.3.10'],
            'nova_reels': ['requests>=2.28.0'],
            'load_tool': ['importlib-metadata>=4.12.0']
        }
        
        # Collect all dependencies for selected tools
        all_tool_deps = set()
        for tool_id in selected_tools:
            if tool_id in tool_dependencies:
                all_tool_deps.update(tool_dependencies[tool_id])
        
        # Add tool-specific dependencies
        if all_tool_deps:
            requirements.extend([
                '# Tool-specific dependencies',
            ])
            
            # Sort dependencies for consistency
            for dep in sorted(all_tool_deps):
                requirements.append(dep)
            
            requirements.append('')
        
        # Add advanced tool dependencies
        selected_advanced_tools = agent.get('selectedAdvancedTools', [])
        advanced_tool_dependencies = {
            'code_interpreter': ['jupyter>=1.0.0', 'ipython>=8.0.0', 'pandas>=1.5.0', 'numpy>=1.21.0'],
            'browser_tool': ['selenium>=4.0.0', 'webdriver-manager>=3.8.0'],
            'knowledge_base': ['chromadb>=0.4.0', 'sentence-transformers>=2.2.0']
        }
        
        advanced_deps = set()
        for tool_id in selected_advanced_tools:
            if tool_id in advanced_tool_dependencies:
                advanced_deps.update(advanced_tool_dependencies[tool_id])
        
        if advanced_deps:
            requirements.extend([
                '# Advanced tool dependencies',
            ])
            
            for dep in sorted(advanced_deps):
                requirements.append(dep)
            
            requirements.append('')
        
        # Add memory dependencies
        if agent.get('memory', {}).get('enabled'):
            memory_provider = agent.get('memory', {}).get('provider', 'agentcore')
            if memory_provider == 'mem0':
                requirements.extend([
                    '# Memory dependencies',
                    'mem0>=0.1.0',
                    ''
                ])
        
        # Add MCP dependencies
        if agent.get('mcp', {}).get('enabled'):
            requirements.extend([
                '# MCP dependencies',
                'mcp>=0.1.0',
                ''
            ])
        
        # Add optional section for custom dependencies
        requirements.extend([
            '# Optional: Add any agent-specific dependencies here',
            '# custom-package>=1.0.0',
            ''
        ])
        
        return '\n'.join(requirements)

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

    def _generate_swarm_orchestrator(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate swarm orchestrator files"""
        agents = workflow_data.get("agents", [])
        workflow_name = workflow_data.get("name", "My Workflow")
        
        # Generate agent imports for swarm
        agent_imports = []
        agent_instances = []
        
        for index, agent in enumerate(agents):
            agent_name = agent.get('name', f'Agent {index + 1}')
            safe_name = self._sanitize_name(agent_name) or f"agent_{index+1}"
            agent_imports.append(f"from {safe_name}.agents.{safe_name} import {safe_name}_agent")
            agent_instances.append(f"    {safe_name}_agent = {safe_name}_agent")
        
        # Generate swarm agents.py
        swarm_agents_py = f'''"""
{workflow_name} - Swarm Implementation
Generated by WeWake Agent Studio

This file implements a swarm of agents that can collaborate on tasks.
"""

import asyncio
from strands import Agent, Swarm

# Import all swarm agents
{chr(10).join(agent_imports)}

# Create specialized agents
{chr(10).join(agent_instances)}

# Create a swarm with these agents
swarm = Swarm(
    [{', '.join([f'{self._sanitize_name(agent.get("name", f"Agent {i+1}"))}_agent' for i, agent in enumerate(agents)])}],
    max_handoffs=20,
    max_iterations=20,
    execution_timeout=900.0,  # 15 minutes
    node_timeout=300.0,       # 5 minutes per agent
    repetitive_handoff_detection_window=8,  # There must be >= 3 unique agents in the last 8 handoffs
    repetitive_handoff_min_unique_agents=3
)

async def process_with_swarm(query: str) -> str:
    """Process a query using the swarm"""
    try:
        response = await swarm.run(query)
        return response
    except Exception as e:
        return "Error in swarm processing: " + str(e)

# Export the swarm
__all__ = ['swarm', 'process_with_swarm']
'''
        
        # Generate main.py for swarm
        main_py = f'''"""
{workflow_name} - Swarm Workflow Entry Point
Generated by WeWake Agent Studio
"""

import asyncio
import os
from dotenv import load_dotenv
from agents.agents import process_with_swarm

async def main():
    """Main swarm workflow execution"""
    print("🔄 Starting {workflow_name} (Swarm pattern)...")
    
    # Load environment variables
    load_dotenv()
    
    # Example usage
    response = await process_with_swarm(
        "Hello, how can you help me?"
    )
    print("✅ Swarm Response: " + str(response))

if __name__ == "__main__":
    asyncio.run(main())
'''
        
        # Generate tools.py for swarm (basic tools)
        tools_py = '''"""
Tools for Swarm Workflow
Generated by WeWake Agent Studio

This file contains basic tools for the swarm workflow.
"""

from strands import tool

# Add any custom tools here if needed
# @tool
# def custom_tool():
#     pass

# List of all available tools
available_tools = [
    # Add custom tools here
]
'''
        
        return {
            'main.py': main_py,
            'agents/__init__.py': '',
            'agents/agents.py': swarm_agents_py,
            'tools/__init__.py': '',
            'tools/tools.py': tools_py,
            'utils/__init__.py': '',
            'utils/mcp_utils.py': self._generate_mcp_utils(),
            'utils/memory_utils.py': self._generate_memory_utils(),
            'utils/iam.py': self._generate_iam_utils(),
            'utils/auth_utils.py': self._generate_auth_utils(),
            'requirements.txt': self._generate_global_requirements(workflow_data),
            '.env': self._generate_global_env_file(workflow_data),
            'README.md': self._generate_workflow_readme(workflow_data)
        }

    def _generate_agent_as_tools_main(self, workflow_data: Dict[str, Any]) -> str:
        """Generate main.py for the project that uses agents as tools"""
        workflow_name = workflow_data.get("name", "My Workflow")
        agents = workflow_data.get("agents", [])
        orchestrator = agents[0] if agents else {}
        orchestrator_name = orchestrator.get("name", "Orchestrator")
        orchestrator_safe_name = self._sanitize_name(orchestrator_name)
        
        # Build the template using string concatenation to avoid f-string issues
        template = f'''"""
{workflow_name} - Agent as Tools Workflow Entry Point
Generated by WeWake Agent Studio

This is the main entry point that uses the orchestrator agent from orchestrator/agents/{orchestrator_safe_name}_orchestrator.py
and leverages the tool agents as tools through orchestrator/tools/tools.py
"""

import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add orchestrator directory to Python path
orchestrator_path = Path(__file__).parent / "orchestrator"
sys.path.insert(0, str(orchestrator_path))

# Import the orchestrator agent
from agents.{orchestrator_safe_name}_orchestrator import {orchestrator_safe_name}_orchestrator_agent

async def main():
    """Main workflow execution using Agent as Tools pattern"""
    print("🔄 Starting {workflow_name} (Agent as Tools pattern)...")
    print("🤖 Orchestrator agent loaded with access to tool agents")
    print("💡 Type 'exit', 'quit', or 'bye' to end the session")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Interactive loop
    while True:
        try:
            user_input = input("👤 You: ")
            if user_input.lower() in ['exit', 'quit', 'bye']:
                print("👋 Goodbye!")
                break
            if not user_input.strip():
                continue
            
            print("🤖 Orchestrator is thinking...")
            
            # Handle streaming response
            print("🔄 Streaming response:")
            agent_stream = {orchestrator_safe_name}_orchestrator_agent.stream_async(user_input)
            async for event in agent_stream:
                if hasattr(event, 'data'):
                    print(event.data, end='', flush=True)
                elif hasattr(event, 'current_tool_use') and getattr(event, 'current_tool_use', dict()).get('name'):
                    tool_name = event.current_tool_use['name']
                    print("🔧 USING TOOL: " + tool_name)
            print()
            print("-" * 40)
            
        except KeyboardInterrupt:
            print("👋 Goodbye!")
            break
        except Exception as e:
            print("❌ Error: " + str(e))
            print("Please try again.")

if __name__ == "__main__":
    asyncio.run(main())
'''
        
        return template

    def _generate_orchestrator_agent(self, workflow_data: Dict[str, Any]) -> str:
        """Generate the orchestrator agent in agents/agents.py"""
        agents = workflow_data.get("agents", [])
        orchestrator = agents[0] if agents else {}
        orchestrator_name = orchestrator.get("name", "Orchestrator")
        orchestrator_safe_name = self._sanitize_name(orchestrator_name)
        system_prompt = orchestrator.get('systemPrompt', 'You are an orchestrator agent.')
        
        # Get tools list for orchestrator initialization
        tools_list = self._get_orchestrator_tools_list(workflow_data)
        quoted_tools = [f"'{tool}'" for tool in tools_list]
        tools_str = f'[{", ".join(quoted_tools)}]'
        
        # Model configuration
        config = orchestrator.get('configuration', {})
        model_provider = config.get('modelProvider', 'bedrock')
        model_id = config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = config.get('region', 'us-west-2')
        temperature = config.get('temperature', 0.7)
        max_tokens = config.get('maxTokens', 4096)
        top_p = config.get('topP', 0.8)
        streaming = config.get('streaming', True)
        
        # Build the template using string concatenation to avoid f-string issues
        template = f'''"""
{orchestrator_name} - Orchestrator Agent
Generated by WeWake Agent Studio

This is the orchestrator agent that coordinates tool agents.
It uses tools from tools/tools.py which wrap other agents as functions.
"""

import os
import asyncio
from strands import Agent
from strands.models import BedrockModel
from dotenv import load_dotenv

# Import tools from tools.py - PROPER WAY
try:
from tools.tools import *
    print("DEBUG: Successfully imported all tools from tools.py")
    # Get the available_tools list to know what tools we have
    from tools.tools import available_tools
    print(f"DEBUG: Available tools from tools.py: {{available_tools}}")
except ImportError as e:
    print(f"DEBUG: Import error from tools.py: {{e}}")
    # Fallback: Try importing basic tools directly
    try:
        from strands_tools import web_search_tool, file_reader_tool
        print("DEBUG: Imported fallback tools directly from strands_tools")
    except ImportError:
        print("DEBUG: Could not import any tools")

# Define tools list for agent initialization
# Use the tools_str from workflow configuration as the primary source
tools_for_agent = {tools_str}
print(f"DEBUG: Tools for agent initialization: {{tools_for_agent}}")

# Ensure tools are properly defined as functions
# Convert tool names to actual tool functions if they exist
final_tools = []
for tool_name in tools_for_agent:
    if tool_name in globals():
        final_tools.append(globals()[tool_name])
        print(f"DEBUG: Added tool function: {{tool_name}}")
    else:
        print(f"DEBUG: Tool function not found: {{tool_name}}")

# If no tools found, use the original list
if not final_tools:
    print("DEBUG: No tool functions found, using original list")
    final_tools = tools_for_agent

# Load environment variables
load_dotenv()

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

# Model Configuration Constants
MODEL_ID = "{model_id}"
MODEL_REGION = "{region}"
MODEL_TEMPERATURE = {temperature}
MODEL_MAX_TOKENS = {max_tokens}
MODEL_TOP_P = {top_p}
MODEL_STREAMING = {streaming}
MODEL_STOP_SEQUENCES = None

# Model Configuration
model = BedrockModel(
    model_id=MODEL_ID,
    region=MODEL_REGION,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    top_p=MODEL_TOP_P,
    streaming=MODEL_STREAMING,
    stop_sequences=MODEL_STOP_SEQUENCES
)

# Create orchestrator agent instance
{orchestrator_safe_name}_agent = Agent(
    model=model,
    system_prompt="""{system_prompt}

You are an orchestrator agent that coordinates other specialized agents as tools.
You have access to various tools including Strands tools and tool agents.
Use these tools to delegate specific tasks to the appropriate specialized agents.

When a user asks a question:
1. Analyze the request to determine what specialized agents might be needed
2. Use the appropriate tool agents to handle specific aspects of the request
3. Coordinate and synthesize the responses from tool agents
4. Provide a comprehensive final response

Remember: You are the conductor, and the tool agents are your orchestra.""",
    tools=final_tools,  # Use final tools list with proper function references
    name="{orchestrator_name}",
    description="{orchestrator.get('description', 'Orchestrator Agent')}",
    record_direct_tool_call=True
)

# Export agent instance
__all__ = ['{orchestrator_safe_name}_agent']

# Example usage
async def run_{orchestrator_safe_name}():
    """Run the {orchestrator_name} agent"""
    response = await {orchestrator_safe_name}_agent("Hello! How can I help you today?")
    return response

if __name__ == "__main__":
    asyncio.run(run_{orchestrator_safe_name}())
'''
        
        return template
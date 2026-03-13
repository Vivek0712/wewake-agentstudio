#!/usr/bin/env python3
"""
Script to apply the corrected implementation to strands_code_generator.py
"""

import re

def apply_corrections():
    """Apply the corrected implementation to the strands_code_generator.py file"""
    
    # Read the current file
    with open('src/services/strands_code_generator.py', 'r') as f:
        content = f.read()
    
    # Corrected Agent as Tools method
    corrected_agent_as_tools = '''    def _generate_agent_as_tools_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Agent as Tools workflow"""
        agents = workflow_data.get("agents", [])
        workflow_name = workflow_data.get("name", "My Workflow")
        
        if len(agents) < 2:
            raise ValueError("Agent as Tools workflow requires at least 2 agents (orchestrator + tool agent)")
        
        # First agent is the orchestrator
        orchestrator = agents[0]
        tool_agents = agents[1:]
        
        # Generate project root files (main.py, requirements.txt, .env, README.md)
        project_files = {
            'main.py': self._generate_project_main(workflow_data),
            'requirements.txt': self._generate_global_requirements(workflow_data),
            '.env': self._generate_global_env_file(workflow_data),
            'README.md': self._generate_workflow_readme(workflow_data)
        }
        
        # Generate orchestrator in agents/agents.py
        orchestrator_agent = self._generate_orchestrator_agent(workflow_data)
        project_files['agents/__init__.py'] = ''
        project_files['agents/agents.py'] = orchestrator_agent
        
        # Generate tools directory with wrapper tools
        orchestrator_tools = self._generate_orchestrator_tools(workflow_data)
        project_files['tools/__init__.py'] = ''
        project_files['tools/tools.py'] = orchestrator_tools
        
        # Generate utils directory
        project_files['utils/__init__.py'] = ''
        project_files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        project_files['utils/memory_utils.py'] = self._generate_memory_utils()
        project_files['utils/iam.py'] = self._generate_iam_utils()
        project_files['utils/auth_utils.py'] = self._generate_auth_utils()
        
        # Generate tool agent directories
        tool_agent_directories = {}
        for index, agent in enumerate(tool_agents):
            agent_name = agent.get("name", f"Agent {index + 1}")
            agent_safe_name = self._sanitize_name(agent_name)
            
            # Generate complete single-agent structure for this tool agent
            single_agent_files = self.generate_single_agent_code(agent)
            
            # Add agent prefix to all files
            for file_path, content in single_agent_files.items():
                tool_agent_directories[f"{agent_safe_name}/{file_path}"] = content
        
        return {
            **project_files,  # Project root files
            **tool_agent_directories  # Tool agents in subdirectories
        }'''
    
    # Corrected Swarm method
    corrected_swarm = '''    def _generate_swarm_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate Swarm workflow"""
        agents = workflow_data.get("agents", [])
        workflow_name = workflow_data.get("name", "My Workflow")
        
        # Generate project root files
        project_files = {
            'main.py': self._generate_swarm_main(workflow_data),
            'requirements.txt': self._generate_global_requirements(workflow_data),
            '.env': self._generate_global_env_file(workflow_data),
            'README.md': self._generate_workflow_readme(workflow_data)
        }
        
        # Generate swarm in agents/agents.py
        swarm_agents = self._generate_swarm_agents(workflow_data)
        project_files['agents/__init__.py'] = ''
        project_files['agents/agents.py'] = swarm_agents
        
        # Generate basic tools
        project_files['tools/__init__.py'] = ''
        project_files['tools/tools.py'] = self._generate_swarm_tools()
        
        # Generate utils directory
        project_files['utils/__init__.py'] = ''
        project_files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        project_files['utils/memory_utils.py'] = self._generate_memory_utils()
        project_files['utils/iam.py'] = self._generate_iam_utils()
        project_files['utils/auth_utils.py'] = self._generate_auth_utils()
        
        # Generate individual swarm agent directories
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
            **project_files,  # Project root files
            **swarm_agent_directories  # Swarm agents in subdirectories
        }'''
    
    # New helper methods
    new_helper_methods = '''
    def _generate_project_main(self, workflow_data: Dict[str, Any]) -> str:
        """Generate main.py for the project that uses agents as tools"""
        workflow_name = workflow_data.get("name", "My Workflow")
        agents = workflow_data.get("agents", [])
        orchestrator = agents[0] if agents else {}
        orchestrator_name = orchestrator.get("name", "Orchestrator")
        orchestrator_safe_name = self._sanitize_name(orchestrator_name)
        
        return f""""""
{workflow_name} - Agent as Tools Workflow Entry Point
Generated by WeWake Agent Studio

This is the main entry point that uses the orchestrator agent from agents/agents.py
and leverages the tool agents as tools through tools/tools.py
"""

import asyncio
import os
from dotenv import load_dotenv
from agents.agents import {orchestrator_safe_name}_agent

async def main():
    """Main workflow execution using Agent as Tools pattern"""
    print("🔄 Starting {workflow_name} (Agent as Tools pattern)...")
    
    # Load environment variables
    load_dotenv()
    
    # Use the orchestrator agent which has access to tool agents as tools
    response = await {orchestrator_safe_name}_agent(
        "Hello, how can you help me with this workflow?"
    )
    print(f"✅ Orchestrator Response: {{response}}")

if __name__ == "__main__":
    asyncio.run(main())
"""

    def _generate_orchestrator_agent(self, workflow_data: Dict[str, Any]) -> str:
        """Generate the orchestrator agent in agents/agents.py"""
        agents = workflow_data.get("agents", [])
        orchestrator = agents[0] if agents else {}
        orchestrator_name = orchestrator.get("name", "Orchestrator")
        orchestrator_safe_name = self._sanitize_name(orchestrator_name)
        system_prompt = orchestrator.get('systemPrompt', 'You are an orchestrator agent.')
        
        # Model configuration
        config = orchestrator.get('configuration', {})
        model_provider = config.get('modelProvider', 'bedrock')
        model_id = config.get('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
        region = config.get('region', 'us-west-2')
        temperature = config.get('temperature', 0.7)
        max_tokens = config.get('maxTokens', 4096)
        top_p = config.get('topP', 0.8)
        streaming = config.get('streaming', True)
        
        return f""""""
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
from strands.tools import *

# Import agent-specific tools (which wrap other agents)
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
    streaming={str(streaming).lower()}
)

# Create orchestrator agent instance
{orchestrator_safe_name}_agent = Agent(
    model=bedrock_model,
    system_prompt="""{system_prompt}

You are an orchestrator agent that coordinates other specialized agents as tools.
You have access to various tool agents through the tools in tools/tools.py.
Use these tools to delegate specific tasks to the appropriate specialized agents.

When a user asks a question:
1. Analyze the request to determine what specialized agents might be needed
2. Use the appropriate tool agents to handle specific aspects of the request
3. Coordinate and synthesize the responses from tool agents
4. Provide a comprehensive final response

Remember: You are the conductor, and the tool agents are your orchestra.""",
    tools=available_tools,  # From tools/tools.py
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
"""

    def _generate_swarm_main(self, workflow_data: Dict[str, Any]) -> str:
        """Generate main.py for swarm workflow"""
        workflow_name = workflow_data.get("name", "My Workflow")
        
        return f""""""
{workflow_name} - Swarm Workflow Entry Point
Generated by WeWake Agent Studio

This is the main entry point that uses the swarm from agents/agents.py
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
    
    # Use the swarm to process requests
    response = await process_with_swarm(
        "Hello, how can you help me with this workflow?"
    )
    print(f"✅ Swarm Response: {{response}}")

if __name__ == "__main__":
    asyncio.run(main())
"""

    def _generate_swarm_agents(self, workflow_data: Dict[str, Any]) -> str:
        """Generate the swarm implementation in agents/agents.py"""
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
        
        return f""""""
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
        return f"Error in swarm processing: {{str(e)}}"

# Export the swarm
__all__ = ['swarm', 'process_with_swarm']
"""

    def _generate_swarm_tools(self) -> str:
        """Generate basic tools for swarm workflow"""
        return '''"""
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
''' '''
    
    # Replace the existing methods
    # Find and replace the first _generate_agent_as_tools_workflow method
    pattern1 = r'def _generate_agent_as_tools_workflow\(self, workflow_data: Dict\[str, Any\]\) -> Dict\[str, str\]:.*?return \{\s*\*\*orchestrator_files,.*?\*\*tool_agent_directories.*?\}'
    content = re.sub(pattern1, corrected_agent_as_tools, content, flags=re.DOTALL)
    
    # Find and replace the first _generate_swarm_workflow method
    pattern2 = r'def _generate_swarm_workflow\(self, workflow_data: Dict\[str, Any\]\) -> Dict\[str, str\]:.*?return \{\s*\*\*swarm_files,.*?\*\*swarm_agent_directories.*?\}'
    content = re.sub(pattern2, corrected_swarm, content, flags=re.DOTALL)
    
    # Add new helper methods at the end of the class
    # Find the end of the class (before the last method)
    class_end_pattern = r'(\s+def _generate_swarm_orchestrator.*?return \{.*?\}\s+)'
    match = re.search(class_end_pattern, content, flags=re.DOTALL)
    
    if match:
        # Insert new helper methods before the last method
        insert_pos = match.start()
        content = content[:insert_pos] + new_helper_methods + content[insert_pos:]
    
    # Write the updated content back to the file
    with open('src/services/strands_code_generator.py', 'w') as f:
        f.write(content)
    
    print("✅ Successfully applied corrections to strands_code_generator.py")

if __name__ == "__main__":
    apply_corrections()

"""
Strands Code Generator V2
Wrapper around the new config-driven code generation engine
Maintains backward compatibility with existing API

Supports multi-agent patterns:
- Agent as Tools: Orchestrator with specialized agents as tools
- Swarm: Collaborative agent swarm
- Graph: Agent graph with transitions
- Workflow: Sequential/parallel execution
"""

from typing import Dict, List, Any
try:
    # Try relative import first (works in Flask package structure)
    from ..codegen import AgentCodeGenerator, AgentConfig, WorkflowConfig, ProjectStructure
    from ..codegen.templates import multi_agent_template
    from ..codegen.templates.agent_template import generate_agent_file
    from ..codegen.templates.tools_template import generate_tools_file
    from ..codegen.utils.helpers import sanitize_module_name
except ImportError:
    # Fallback to absolute import (works when src is in path)
    from codegen import AgentCodeGenerator, AgentConfig, WorkflowConfig, ProjectStructure
    from codegen.templates import multi_agent_template
    from codegen.templates.agent_template import generate_agent_file
    from codegen.templates.tools_template import generate_tools_file
    from codegen.utils.helpers import sanitize_module_name


class StrandsCodeGeneratorV2:
    """
    New code generator using the config-driven engine
    Drop-in replacement for the old StrandsCodeGenerator
    """
    
    def __init__(self):
        self.agent_generator = AgentCodeGenerator()
    
    def generate_single_agent_code(self, agent_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate code for a single agent
        
        Args:
            agent_data: Dictionary containing agent configuration
            is_public: If True, sanitize all environment variable values to prevent exposure
            
        Returns:
            Dictionary mapping file paths to file contents
        """
        try:
            # Convert to AgentConfig
            config = AgentConfig.from_dict(agent_data)
            
            # Generate project structure with public mode flag
            project = self.agent_generator.generate(config, is_public=is_public)
            
            # Return as dictionary
            return project.to_dict()
        except Exception as e:
            raise Exception(f"Failed to generate single agent code: {str(e)}")
    
    def generate_complete_workflow(self, workflow_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate code for a complete workflow
        
        Args:
            workflow_data: Dictionary containing workflow configuration
            is_public: If True, sanitize all environment variable values to prevent exposure
            
        Returns:
            Dictionary mapping file paths to file contents
        """
        try:
            # Convert to WorkflowConfig
            workflow_config = WorkflowConfig.from_dict(workflow_data)
            
            # Determine workflow type
            topology = workflow_config.topology
            
            if topology == "single-agent" or len(workflow_config.agents) == 1:
                # Single agent workflow
                if workflow_config.agents:
                    # Pass AgentConfig directly instead of converting to dict and back
                    agent_config = workflow_config.agents[0]
                    project = self.agent_generator.generate(agent_config, is_public=is_public)
                    return project.to_dict()
                else:
                    raise Exception("No agents found in workflow")
            
            elif topology == "agent-as-tools":
                # Multi-agent workflow with agent-as-tools pattern
                return self._generate_agent_as_tools_workflow(workflow_config, workflow_data, is_public=is_public)
            
            elif topology == "swarm":
                # Swarm workflow
                return self._generate_swarm_workflow(workflow_config, workflow_data, is_public=is_public)
            
            elif topology == "graph":
                # Graph workflow
                return self._generate_graph_workflow(workflow_config, workflow_data, is_public=is_public)
            
            elif topology == "workflow":
                # Sequential/parallel workflow
                return self._generate_workflow_pattern(workflow_config, workflow_data, is_public=is_public)
            
            else:
                # Default to single agent if topology not recognized
                if workflow_config.agents:
                    return self.generate_single_agent_code(workflow_config.agents[0].to_dict(), is_public=is_public)
                else:
                    raise Exception("Unsupported workflow topology")
                    
        except Exception as e:
            raise Exception(f"Failed to generate workflow code: {str(e)}")
    
    def _generate_agent_as_tools_workflow(self, workflow_config: WorkflowConfig, workflow_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate agent-as-tools workflow with simplified structure:
        - All agents in agents/ directory
        - Orchestrator uses wrapper @tool functions that call specialized agents
        - All custom tools in tools/ directory
        - Single unified structure
        """
        files = {}
        
        # Get agents array from original workflow_data to access role metadata
        config_data = workflow_data.get('configuration', workflow_data)
        agents_list = config_data.get('agents', [])
        
        # Ensure agents_list and workflow_config.agents have same length
        if len(agents_list) != len(workflow_config.agents):
            print(f"⚠️ Mismatch: agents_list length ({len(agents_list)}) != workflow_config.agents length ({len(workflow_config.agents)})")
            # Use workflow_config.agents length as source of truth
            agents_list = agents_list[:len(workflow_config.agents)]
            # Pad with empty dicts if needed
            while len(agents_list) < len(workflow_config.agents):
                agents_list.append({})
        
        # Separate orchestrator from specialized agents using role metadata
        # Use role metadata if available, otherwise fallback to index position (first = orchestrator)
        orchestrator_config = None
        orchestrator_index = None
        specialized_agents = []
        
        for index, (agent_data, agent_config) in enumerate(zip(agents_list, workflow_config.agents)):
            # Check role metadata from original workflow_data (role or agentRole field)
            role = agent_data.get('role') or agent_data.get('agentRole') or (index == 0 and 'orchestrator' or 'tool')
            
            if role == 'orchestrator':
                if orchestrator_config is None:
                    orchestrator_config = agent_config
                    orchestrator_index = index
                else:
                    # Multiple orchestrators found - this shouldn't happen, but handle gracefully
                    print(f"⚠️ Multiple orchestrators found, using first one: {agent_config.name}")
            else:
                specialized_agents.append(agent_config)
        
        # If no orchestrator found by role, use first agent as orchestrator (backward compatibility)
        if orchestrator_config is None:
            if workflow_config.agents:
                orchestrator_config = workflow_config.agents[0]
                orchestrator_index = 0
                specialized_agents = workflow_config.agents[1:] if len(workflow_config.agents) > 1 else []
                print(f"⚠️ No orchestrator found by role, using first agent as orchestrator: {orchestrator_config.name}")
            else:
                raise Exception("No orchestrator agent found in workflow")
        
        if not orchestrator_config:
            raise Exception("No orchestrator agent found in workflow")
        
        # Generate all agents in agents/ directory
        # Use same agents_list that was checked above
        for index, (agent_data, agent_config) in enumerate(zip(agents_list, workflow_config.agents)):
            # Check role metadata from original workflow_data
            role = agent_data.get('role') or agent_data.get('agentRole') or (index == 0 and 'orchestrator' or 'tool')
            is_orchestrator = (role == 'orchestrator')
            
            # Ensure agent name comes from agent_data if available, otherwise use agent_config.name
            # This ensures we use the actual agent name from the workflow configuration
            actual_agent_name = agent_data.get('name') or agent_config.name or (is_orchestrator and 'Orchestrator' or f'Tool Agent {index}')
            agent_name = sanitize_module_name(actual_agent_name)
            
            # Update agent_config.name to ensure it matches the actual name
            if actual_agent_name != agent_config.name:
                agent_config.name = actual_agent_name
            
            # For orchestrator in Agent as Tools pattern, we need to add wrapper tools
            # Generate wrapper tool names for specialized agents
            if is_orchestrator and specialized_agents:
                # Collect wrapper tool function names from specialized agents
                wrapper_tool_names = []
                for spec_agent in specialized_agents:
                    spec_agent_name = spec_agent.name
                    spec_agent_module = sanitize_module_name(spec_agent_name)
                    wrapper_tool_name = f"{spec_agent_module}_assistant"
                    wrapper_tool_names.append(wrapper_tool_name)
                
                # Create a modified config that includes wrapper tools in selected_tools
                # This ensures the orchestrator imports and uses the wrapper tools
                modified_config = AgentConfig(
                    name=actual_agent_name,  # Use actual agent name, not default
                    description=agent_config.description,
                    model=agent_config.model,
                    system_prompt=agent_config.system_prompt,
                    selected_tools=list(agent_config.selected_tools) + wrapper_tool_names,  # Add wrapper tools
                    custom_tools=agent_config.custom_tools,
                    marketplace_tools=agent_config.marketplace_tools,
                    tool_configurations=agent_config.tool_configurations,
                    mcp=agent_config.mcp,
                    memory=agent_config.memory,
                    conversation_manager=agent_config.conversation_manager,
                    model_capabilities=agent_config.model_capabilities
                )
                agent_code = generate_agent_file(modified_config, agent_name)
            else:
                # Generate normal agent file for non-orchestrator agents
                agent_code = generate_agent_file(agent_config, agent_name)
            
            files[f'agents/{agent_name}.py'] = agent_code
        
        # Generate tools/tools.py with wrapper functions for specialized agents
        files['tools/tools.py'] = self._generate_agent_as_tools_tools_file(
            orchestrator_config, 
            specialized_agents,
            is_public=is_public
        )
        
        # Generate main.py - pass workflow_data with role metadata
        # Create a dict with workflow config and enrich agents with role metadata from workflow_data
        main_config = workflow_config.to_dict()
        # Enrich agents in main_config with role metadata from original workflow_data
        # This ensures main.py generation can find the orchestrator by role
        config_data = workflow_data.get('configuration', workflow_data)
        agents_list = config_data.get('agents', [])
        if agents_list and main_config.get('agents'):
            for i, agent_dict in enumerate(main_config['agents']):
                if i < len(agents_list):
                    agent_data = agents_list[i]
                    # Add role metadata to agent dict for main.py generation
                    role = agent_data.get('role') or agent_data.get('agentRole')
                    if role:
                        agent_dict['role'] = role
                        agent_dict['agentRole'] = role
                    # Also ensure name is available for module name generation
                    if not agent_dict.get('name') and agent_data.get('name'):
                        agent_dict['name'] = agent_data.get('name')
        files['main.py'] = multi_agent_template.generate_agent_as_tools_main(main_config)
        
        # Generate requirements.txt
        files['requirements.txt'] = self._generate_workflow_requirements(workflow_config)
        
        # Generate .env file
        files['.env'] = self._generate_workflow_env(workflow_config, is_public=is_public)
        
        # Generate utils files
        files['utils/__init__.py'] = ''
        files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        files['utils/memory_utils.py'] = self._generate_memory_utils()
        
        # Generate README
        files['README.md'] = self._generate_workflow_readme(workflow_config)
        
        # Generate __init__.py files
        files['agents/__init__.py'] = ''
        files['tools/__init__.py'] = ''
        
        return files
    
    def _generate_swarm_workflow(self, workflow_config: WorkflowConfig, workflow_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate swarm workflow with simplified structure:
        - All agents in agents/ directory
        - Swarm coordination in main.py
        - Shared tools and utilities
        """
        files = {}
        
        # Generate all agents in agents/ directory
        for index, agent_config in enumerate(workflow_config.agents):
            # Ensure we use the actual agent name (not default)
            # Get agents list from workflow_data for name lookup
            agents_list = workflow_data.get('configuration', workflow_data).get('agents', [])
            if index < len(agents_list):
                agent_data = agents_list[index]
                actual_agent_name = agent_data.get('name') or agent_config.name or f'Agent {index + 1}'
            else:
                actual_agent_name = agent_config.name or f'Agent {index + 1}'
            
            # Update agent_config.name to ensure consistency
            if actual_agent_name != agent_config.name:
                agent_config.name = actual_agent_name
            
            agent_name = sanitize_module_name(actual_agent_name)
            
            # Generate agent file
            agent_code = generate_agent_file(agent_config, agent_name)
            
            files[f'agents/{agent_name}.py'] = agent_code
        
        # Generate main.py with swarm coordination
        # Ensure settings are included in the config passed to template
        main_config = workflow_config.to_dict()
        # Preserve settings from workflow_data if present
        workflow_settings = workflow_data.get('configuration', {}).get('settings', {})
        if workflow_settings:
            main_config['settings'] = workflow_settings
        files['main.py'] = multi_agent_template.generate_swarm_main(main_config)
        
        # Generate tools/tools.py for shared tools
        files['tools/tools.py'] = self._generate_shared_tools_file(workflow_config, is_public=is_public)
        
        # Generate requirements.txt
        files['requirements.txt'] = self._generate_workflow_requirements(workflow_config)
        
        # Generate .env file
        files['.env'] = self._generate_workflow_env(workflow_config, is_public=is_public)
        
        # Generate utils files
        files['utils/__init__.py'] = ''
        files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        files['utils/memory_utils.py'] = self._generate_memory_utils()
        
        # Generate README
        files['README.md'] = self._generate_workflow_readme(workflow_config)
        
        # Generate __init__.py files
        files['agents/__init__.py'] = ''
        files['tools/__init__.py'] = ''
        
        return files
    
    def _generate_graph_workflow(self, workflow_config: WorkflowConfig, workflow_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate graph workflow with simplified structure:
        - All agents in agents/ directory
        - Graph coordination in main.py with state transitions
        - Shared tools and utilities
        """
        files = {}
        
        # Generate all agents in agents/ directory
        for index, agent_config in enumerate(workflow_config.agents):
            # Ensure we use the actual agent name (not default)
            # Get agents list from workflow_data for name lookup
            agents_list = workflow_data.get('configuration', workflow_data).get('agents', [])
            if index < len(agents_list):
                agent_data = agents_list[index]
                actual_agent_name = agent_data.get('name') or agent_config.name or f'Agent {index + 1}'
            else:
                actual_agent_name = agent_config.name or f'Agent {index + 1}'
            
            # Update agent_config.name to ensure consistency
            if actual_agent_name != agent_config.name:
                agent_config.name = actual_agent_name
            
            agent_name = sanitize_module_name(actual_agent_name)
            
            # Generate agent file
            agent_code = generate_agent_file(agent_config, agent_name)
            
            files[f'agents/{agent_name}.py'] = agent_code
        
        # Generate main.py with graph coordination
        files['main.py'] = multi_agent_template.generate_graph_main(workflow_config.to_dict())
        
        # Generate tools/tools.py for shared tools
        files['tools/tools.py'] = self._generate_shared_tools_file(workflow_config, is_public=is_public)
        
        # Generate requirements.txt
        files['requirements.txt'] = self._generate_workflow_requirements(workflow_config)
        
        # Generate .env file
        files['.env'] = self._generate_workflow_env(workflow_config, is_public=is_public)
        
        # Generate utils files
        files['utils/__init__.py'] = ''
        files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        files['utils/memory_utils.py'] = self._generate_memory_utils()
        
        # Generate README
        files['README.md'] = self._generate_workflow_readme(workflow_config)
        
        # Generate __init__.py files
        files['agents/__init__.py'] = ''
        files['tools/__init__.py'] = ''
        
        return files
    
    def _generate_workflow_pattern(self, workflow_config: WorkflowConfig, workflow_data: Dict[str, Any], is_public: bool = False) -> Dict[str, str]:
        """
        Generate sequential/parallel workflow with simplified structure:
        - All agents in agents/ directory
        - Workflow coordination in main.py
        - Shared tools and utilities
        """
        files = {}
        
        # Generate all agents in agents/ directory
        for index, agent_config in enumerate(workflow_config.agents):
            # Ensure we use the actual agent name (not default)
            # Get agents list from workflow_data for name lookup
            agents_list = workflow_data.get('configuration', workflow_data).get('agents', [])
            if index < len(agents_list):
                agent_data = agents_list[index]
                actual_agent_name = agent_data.get('name') or agent_config.name or f'Agent {index + 1}'
            else:
                actual_agent_name = agent_config.name or f'Agent {index + 1}'
            
            # Update agent_config.name to ensure consistency
            if actual_agent_name != agent_config.name:
                agent_config.name = actual_agent_name
            
            agent_name = sanitize_module_name(actual_agent_name)
            
            # Generate agent file
            agent_code = generate_agent_file(agent_config, agent_name)
            
            files[f'agents/{agent_name}.py'] = agent_code
        
        # Generate main.py with workflow coordination
        files['main.py'] = multi_agent_template.generate_workflow_main(workflow_config.to_dict())
        
        # Generate tools/tools.py for shared tools
        files['tools/tools.py'] = self._generate_shared_tools_file(workflow_config, is_public=is_public)
        
        # Generate requirements.txt
        files['requirements.txt'] = self._generate_workflow_requirements(workflow_config)
        
        # Generate .env file
        files['.env'] = self._generate_workflow_env(workflow_config, is_public=is_public)
        
        # Generate utils files
        files['utils/__init__.py'] = ''
        files['utils/mcp_utils.py'] = self._generate_mcp_utils()
        files['utils/memory_utils.py'] = self._generate_memory_utils()
        
        # Generate README
        files['README.md'] = self._generate_workflow_readme(workflow_config)
        
        # Generate __init__.py files
        files['agents/__init__.py'] = ''
        files['tools/__init__.py'] = ''
        
        return files
    
    def _generate_agent_as_tools_tools_file(self, orchestrator_config: AgentConfig, specialized_agents: List[AgentConfig], is_public: bool = False) -> str:
        """Generate tools/tools.py with wrapper functions for specialized agents"""
        try:
            from ..codegen.templates.tools_template import _generate_mcp_setup, _generate_marketplace_tools
        except ImportError:
            from codegen.templates.tools_template import _generate_mcp_setup, _generate_marketplace_tools
        
        wrapper_functions = []
        
        # Generate wrapper @tool function for each specialized agent
        for agent_config in specialized_agents:
            wrapper = multi_agent_template.generate_agent_as_tools_wrapper(
                agent_config.to_dict(),
                is_orchestrator=False
            )
            if wrapper:
                wrapper_functions.append(wrapper)
        
        # Collect custom tools from orchestrator only
        # Specialized agents' custom tools belong in their own agent files, not in tools/tools.py
        orchestrator_custom_tools = []
        
        # Custom tools from orchestrator
        if orchestrator_config.custom_tools:
            for tool in orchestrator_config.custom_tools:
                if tool.code:
                    orchestrator_custom_tools.append(tool.code)
        
        custom_tools_code = ""
        if orchestrator_custom_tools:
            custom_tools_code = "\n\n# Custom Tools (from orchestrator)\n" + "\n\n".join(orchestrator_custom_tools)
        
        # Collect marketplace tools from orchestrator (orchestrator's marketplace tools are primary for tools.py)
        marketplace_tools_code = ""
        if orchestrator_config.marketplace_tools:
            marketplace_tools_code = _generate_marketplace_tools(orchestrator_config)
            if marketplace_tools_code:
                marketplace_tools_code = "\n\n# Marketplace Tools\n# These tools are imported from the marketplace\n\n" + marketplace_tools_code
        
        # Collect MCP setup from orchestrator (orchestrator's MCP config is primary for tools.py)
        # In Agent as Tools pattern, MCP clients are typically configured at orchestrator level
        mcp_setup = ""
        mcp_tools_setup = ""
        if orchestrator_config.mcp.enabled and orchestrator_config.mcp.clients:
            enabled_clients = [c for c in orchestrator_config.mcp.clients if c.enabled]
            if enabled_clients:
                # Generate MCP setup using the tools template helper
                mcp_setup, mcp_tools_setup = _generate_mcp_setup(orchestrator_config)
        
        # Check if any tools have environment variables (orchestrator's custom tools, marketplace tools, or MCP)
        # Note: Specialized agents' custom tools are in their own files, not checked here
        has_env_vars = any(
            tool.environment_variables for tool in orchestrator_config.custom_tools
        ) or any(
            isinstance(tool, dict) and tool.get('environmentVariables', {})
            for tool in orchestrator_config.marketplace_tools
        )
        
        env_import = '\nfrom dotenv import load_dotenv' if has_env_vars else ''
        env_load = '\n# Load environment variables\nload_dotenv()\n' if has_env_vars else ''
        
        wrapper_section = ""
        if wrapper_functions:
            wrapper_section = f"""# Specialized Agent Wrappers
# These tools wrap specialized agents for the orchestrator to use
# The orchestrator can use these tools to delegate tasks to specialized agents

{chr(10).join(wrapper_functions)}

"""
        
        return f'''"""
Tools for Agent as Tools Pattern
Generated by WeWake Agent Studio

This file contains:
1. Wrapper @tool functions that delegate to specialized agents
2. Custom tools from the orchestrator
3. Marketplace tools (if any)
4. MCP client setup (if configured)
"""

from strands import tool{env_import}

{env_load}{mcp_setup}{mcp_tools_setup}{wrapper_section}{custom_tools_code}{marketplace_tools_code}
'''
    
    def _generate_shared_tools_file(self, workflow_config: WorkflowConfig, is_public: bool = False) -> str:
        """Generate shared tools/tools.py for all agents in the workflow"""
        all_custom_tools = []
        
        # Collect custom tools from all agents
        for agent_config in workflow_config.agents:
            if agent_config.custom_tools:
                for tool in agent_config.custom_tools:
                    if tool.code and tool.code not in all_custom_tools:
                        all_custom_tools.append(tool.code)
        
        custom_tools_section = ""
        if all_custom_tools:
            custom_tools_section = "\n\n".join(all_custom_tools)
        
        return f'''"""
Shared Tools for Workflow
Generated by WeWake Agent Studio

This file contains custom tools shared across all agents in the workflow.
"""

from strands import tool

{custom_tools_section if custom_tools_section else "# No custom tools defined"}
'''
    
    def _generate_workflow_requirements(self, workflow_config: WorkflowConfig) -> str:
        """Generate unified requirements.txt for the workflow"""
        requirements = set([
            "strands-agents>=1.0.0",
            "boto3>=1.26.0",
            "python-dotenv>=1.0.0",
        ])
        
        # Add bedrock-agentcore for AgentCore runtime
        requirements.add("bedrock-agentcore>=0.1.0")
        
        # Check if any agent has MCP tools
        has_mcp = any(agent.mcp and agent.mcp.get('enabled') for agent in workflow_config.agents)
        if has_mcp:
            requirements.add("mcp>=0.1.0")
            requirements.add("uv>=0.1.0")  # For uvx command
        
        # Check if any agent has memory enabled
        has_agentcore_memory = any(
            agent.memory and agent.memory.get('enabled') and 
            agent.memory.get('provider') == 'agentcore_memory'
            for agent in workflow_config.agents
        )
        if has_agentcore_memory:
            requirements.add("bedrock-agentcore[strands-agents]>=0.1.0")
        
        has_mem0 = any(
            agent.memory and agent.memory.get('enabled') and 
            agent.memory.get('provider') == 'mem0_memory'
            for agent in workflow_config.agents
        )
        if has_mem0:
            requirements.add("mem0ai>=0.1.0")
            requirements.add("opensearch-py>=2.0.0")
        
        return f'''# Workflow Dependencies
# Generated by WeWake Agent Studio

{chr(10).join(sorted(requirements))}
'''
    
    def _generate_workflow_env(self, workflow_config: WorkflowConfig, is_public: bool = False) -> str:
        """Generate unified .env file for the workflow"""
        env_lines = [
            f"# Environment Variables for {workflow_config.name}",
            "# Generated by WeWake Agent Studio",
            "",
            "# AWS Configuration",
            "# AWS_ACCESS_KEY_ID=your_access_key_here",
            "# AWS_SECRET_ACCESS_KEY=your_secret_key_here",
            "AWS_DEFAULT_REGION=us-east-1",
            "",
            "# Tool Configuration",
            "BYPASS_TOOL_CONSENT=true",
            "",
        ]
        
        # Add agent-specific environment variables
        for agent_config in workflow_config.agents:
            agent_name = agent_config.name
            env_lines.append(f"# {agent_name} Configuration")
            
            # Add model configuration
            if agent_config.model_id:
                var_name = f"{agent_name.upper().replace(' ', '_').replace('-', '_')}_MODEL_ID"
                value = agent_config.model_id if not is_public else "PLACEHOLDER_MODEL_ID"
                env_lines.append(f"{var_name}={value}")
            
            env_lines.append("")
        
        return "\n".join(env_lines)
    
    def _generate_mcp_utils(self) -> str:
        """Generate MCP utilities"""
        return '''"""
MCP (Model Context Protocol) Utilities
Generated by WeWake Agent Studio
"""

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

def setup_memory():
    """Setup memory for agents"""
    pass

def save_memory(data):
    """Save data to memory"""
    pass

def load_memory():
    """Load data from memory"""
    pass
'''
    
    def _generate_workflow_readme(self, workflow_config: WorkflowConfig) -> str:
        """Generate workflow README"""
        description = workflow_config.description or ''
        return f'''# {workflow_config.name}

{description}

## Workflow Type: {workflow_config.topology}

## Agents

{chr(10).join([f"- **{agent.name}**: {agent.description}" for agent in workflow_config.agents])}

## Project Structure

```
.
├── agents/          # All agent implementations
├── tools/           # Custom tools and agent wrappers
├── utils/           # Utility functions
├── main.py          # Main entry point
├── requirements.txt # Python dependencies
└── .env            # Environment configuration
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. Run the workflow:
   ```bash
   python main.py
   ```

## Generated by WeWake Agent Studio

This workflow was automatically generated using WeWake Agent Studio.
'''


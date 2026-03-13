"""
Agent Code Generator
Main engine for generating agent code from configuration
"""

from typing import Dict, Any
from ..config.schema import AgentConfig, ProjectStructure
from ..templates.agent_template import generate_agent_file
from ..templates.tools_template import generate_tools_file
from ..utils.file_generators import (
    generate_main_file,
    generate_requirements_file,
    generate_env_file,
    generate_mcp_utils_file,
    generate_memory_utils_file,
    generate_iam_utils_file,
    generate_auth_utils_file,
    generate_readme_file
)
from ..utils.helpers import sanitize_module_name


class AgentCodeGenerator:
    """
    Main code generation engine for single agents
    Converts AgentConfig to a complete project structure
    """
    
    def __init__(self):
        pass
    
    def generate(self, config: AgentConfig, is_public: bool = False) -> ProjectStructure:
        """
        Generate complete project structure from agent configuration
        
        Args:
            config: AgentConfig object containing all agent settings
            is_public: If True, sanitize all environment variable values to prevent exposure
            
        Returns:
            ProjectStructure with all generated files
        """
        project = ProjectStructure()
        
        # Sanitize agent name for file naming
        agent_file_name = sanitize_module_name(config.name)
        
        # Generate main agent file
        agent_file_path = f"agents/{agent_file_name}.py"
        project.add_file(agent_file_path, generate_agent_file(config, agent_file_name))
        
        # Generate tools file
        project.add_file("tools/tools.py", generate_tools_file(config))
        
        # Generate main.py entry point
        project.add_file("main.py", generate_main_file(config, agent_file_name))
        
        # Generate requirements.txt
        project.add_file("requirements.txt", generate_requirements_file(config))
        
        # Generate .env file with public mode flag
        project.add_file(".env", generate_env_file(config, is_public=is_public))
        
        # Generate utility files
        project.add_file("utils/mcp_utils.py", generate_mcp_utils_file())
        project.add_file("utils/memory_utils.py", generate_memory_utils_file())
        project.add_file("utils/iam.py", generate_iam_utils_file())
        project.add_file("utils/auth_utils.py", generate_auth_utils_file())
        
        # Generate README
        project.add_file("README.md", generate_readme_file(config))
        
        # Generate __init__.py files
        project.add_file("agents/__init__.py", "")
        project.add_file("tools/__init__.py", "")
        project.add_file("utils/__init__.py", "")
        
        return project
    
    def generate_from_dict(self, data: Dict[str, Any]) -> ProjectStructure:
        """
        Generate project structure from dictionary data
        
        Args:
            data: Dictionary containing agent configuration
            
        Returns:
            ProjectStructure with all generated files
        """
        config = AgentConfig.from_dict(data)
        return self.generate(config)


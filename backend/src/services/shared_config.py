"""
Shared configuration for consistent code generation between frontend and backend
"""

# Available Strands tools (use tool IDs directly)
STRANDS_TOOLS = {
    'editor',
    'file_read', 
    'file_write',
    'environment',
    'shell',
    'cron',
    'python_repl',
    'http_request',
    'slack',
    'generate_image_stability',
    'image_reader',
    'generate_image',
    'nova_reels',
    'speak',
    'use_aws',
    'calculator',
    'current_time',
    'load_tool'
}

# AgentCore tools mapping
AGENTCORE_TOOLS_MAPPING = {
    'code_interpreter': 'CodeInterpreter',
    'browser_tool': 'BrowserTool',
    'knowledge_base': 'KnowledgeBase'
}

# Tools that require configuration
TOOLS_REQUIRING_CONFIG = {
    'slack': ['SLACK_BOT_TOKEN', 'SLACK_CHANNEL'],
    'generate_image_stability': ['STABILITY_API_KEY'],
    'generate_image': ['OPENAI_API_KEY'],
    'speak': ['OPENAI_API_KEY'],
    'use_aws': ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_REGION']
}



# Default model configurations
DEFAULT_MODEL_CONFIG = {
    'bedrock': {
        'model_id': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        'region': 'us-west-2',
        'temperature': 0.7,
        'top_p': 0.8,
        'max_tokens': 4096,
        'streaming': True
    },
    'openai': {
        'model_id': 'gpt-4',
        'temperature': 0.7,
        'max_tokens': 4096,
        'streaming': True
    }
}

# Bedrock reasoning constraints
BEDROCK_REASONING_CONSTRAINTS = {
    'min_top_p': 0.95,
    'required_temperature': 1.0,
    'max_tokens_buffer': 1024
}

# Environment variable templates for tools
TOOL_ENV_VARS = {
    'slack': {
        'section': 'Slack Configuration',
        'vars': [
            'SLACK_BOT_TOKEN=your_slack_bot_token_here',
            'SLACK_CHANNEL=#general'
        ]
    },
    'generate_image_stability': {
        'section': 'Stability AI Configuration',
        'vars': [
            'STABILITY_API_KEY=your_stability_api_key_here'
        ]
    },
    'generate_image': {
        'section': 'OpenAI Configuration',
        'vars': [
            'OPENAI_API_KEY=your_openai_api_key_here'
        ]
    },
    'speak': {
        'section': 'OpenAI Configuration',
        'vars': [
            'OPENAI_API_KEY=your_openai_api_key_here'
        ]
    },
    'nova_reels': {
        'section': 'Rova Reels Configuration',
        'vars': [
            'ROVA_API_KEY=your_rova_api_key_here'
        ]
    },
    'use_aws': {
        'section': 'AWS Configuration',
        'vars': [
            'AWS_ACCESS_KEY_ID=your_aws_access_key_id_here',
            'AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here',
            'AWS_REGION=your_aws_region_here'
        ]
    },
    'editor': {
        'section': 'Editor Configuration',
        'vars': [
            'EDITOR_PATH=your_editor_path_here',
            'EDITOR_ARGS=your_editor_args_here'
        ]
    }
}

# Essential environment variables that should always be included
ESSENTIAL_ENV_VARS = {
    'strands_config': {
        'section': 'Strands Tools Configuration',
        'vars': [
            'BYPASS_TOOL_CONSENT=False',
            'STRANDS_TOOL_CONSOLE_MODE=disabled',
            'LOG_LEVEL=WARNING'
        ]
    }
}

# Base environment variables that should always be included
BASE_ENV_VARS = [
    '# AWS Configuration',
    'AWS_ACCESS_KEY_ID=your_access_key_here',
    'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
    'AWS_SESSION_TOKEN=your_session_token_here  # If using temporary credentials',
    '',
    '# Strands Tools Configuration',
    'BYPASS_TOOL_CONSENT=False',
    'STRANDS_TOOL_CONSOLE_MODE=disabled',
    'LOG_LEVEL=WARNING',
    ''
]

def get_tool_env_vars(selected_tools):
    """Get environment variables for selected tools"""
    env_vars = []
    
    for tool in selected_tools:
        if tool in TOOL_ENV_VARS:
            tool_config = TOOL_ENV_VARS[tool]
            env_vars.extend([
                f"# {tool_config['section']}",
                *tool_config['vars'],
                ''
            ])
    
    return env_vars

def get_essential_env_vars():
    """Get essential environment variables that should always be included"""
    env_vars = [
        '# ESSENTIAL Strands Tools Environment Variables',
        '# These variables are REQUIRED for basic tool functionality',
        '# All values are placeholders for security - replace with actual values as needed',
        ''
    ]
    
    for section_key, section_config in ESSENTIAL_ENV_VARS.items():
        env_vars.extend([
            f"# {section_config['section']}",
            *section_config['vars'],
            ''
        ])
    
    return env_vars

def get_tool_configurations(selected_tools, tool_configurations):
    """Get configured tools with their parameters"""
    configured_tools = []
    regular_tools = []
    
    for tool_id in selected_tools:
        tool_config = tool_configurations.get(tool_id, {})
        config_fields = tool_config.get('configFields', {})
        
        # Check if tool has configFields that need to be configured
        if config_fields and any(value for value in config_fields.values()):
            # Generate tool with configuration
            config_params = []
            for key, value in config_fields.items():
                if value and value != '':
                    # Handle array type - try to parse as JSON
                    if isinstance(value, str) and value.startswith('[') and value.endswith(']'):
                        try:
                            import json
                            parsed = json.loads(value)
                            config_params.append(f"{key}={parsed}")
                        except:
                            config_params.append(f'{key}="{value}"')
                    else:
                        config_params.append(f'{key}="{value}"')
            
            if config_params:
                configured_tools.append(f"{tool_id}({', '.join(config_params)})")
            else:
                regular_tools.append(tool_id)
        else:
            regular_tools.append(tool_id)
    
    return regular_tools, configured_tools

def generate_env_file_content(agent_data):
    """Generate complete environment file content using shared configuration"""
    env_vars = []
    
    # Add AWS Configuration
    env_vars.extend([
        '# AWS Configuration',
        'AWS_ACCESS_KEY_ID=your_access_key_here',
        'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
        'AWS_SESSION_TOKEN=your_session_token_here  # If using temporary credentials',
        ''
    ])
    
    # Add Strands Tools Configuration with global environment variables
    global_env_vars = agent_data.get('globalEnvVars', {})
    env_vars.extend([
        '# Strands Tools Configuration',
        f"BYPASS_TOOL_CONSENT={global_env_vars.get('BYPASS_TOOL_CONSENT', 'False')}",
        f"STRANDS_TOOL_CONSOLE_MODE={global_env_vars.get('STRANDS_TOOL_CONSOLE_MODE', 'disabled')}",
        f"LOG_LEVEL={global_env_vars.get('LOG_LEVEL', 'WARNING')}",
        ''
    ])
    
    # Add tool-specific environment variables
    selected_tools = agent_data.get('selectedTools', [])
    tool_configurations = agent_data.get('tools', {}).get('configurations', {})
    
    for tool_id in selected_tools:
        if tool_id in TOOL_ENV_VARS:
            tool_config = TOOL_ENV_VARS[tool_id]
            env_vars.extend([
                f"# {tool_config['section']}",
            ])
            
            # Add tool-specific environment variables with user configuration
            for var_line in tool_config['vars']:
                var_name, default_value = var_line.split('=', 1)
                
                # Check if user has configured this variable
                tool_config_data = tool_configurations.get(tool_id, {})
                env_vars_config = tool_config_data.get('envVars', {})
                
                # Use user's value if configured, otherwise use default
                user_value = env_vars_config.get(var_name) if var_name in env_vars_config and env_vars_config.get(var_name) != 'undefined' else default_value
                env_vars.append(f"{var_name}={user_value}")
            
            env_vars.append('')
    
    # Add Code Interpreter environment variables
    selected_advanced_tools = agent_data.get('selectedAdvancedTools', [])
    if 'code_interpreter' in selected_advanced_tools:
        code_interpreter_config = agent_data.get('codeInterpreterConfig', {})
        region = code_interpreter_config.get('region', 'us-west-2')
        session_mode = code_interpreter_config.get('sessionMode', 'new_session')
        
        env_vars.extend([
            '# Code Interpreter Configuration',
            f"CODE_INTERPRETER_REGION={region}",
            f"CODE_INTERPRETER_SESSION_MODE={session_mode}",
            'CODE_INTERPRETER_SESSION_TIMEOUT=3600',
            'CODE_INTERPRETER_NETWORK_MODE=sandbox',
            ''
        ])
    
    # Add MCP environment variables
    if agent_data.get('mcp', {}).get('enabled'):
        mcp_config = agent_data['mcp']
        transport_type = mcp_config.get('transportType', 'stdio')
        env_vars.extend([
            '# MCP Configuration',
            f"MCP_TRANSPORT_TYPE={transport_type}",
        ])
        
        if transport_type == 'stdio':
            command = mcp_config.get('command', '')
            args = mcp_config.get('args', '')
            env_vars.extend([
                f"MCP_COMMAND={command}",
                f"MCP_ARGS={args}",
                ''
            ])
        else:
            url = mcp_config.get('url', '')
            env_vars.extend([
                f"MCP_SERVER_URL={url}",
                ''
            ])
    
    # Add Memory environment variables
    if agent_data.get('memory', {}).get('enabled'):
        memory_config = agent_data['memory']
        provider = memory_config.get('provider', 'agentcore')
        
        if provider == 'agentcore':
            env_vars.extend([
                '# AgentCore Memory Configuration',
                f"MEMORY_ID={memory_config.get('memoryId', 'memory-123abc')}",
                ''
            ])
            
            # Add Actor ID and Session ID based on configuration
            actor_id_config = memory_config.get('actorIdConfig', {})
            session_id_config = memory_config.get('sessionIdConfig', {})
            
            if actor_id_config.get('mode') == 'manual_constant':
                env_vars.append(f"MEMORY_ACTOR_ID={actor_id_config.get('value', 'user-456')}")
            
            if session_id_config.get('mode') == 'manual_constant':
                env_vars.append(f"MEMORY_SESSION_ID={session_id_config.get('value', 'session-789')}")
            
            env_vars.append('')
        
        if provider == 'mem0' and memory_config.get('mem0Enabled'):
            env_vars.extend([
                '# Mem0Memory Configuration',
                'MEM0_API_KEY=213432klmnjdf',
                ''
            ])
            
            # Add Mem0 environment variables if configured
            mem0_env_vars = memory_config.get('mem0EnvVars', {})
            if mem0_env_vars:
                env_vars.append('# Mem0Memory Environment Variables')
                
                for key, value in mem0_env_vars.items():
                    if value:
                        env_vars.append(f"{key}={value}")
                
                env_vars.append('')
    

    
    # Add other global environment variables (non-Strands Tools Configuration)
    other_global_vars = {}
    for var_name, var_value in global_env_vars.items():
        if var_name not in ['BYPASS_TOOL_CONSENT', 'STRANDS_TOOL_CONSOLE_MODE', 'LOG_LEVEL'] and var_value:
            other_global_vars[var_name] = var_value
    
    # Add other global environment variables
    if other_global_vars:
        env_vars.extend([
            '# Global Environment Variables',
            '# These variables affect multiple tools'
        ])
        
        for var_name, var_value in other_global_vars.items():
            env_vars.append(f"{var_name}={var_value}")
        
        env_vars.append('')
    
    return env_vars

/**
 * Shared configuration for consistent code generation between frontend and backend
 * This should match the backend shared_config.py file
 */

// Available Strands tools (use tool IDs directly)
export const STRANDS_TOOLS = [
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
];

// AgentCore tools mapping
export const AGENTCORE_TOOLS_MAPPING = {
  'code_interpreter': 'CodeInterpreter',
  'browser_tool': 'BrowserTool',
  'knowledge_base': 'KnowledgeBase'
};

// Tools that require configuration
export const TOOLS_REQUIRING_CONFIG = {
  'slack': ['SLACK_BOT_TOKEN', 'SLACK_CHANNEL'],
  'generate_image_stability': ['STABILITY_API_KEY'],
  'generate_image': ['OPENAI_API_KEY'],
  'speak': ['OPENAI_API_KEY'],
  'use_aws': ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_REGION']
};



// Default model configurations
export const DEFAULT_MODEL_CONFIG = {
  'bedrock': {
    'model_id': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    'region': 'us-west-2',
    'temperature': 0.7,
    'top_p': 0.8,
    'max_tokens': 4096,
    'streaming': true
  },
  'openai': {
    'model_id': 'gpt-4',
    'temperature': 0.7,
    'max_tokens': 4096,
    'streaming': true
  }
};

// Bedrock reasoning constraints
export const BEDROCK_REASONING_CONSTRAINTS = {
  'min_top_p': 0.95,
  'required_temperature': 1.0,
  'max_tokens_buffer': 1024
};

// Helper function to get tool import statement
export const getToolImport = (toolId) => {
  if (STRANDS_TOOLS.includes(toolId)) {
    return `from strands_tools import ${toolId}`;
  }
  if (AGENTCORE_TOOLS_MAPPING[toolId]) {
    return `from strands.agentcore import ${AGENTCORE_TOOLS_MAPPING[toolId]}`;
  }
  return null;
};

// Helper function to get tool name (now just returns the tool ID)
export const getToolName = (toolId) => {
  return toolId;
};

// Environment variable templates for tools (matching backend)
export const TOOL_ENV_VARS = {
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
};

// Essential environment variables that should always be included (matching backend)
export const ESSENTIAL_ENV_VARS = {
  'strands_config': {
    'section': 'Strands Tools Configuration',
    'vars': [
      'BYPASS_TOOL_CONSENT=False',
      'STRANDS_TOOL_CONSOLE_MODE=disabled',
      'LOG_LEVEL=WARNING'
    ]
  }
};

// Base environment variables that should always be included (matching backend)
export const BASE_ENV_VARS = [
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
];

// Helper functions for environment variable generation (matching backend)
export const getToolEnvVars = (selectedTools) => {
  const envVars = [];
  
  for (const tool of selectedTools) {
    if (TOOL_ENV_VARS[tool]) {
      const toolConfig = TOOL_ENV_VARS[tool];
      envVars.push(
        `# ${toolConfig.section}`,
        ...toolConfig.vars,
        ''
      );
    }
  }
  
  return envVars;
};

export const getEssentialEnvVars = () => {
  const envVars = [
    '# ESSENTIAL Strands Tools Environment Variables',
    '# These variables are REQUIRED for basic tool functionality',
    '# All values are placeholders for security - replace with actual values as needed',
    ''
  ];
  
  for (const [, sectionConfig] of Object.entries(ESSENTIAL_ENV_VARS)) {
    envVars.push(
      `# ${sectionConfig.section}`,
      ...sectionConfig.vars,
      ''
    );
  }
  
  return envVars;
};

export const generateEnvFileContent = (agentData) => {
  const envVars = [];
  
  // Add AWS Configuration
  envVars.push(
    '# AWS Configuration',
    'AWS_ACCESS_KEY_ID=your_access_key_here',
    'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
    'AWS_SESSION_TOKEN=your_session_token_here  # If using temporary credentials',
    ''
  );
  
  // Add Strands Tools Configuration with global environment variables
  const globalEnvVars = agentData.globalEnvVars || {};
  envVars.push(
    '# Strands Tools Configuration',
    `BYPASS_TOOL_CONSENT=${globalEnvVars.BYPASS_TOOL_CONSENT || 'False'}`,
    `STRANDS_TOOL_CONSOLE_MODE=${globalEnvVars.STRANDS_TOOL_CONSOLE_MODE || 'disabled'}`,
    `LOG_LEVEL=${globalEnvVars.LOG_LEVEL || 'WARNING'}`,
    ''
  );
  
  // Add tool-specific environment variables with user configuration
  const selectedTools = agentData.selectedTools || [];
  const toolConfigurations = agentData.tools?.configurations || {};
  
  for (const toolId of selectedTools) {
    if (TOOL_ENV_VARS[toolId]) {
      const toolConfig = TOOL_ENV_VARS[toolId];
      envVars.push(`# ${toolConfig.section}`);
      
      // Add tool-specific environment variables with user configuration
      for (const varLine of toolConfig.vars) {
        const [varName, defaultValue] = varLine.split('=', 1);
        
        // Check if user has configured this variable
        const toolConfigData = toolConfigurations[toolId] || {};
        const envVarsConfig = toolConfigData.envVars || {};
        
        // Use user's value if configured and not empty, otherwise use default
        const userValue = envVarsConfig[varName] !== undefined && envVarsConfig[varName] !== 'undefined' ? envVarsConfig[varName] : defaultValue;
        envVars.push(`${varName}=${userValue}`);
      }
      
      envVars.push('');
    }
  }
  
  // Add Code Interpreter environment variables
  const selectedAdvancedTools = agentData.selectedAdvancedTools || [];
  if (selectedAdvancedTools.includes('code_interpreter')) {
    const codeInterpreterConfig = agentData.codeInterpreterConfig || {};
    const region = codeInterpreterConfig.region || 'us-west-2';
    const sessionMode = codeInterpreterConfig.sessionMode || 'new_session';
    
    envVars.push(
      '# Code Interpreter Configuration',
      `CODE_INTERPRETER_REGION=${region}`,
      `CODE_INTERPRETER_SESSION_MODE=${sessionMode}`,
      'CODE_INTERPRETER_SESSION_TIMEOUT=3600',
      'CODE_INTERPRETER_NETWORK_MODE=sandbox',
      ''
    );
  }
  
  // Add MCP environment variables
  if (agentData.mcp?.enabled) {
    const mcpConfig = agentData.mcp;
    const transportType = mcpConfig.transportType || 'stdio';
    envVars.push(
      '# MCP Configuration',
      `MCP_TRANSPORT_TYPE=${transportType}`,
    );
    
    if (transportType === 'stdio') {
      const command = mcpConfig.command || '';
      const args = mcpConfig.args || '';
      envVars.push(
        `MCP_COMMAND=${command}`,
        `MCP_ARGS=${args}`,
        ''
      );
    } else {
      const url = mcpConfig.url || '';
      envVars.push(
        `MCP_SERVER_URL=${url}`,
        ''
      );
    }
  }
  
  // Add Memory environment variables
  if (agentData.memory?.enabled) {
    const memoryConfig = agentData.memory;
    const provider = memoryConfig.provider || 'agentcore';
    
    if (provider === 'agentcore') {
      envVars.push(
        '# AgentCore Memory Configuration',
        `MEMORY_ID=${memoryConfig.memoryId || 'memory-123abc'}`,
        ''
      );
      
      // Add Actor ID and Session ID based on configuration
      const actorIdConfig = memoryConfig.actorIdConfig || {};
      const sessionIdConfig = memoryConfig.sessionIdConfig || {};
      
      if (actorIdConfig.mode === 'manual_constant') {
        envVars.push(`MEMORY_ACTOR_ID=${actorIdConfig.value || 'user-456'}`);
      }
      
      if (sessionIdConfig.mode === 'manual_constant') {
        envVars.push(`MEMORY_SESSION_ID=${sessionIdConfig.value || 'session-789'}`);
      }
      
      envVars.push('');
    }
    
    if (provider === 'mem0' && memoryConfig.mem0Enabled) {
      envVars.push(
        '# Mem0Memory Configuration',
        'MEM0_API_KEY=213432klmnjdf',
        ''
      );
      
      // Add Mem0 environment variables if configured
      const mem0EnvVars = memoryConfig.mem0EnvVars || {};
      if (Object.keys(mem0EnvVars).length > 0) {
        envVars.push('# Mem0Memory Environment Variables');
        
        for (const [key, value] of Object.entries(mem0EnvVars)) {
          if (value) {
            envVars.push(`${key}=${value}`);
          }
        }
        
        envVars.push('');
      }
    }
  }
  

  
  // Add other global environment variables (non-Strands Tools Configuration)
  const otherGlobalVars = {};
  for (const [varName, varValue] of Object.entries(globalEnvVars)) {
    if (!['BYPASS_TOOL_CONSENT', 'STRANDS_TOOL_CONSOLE_MODE', 'LOG_LEVEL'].includes(varName) && varValue) {
      otherGlobalVars[varName] = varValue;
    }
  }
  
  // Add other global environment variables
  if (Object.keys(otherGlobalVars).length > 0) {
    envVars.push(
      '# Global Environment Variables',
      '# These variables affect multiple tools'
    );
    
    for (const [varName, varValue] of Object.entries(otherGlobalVars)) {
      envVars.push(`${varName}=${varValue}`);
    }
    
    envVars.push('');
  }
  

  
  return envVars;
};

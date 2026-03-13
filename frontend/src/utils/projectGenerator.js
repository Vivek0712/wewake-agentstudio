// Shared project generator – single source of truth for code export
// Mirrors the structure produced in Debug view

/**
 * Unified code generation function that handles both private and public configurations
 * @param {Object} configData - The configuration data (private or public)
 * @param {Object} options - Generation options
 * @param {string} options.configType - 'private' or 'public'
 * @param {boolean} options.includeSecrets - Whether to include sensitive data
 * @param {boolean} options.sanitizeOutput - Whether to sanitize the output
 * @returns {Object} Generated project files
 */
export function generateCodeFromConfig(configData, options = {}) {
  const {
    configType = 'private',
    includeSecrets = true,
    sanitizeOutput = false
  } = options;

  // For marketplace (public config), ensure placeholders are properly formatted
  let finalConfig = configData;
  
  if (configType === 'public') {
    // Ensure all placeholders are in the correct format for code generation
    finalConfig = ensureProperPlaceholders(configData);
  }

  // Use existing buildProject function with public mode flag
  const project = buildProject(finalConfig, { isPublic: configType === 'public' });

  // Post-process based on config type
  if (configType === 'public') {
    return sanitizeGeneratedCode(project);
  }

  return project;
}

/**
 * Ensure placeholders are in the correct format for code generation
 * @param {Object} config - Public configuration with placeholders
 * @returns {Object} Configuration with properly formatted placeholders
 */
function ensureProperPlaceholders(config) {
  const sanitized = JSON.parse(JSON.stringify(config));

  // Handle tool configurations
  if (sanitized.toolConfigurations) {
    Object.keys(sanitized.toolConfigurations).forEach(toolId => {
      const toolConfig = sanitized.toolConfigurations[toolId];
      
      // Convert $placeholder to proper placeholder format
      if (toolConfig.envVars) {
        Object.keys(toolConfig.envVars).forEach(varName => {
          if (toolConfig.envVars[varName] === '$placeholder') {
            toolConfig.envVars[varName] = `your_${varName.toLowerCase()}_here`;
          }
        });
      }
    });
  }

  // Handle MCP configurations
  if (sanitized.mcp?.clients) {
    sanitized.mcp.clients.forEach(client => {
      Object.keys(client).forEach(field => {
        if (client[field] === '$placeholder') {
          client[field] = `your_${field.toLowerCase()}_here`;
        }
      });
    });
  }

  // Handle custom tools
  if (sanitized.customTools) {
    sanitized.customTools.forEach(tool => {
      if (tool.environmentVariables) {
        Object.keys(tool.environmentVariables).forEach(varName => {
          if (tool.environmentVariables[varName] === '$placeholder') {
            tool.environmentVariables[varName] = `your_${varName.toLowerCase()}_here`;
          }
        });
      }
    });
  }

  return sanitized;
}

/**
 * Sanitize generated code for public distribution
 * @param {Object} project - Generated project files
 * @returns {Object} Sanitized project files
 */
function sanitizeGeneratedCode(project) {
  const sanitized = { ...project };

  // Add marketplace-specific README
  if (sanitized['README.md']) {
    sanitized['README.md'] = sanitized['README.md'].replace(
      'This code contains sensitive data (API keys, tokens, etc.).',
      'This code contains placeholder values that need to be replaced with your actual API keys and configuration.'
    );
  }

  return sanitized;
}

export function buildProject(agentData, options = {}) {
  const {
    isPublic = false, // Set to true for marketplace/public configs
    isMarketplace = false // Alias for isPublic
  } = options;
  
  const publicMode = isPublic || isMarketplace;
  
  const {
    agent,
    tools,
    memory,
    mcp,
  } = normalizeAgentData(agentData);
  const agentFileName = sanitizeModuleName(agentData?.name || 'MyAgent');

  const files = {
    [`agents/${agentFileName}.py`]: generateAgentFile(agentData),
    'tools/__init__.py': '',
    'tools/tools.py': generateToolsFile(agentData),
    'utils/__init__.py': '',
    'utils/mcp_utils.py': generateMcpUtilsFile(),
    'utils/memory_utils.py': generateMemoryUtilsFile(),
    'utils/iam.py': generateIamPy(),
    'utils/auth_utils.py': generateAuthUtilsPy(),
    'main.py': generateMainFile(agentData, agentFileName),
    'requirements.txt': generateRequirementsFile(agentData),
    '.env': generateEnvFile(agentData, { isPublic: publicMode })
  };

  return files;
}

function normalizeAgentData(agentData) {
  return {
    agent: {
      name: agentData?.name || 'MyAgent',
      description: agentData?.description || 'AI Assistant'
    },
    tools: agentData?.selectedTools || [],
    memory: agentData?.memory || { enabled: false },
    mcp: agentData?.mcp || { enabled: false, clients: [] }
  };
}

function sanitizeModuleName(name) {
  return String(name)
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, '_')       // replace non-alphanumerics with _
    .replace(/^_+|_+$/g, '')           // trim leading/trailing _
    .replace(/^([0-9])/, '_$1')        // prefix if starts with digit
    || 'agent';
}

function generateAgentFile(agentData) {
  // Normalize agentData - handle nested configuration structure
  // Priority: top-level fields > nested configuration fields
  // When loading from workflow, agent data might be in agentData.configuration or agentData.model
  const normalizedAgentData = agentData?.configuration ? {
    ...agentData.configuration,
    ...agentData,  // Top-level fields override nested ones
    // Explicitly preserve model fields from top-level if they exist
    modelProvider: agentData.modelProvider || agentData.configuration?.modelProvider,
    modelId: agentData.modelId || agentData.configuration?.model?.id || agentData.configuration?.modelId,
    region: agentData.region || agentData.configuration?.model?.region || agentData.configuration?.region,
    temperature: agentData.temperature ?? agentData.configuration?.model?.temperature ?? agentData.configuration?.temperature,
    maxTokens: agentData.maxTokens ?? agentData.configuration?.model?.maxTokens ?? agentData.configuration?.maxTokens,
    topP: agentData.topP ?? agentData.configuration?.model?.topP ?? agentData.configuration?.topP,
    streaming: agentData.streaming !== undefined ? agentData.streaming : (agentData.configuration?.model?.streaming ?? agentData.configuration?.streaming ?? true),
    stopSequences: agentData.stopSequences || agentData.configuration?.model?.stopSequences || agentData.configuration?.stopSequences || ''
  } : agentData;
  
  const agentName = normalizedAgentData?.name || 'MyAgent';
  const agentFileName = sanitizeModuleName(agentName);

  // Build system prompt
  const systemPrompt = normalizedAgentData?.systemPrompt || `You are a helpful AI assistant with access to various tools.`;

  // Model config - use exact values from normalizedAgentData (NO defaults - fail if missing)
  // This ensures the selected model ID is always used
  const modelProvider = normalizedAgentData?.modelProvider || 'bedrock';
  // IMPORTANT: Only use default if modelId is truly missing - preserve user's selection
  const modelId = normalizedAgentData?.modelId || (modelProvider === 'bedrock' ? 'us.anthropic.claude-3-7-sonnet-20250219-v1:0' : 'gpt-4');
  const region = normalizedAgentData?.region || 'us-east-1';
  const temperature = normalizedAgentData?.temperature ?? 0.3;
  const maxTokens = normalizedAgentData?.maxTokens ?? 4096;
  const topP = normalizedAgentData?.topP ?? 0.8;
  const streaming = (normalizedAgentData?.streaming !== false);
  const stopSequences = normalizedAgentData?.stopSequences || '';

  const providerClass = modelProvider === 'bedrock' ? 'BedrockModel' : 'LiteLLMModel';

  // Capability constants
  let capabilityConstants = '';
  const caps = normalizedAgentData?.modelCapabilities || {};
  
  // Tool caching constant (kept for backward compatibility but not used directly)
  if (caps?.toolCaching?.enabled) {
    capabilityConstants += `\n# Caching Configuration Constants\nCACHE_TOOLS_MODE = "${caps.toolCaching.mode || 'default'}"`;
  }
  
  if (caps?.reasoning?.enabled) {
    if (capabilityConstants) {
      capabilityConstants += `\n`;
    }
    capabilityConstants += `\n# Reasoning Configuration Constants\nREASONING_BUDGET_TOKENS = ${caps.reasoning.budgetTokens || 4096}`;
  }

  // Build model block matching Debug
  let modelBlock;
  if (modelProvider === 'bedrock') {
    // Check if model is Nova Lite (doesn't support cache_tools)
    const isNovaLite = modelId && (modelId.toLowerCase().includes('nova-lite') || modelId.toLowerCase().includes('nova_lite'));
    
    // Tool caching: use string value directly (legacy syntax)
    // Nova Lite models don't support cache_tools, so comment it out
    const cacheTools = caps?.toolCaching?.enabled ? 
      (isNovaLite ? 
        `,\n    # cache_tools="${caps.toolCaching.mode || 'default'}"  # Not supported by Nova Lite models` : 
        `,\n    cache_tools="${caps.toolCaching.mode || 'default'}"`) : '';
    // System prompt caching: use cache_prompt parameter (legacy syntax, deprecated but simpler)
    const cachePrompt = caps?.promptCaching?.enabled ? `,\n    cache_prompt="${caps.promptCaching.mode || 'default'}",  # This approach is deprecated` : '';
    const reasoning = caps?.reasoning?.enabled ? ',\n    additional_request_fields={\n        "thinking": {\n            "type": "enabled",\n            "budget_tokens": REASONING_BUDGET_TOKENS\n        }\n    }' : '';
    modelBlock = `BedrockModel(\n    model_id=MODEL_ID,\n    region_name=MODEL_REGION,\n    temperature=MODEL_TEMPERATURE,\n    max_tokens=MODEL_MAX_TOKENS,\n    top_p=MODEL_TOP_P,\n    streaming=MODEL_STREAMING,\n    stop_sequences=MODEL_STOP_SEQUENCES${cachePrompt}${cacheTools}${reasoning}\n)`;
  } else {
    modelBlock = `LiteLLMModel(\n    model=MODEL_ID,\n    temperature=MODEL_TEMPERATURE,\n    max_tokens=MODEL_MAX_TOKENS,\n    top_p=MODEL_TOP_P,\n    stop_sequences=MODEL_STOP_SEQUENCES\n)`;
  }
  
  // System prompt caching: Use legacy cache_prompt parameter in BedrockModel
  const promptCachingEnabled = caps?.promptCaching?.enabled;
  const promptCachingMode = caps?.promptCaching?.mode || 'default';
  
  // Always use simple string format for system prompt
  // Escape quotes in system prompt for inline use
  const escapedPrompt = systemPrompt.replace(/"""/g, '\\"\\"\\"');
  const systemPromptParam = `"""${escapedPrompt}"""`;

  // Helper function to extract function name from tool code
  const extractFunctionName = (code, fallbackName) => {
    if (!code) return fallbackName.replace(/\s+/g, '_').toLowerCase();
    
    // Look for function definition after @tool decorator
    // Pattern: @tool\ndef function_name(...)
    const pattern = /(?:@tool\s*\n)?def\s+(\w+)\s*\(/;
    const match = code.match(pattern);
    
    if (match && match[1]) {
      return match[1];
    }
    
    // Fallback to sanitized name
    return fallbackName.replace(/\s+/g, '_').toLowerCase();
  };

  // Tool imports – strands tools names are used as-is, custom/marketplace are imported from tools.py
  const selectedTools = normalizedAgentData?.selectedTools || [];
  const customToolsRaw = normalizedAgentData?.customTools || [];
  const marketplaceToolsRaw = normalizedAgentData?.marketplaceTools || [];
  
  // Extract actual function names from code (not display names)
  const customToolNames = customToolsRaw.map(t => extractFunctionName(t?.code || '', t?.name || 'custom_tool'));
  const customToolIds = customToolsRaw.map(t => t?.id).filter(Boolean);
  const marketplaceToolNames = marketplaceToolsRaw.map(t => extractFunctionName(t?.code || '', t?.name || 'marketplace_tool'));
  const marketplaceToolIds = marketplaceToolsRaw.map(t => t?.id).filter(Boolean);
  const allCustomMarket = [...customToolNames, ...marketplaceToolNames];

  // Only import strands tools for those not implemented as custom/marketplace
  // Filter out custom tool IDs (typically start with "custom_") and marketplace IDs
  const customMarketSet = new Set([...allCustomMarket, ...customToolIds, ...marketplaceToolIds]);
  const strandsOnly = selectedTools.filter(t => {
    return t && !customMarketSet.has(t) && !t.startsWith('custom_');
  });

  // Include mem0_memory tool when memory provider is mem0
  const memProviderTools = normalizedAgentData?.memory?.provider || 'agentcore';
  const includeMem0Tool = memProviderTools === 'mem0' && (normalizedAgentData?.memory?.mem0Enabled ?? true);
  const mem0Imports = includeMem0Tool ? 'from strands_tools import mem0_memory' : '';

  const strandsImportsLines = [];
  if (strandsOnly.length > 0) strandsImportsLines.push(`from strands_tools import ${strandsOnly.join(', ')}`);
  if (includeMem0Tool) strandsImportsLines.push(mem0Imports);
  const strandsImports = strandsImportsLines.join('\n');

  const toolsPyImports = allCustomMarket.length > 0 ? `from tools.tools import ${allCustomMarket.join(', ')}` : '';

  const toolsListArr = [...strandsOnly, ...allCustomMarket];
  if (includeMem0Tool) toolsListArr.push('mem0_memory');
  
  // Add MCP tools if enabled
  const mcpConfig = normalizedAgentData?.mcp || { enabled: false, clients: [] };
  const enabledMcpClients = (mcpConfig.clients || []).filter(c => c && c.enabled);
  if (mcpConfig.enabled && enabledMcpClients.length > 0) {
    toolsListArr.push('mcp_tools');
  }
  
  const allToolsList = toolsListArr.join(', ');

  // Memory setup (Bedrock AgentCore Memory)
  let memorySetup = '';
  let memoryImports = '';
  let sessionManagerParam = '';
  const memProviderConfig = normalizedAgentData?.memory?.provider || 'agentcore';
  if (normalizedAgentData?.memory?.enabled && memProviderConfig === 'agentcore') {
    const memoryId = normalizedAgentData?.memory?.memoryId || 'default';
    const region = normalizedAgentData?.memory?.region || 'us-east-1';
    const actorConfig = normalizedAgentData?.memory?.actorIdConfig || { mode: 'runtime_dynamic' };
    const sessionConfig = normalizedAgentData?.memory?.sessionIdConfig || { mode: 'runtime_dynamic' };
    
    // Generate actor_id code based on mode
    let actorIdCode = '';
    let needsUuid = false;
    if (actorConfig.mode === 'runtime_dynamic') {
      actorIdCode = 'actor_id  # Pass actor_id at runtime';
    } else if (actorConfig.mode === 'agent_name') {
      actorIdCode = `"${agentName}"  # Use agent name as constant`;
    } else if (actorConfig.mode === 'auto_generate') {
      actorIdCode = 'str(uuid.uuid4())  # Generate UUID automatically';
      needsUuid = true;
    } else {
      actorIdCode = `"${actorConfig.value || agentName}"  # Manual constant`;
    }
    
    // Generate session_id code based on mode
    let sessionIdCode = '';
    if (sessionConfig.mode === 'runtime_dynamic') {
      sessionIdCode = 'session_id  # Pass session_id at runtime';
    } else if (sessionConfig.mode === 'auto_generate') {
      sessionIdCode = 'str(uuid.uuid4())  # Generate new session each run';
      needsUuid = true;
    } else {
      sessionIdCode = `"${sessionConfig.value || 'session-123'}"  # Manual constant`;
    }
    
    // Add uuid import if needed
    if (needsUuid) {
      memoryImports = 'import uuid\n';
    }
    
    memorySetup = `
# AgentCore Memory Setup
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager

# Configure memory
MEM_ID = "${memoryId}"
MEM_REGION = "${region}"
ACTOR_ID = ${actorIdCode}
SESSION_ID = ${sessionIdCode}

agentcore_memory_config = AgentCoreMemoryConfig(
    memory_id=MEM_ID,
    session_id=SESSION_ID,
    actor_id=ACTOR_ID
)

# Create session manager
session_manager = AgentCoreMemorySessionManager(
    agentcore_memory_config,
    region_name=MEM_REGION
)`;
    sessionManagerParam = ',\n        session_manager=session_manager';
  } else if (normalizedAgentData?.memory?.enabled && memProviderConfig === 'mem0') {
    memorySetup = `\n# Mem0 Memory Setup\nfrom strands.memory import Mem0Memory\nmemory = Mem0Memory(\n    memory_id="${normalizedAgentData?.memory?.memoryId || 'default'}",\n    collection_name="${normalizedAgentData?.memory?.collectionName || 'conversations'}"\n)`;
  }

  // Conversation manager setup
  let conversationManagerSetup = '';
  if (normalizedAgentData?.conversationManager?.enabled) {
    const win = normalizedAgentData?.conversationManager?.windowSize || 10;
    conversationManagerSetup = `\n# Conversation Manager\nfrom strands.agent.conversation_manager import SlidingWindowConversationManager\n\nconversation_manager = SlidingWindowConversationManager(\n    window_size=${win}\n)\n`;
  }

  return `"""
${agentName} - Agent Definition
Generated by WeWake Agent Studio
Description: ${normalizedAgentData?.description || 'AI Assistant'}
"""

import os
from strands import Agent, tool
from strands.models import ${providerClass}
${strandsImports}
${toolsPyImports}
${memoryImports}

${memorySetup}

${capabilityConstants}

${conversationManagerSetup}

# Model Configuration Constants
MODEL_ID = "${modelId}"
MODEL_REGION = "${region}"
MODEL_TEMPERATURE = ${temperature}
MODEL_MAX_TOKENS = ${maxTokens}
MODEL_TOP_P = ${topP}
MODEL_STREAMING = ${streaming ? 'True' : 'False'}
MODEL_STOP_SEQUENCES = ${stopSequences ? `['${String(stopSequences).split(',').map(s=>s.trim()).join("', '")}']` : 'None'}

# Model Configuration
model = ${modelBlock}
def create_agent(tools=None):
    agent_tools = [${allToolsList}] if ${allToolsList ? 'True' : 'False'} else []
    if tools:
        agent_tools = tools + agent_tools
    return Agent(
        system_prompt=${systemPromptParam},
        model=model,
        tools=agent_tools${sessionManagerParam}${normalizedAgentData?.conversationManager?.enabled ? ',\n        conversation_manager=conversation_manager' : ''},
        name="${agentName}",
        description="${normalizedAgentData?.description || 'AI Assistant'}"
    )

# Default agent instance (for quick start)
${agentFileName}_agent = create_agent()
`;
}

function generateToolsFile(agentData) {
  const customTools = agentData?.customTools || [];
  const marketplaceTools = agentData?.marketplaceTools || [];

  const customToolsCode = customTools.map(t => t?.code || '').filter(Boolean).join('\n\n');
  const marketplaceToolsCode = marketplaceTools.map(tool => {
    if (tool.code) return `# Marketplace Tool: ${tool.name}\n# This tool is imported from the marketplace\n# Environment variables: ${Object.keys(tool.environmentVariables || {}).join(', ')}\n\n${tool.code}`;
    const fnName = (tool?.name || 'marketplace_tool').replace(/\s+/g, '_').toLowerCase();
    return `# Marketplace Tool: ${tool.name}\n# This tool is imported from the marketplace\n# Environment variables: ${Object.keys(tool.environmentVariables || {}).join(', ')}\n\n@tool\ndef ${fnName}():\n    """${tool.description || 'Marketplace tool'}"""\n    # This is a placeholder for marketplace tool\n    # The actual implementation would be imported from the marketplace\n    return "Marketplace tool placeholder"`;
  }).join('\n\n');

  const hasEnvVars = customTools.some(t => t.environmentVariables && Object.keys(t.environmentVariables).length > 0) ||
                     marketplaceTools.some(t => t.environmentVariables && Object.keys(t.environmentVariables).length > 0);

  // MCP setup (mirror Debug)
  const mcpConfig = agentData?.mcp || { enabled: false, clients: [] };
  const enabledClients = (mcpConfig.clients || []).filter(c => c && c.enabled);
  let mcpSetup = '';
  let mcpToolsSetup = '';
  if (mcpConfig.enabled || enabledClients.length > 0) {
    mcpSetup = `\n# MCP Client Setup\nfrom mcp import StdioServerParameters, stdio_client\nfrom strands.tools.mcp import MCPClient\nfrom utils.mcp_utils import get_all_mcp_tools_from_mcp_client\n`;
    const clientBlocks = enabledClients.map((client, index) => {
      const clientVarName = client.name ? client.name.toLowerCase().replace(/\s+/g, '_') : `mcp_client_${index}`;
      if (client.transportType === 'stdio') {
        const argsList = client.args ? client.args.split(' ').map(a => `"${a}"`).join(', ') : '"awslabs.aws-documentation-mcp-server@latest"';
        return `# Connect to an MCP server using stdio transport\n${clientVarName} = MCPClient(lambda: stdio_client(\n    StdioServerParameters(\n        command="${client.command || 'uvx'}", \n        args=[${argsList}]\n    )\n))`;
      } else if (client.transportType === 'streamable_http') {
        return `# Connect to an MCP server using streamable HTTP transport\nfrom mcp.client.streamable_http import streamablehttp_client\n${clientVarName} = MCPClient(lambda: streamablehttp_client("${client.url || 'http://localhost:8000/mcp'}"))`;
      }
      return '';
    }).filter(Boolean).join('\n\n');
    mcpSetup += `\n${clientBlocks}\n`;

    const clientNames = enabledClients.map((client, index) => (client.name ? client.name.toLowerCase().replace(/\s+/g, '_') : `mcp_client_${index}`)).join(', ');
    const metaRows = enabledClients.map(() => `    {"transport": "stdio"}`).join(',\n');
    mcpToolsSetup = `\n# MCP Tools Setup\n# These tools are discovered from MCP servers at runtime\n\n# Aggregate tools from all enabled clients (stdio)\nmcp_clients = [${clientNames}]\n\n# Placeholder meta (stdio only)\nmcp_client_meta = [\n${metaRows}\n]\n\ndef get_mcp_tools():\n    all_mcp_tools = []\n    for client in mcp_clients:\n        try:\n            with client as stdio_mcp_client:\n                tools = stdio_mcp_client.list_tools_sync()\n                all_mcp_tools.extend(tools)\n        except Exception as e:\n            print(f"Warning: Could not connect to MCP client: {e}")\n    return all_mcp_tools\n\n# Initialize MCP tools (will be populated at runtime)\nmcp_tools = get_mcp_tools()\n`;
  }

  return `from strands import tool${hasEnvVars ? '\nfrom dotenv import load_dotenv' : ''}

${hasEnvVars ? `# Load environment variables\nload_dotenv()\n\n` : ''}${mcpSetup}${mcpToolsSetup}# Custom Tools
# This file contains all custom tools created by the user

${customToolsCode}

# Marketplace Tools
# These tools are imported from the marketplace

${marketplaceToolsCode}`;
}

function generateRequirementsFile(agentData) {
  const base = [
    'strands-agents',
    'strands-agents-builder',
    'python-dotenv>=1.0.0',
    'bedrock-agentcore'  // Always include for AgentCore runtime support
  ];
  const selected = (agentData?.selectedTools || []);
  if (selected.length > 0) {
    base.push(`strands-agents-tools[${selected.join(',')}]`);
  } else {
    base.push('strands-agents-tools[rss]');
  }
  
  // Add Mem0 dependencies when Mem0 memory is enabled
  const memory = agentData?.memory || {};
  const memoryProvider = memory?.provider || 'agentcore';
  if (memoryProvider === 'mem0' && memory?.mem0Enabled) {
    base.push('mem0ai');
    base.push('opensearch-py');
  }
  
  // Add uv package when MCP stdio clients are enabled (uv provides uvx command)
  const mcpConfig = agentData?.mcp || { enabled: false, clients: [] };
  const enabledClients = (mcpConfig.clients || []).filter(c => c && c.enabled);
  const hasMcpStdio = enabledClients.some(c => c.transportType === 'stdio');
  if (hasMcpStdio) {
    base.push('uv');  // uv package provides the uvx command
  }
  
  return base.join('\n');
}

function generateEnvFile(agentData, options = {}) {
  const { isPublic = false } = options;
  const env = [];
  
  // Helper function to sanitize values for public/marketplace
  const sanitizeValue = (varName, value) => {
    if (isPublic) {
      // For public/marketplace, ALWAYS use placeholders for any value that looks like a secret
      // Check if value is already a placeholder
      if (value === '$placeholder' || value === null || value === undefined) {
        return `your_${varName.toLowerCase().replace(/_/g, '_')}_here`;
      }
      // Check if value looks like a real secret (not a placeholder pattern)
      const placeholderPatterns = ['your_', '_here', 'placeholder', 'example', 'default'];
      const isPlaceholder = placeholderPatterns.some(pattern => 
        String(value).toLowerCase().includes(pattern)
      );
      // If it's not a placeholder pattern, it's a real value - sanitize it
      if (!isPlaceholder && value && String(value).trim().length > 0) {
        return `your_${varName.toLowerCase().replace(/_/g, '_')}_here`;
      }
    }
    return value;
  };
  
  // AWS Configuration (always included for Bedrock models)
  const modelProvider = agentData?.modelProvider || 'bedrock';
  if (modelProvider === 'bedrock') {
    env.push('# AWS Configuration');
    env.push('# AWS_ACCESS_KEY_ID=your_aws_access_key_id');
    env.push('# AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key');
    env.push(`# AWS_DEFAULT_REGION=${agentData?.region || 'us-east-1'}`);
    env.push('# AWS_SESSION_TOKEN=your_session_token_if_using_temporary_credentials');
    env.push('');
  }

  // Essential Strands Tools Configuration (always included)
  // These are safe to include as-is (they're not secrets)
  const globalEnv = agentData?.globalEnvVars || {};
  env.push('# Strands Tools Configuration');
  env.push(`BYPASS_TOOL_CONSENT=${globalEnv.BYPASS_TOOL_CONSENT || 'False'}`);
  env.push(`STRANDS_TOOL_CONSOLE_MODE=${globalEnv.STRANDS_TOOL_CONSOLE_MODE || 'disabled'}`);
  env.push(`LOG_LEVEL=${globalEnv.LOG_LEVEL || 'WARNING'}`);
  env.push('');

  // Global env vars (user-defined) - SANITIZE for public
  const globalUserVars = Object.entries(globalEnv).filter(([k]) => 
    !['BYPASS_TOOL_CONSENT', 'STRANDS_TOOL_CONSOLE_MODE', 'LOG_LEVEL'].includes(k)
  );
  if (globalUserVars.length > 0) {
    env.push('# Global Environment Variables');
    globalUserVars.forEach(([k, v]) => { 
      if (v) {
        const sanitized = sanitizeValue(k, v);
        env.push(`${k}=${sanitized}`); 
      }
    });
    env.push('');
  }

  // Tool-specific env vars - check both toolConfigurations and required API keys
  const selected = agentData?.selectedTools || [];
  const toolConfigurations = agentData?.toolConfigurations || {};
  const toolVarsMap = new Map(); // Use Map to avoid duplicates
  const toolSectionsMap = new Map(); // Track which section each var belongs to
  
  // Tool environment variables mapping - API keys and critical credentials
  // These are tools that require external API keys or credentials
  const TOOL_ENV_VARS = {
    'slack': {
      section: 'Slack Configuration',
      vars: ['SLACK_BOT_TOKEN=your_slack_bot_token_here', 'SLACK_CHANNEL=#general']
    },
    'generate_image_stability': {
      section: 'Stability AI Configuration',
      vars: ['STABILITY_API_KEY=your_stability_api_key_here']
    },
    'generate_image': {
      section: 'OpenAI Configuration',
      vars: ['OPENAI_API_KEY=your_openai_api_key_here']
    },
    'speak': {
      section: 'OpenAI Configuration',
      vars: ['OPENAI_API_KEY=your_openai_api_key_here']
    },
    'tavily_search': {
      section: 'Tavily Configuration',
      vars: ['TAVILY_API_KEY=your_tavily_api_key_here']
    },
    'tavily_extract': {
      section: 'Tavily Configuration',
      vars: ['TAVILY_API_KEY=your_tavily_api_key_here']
    },
    'tavily_crawl': {
      section: 'Tavily Configuration',
      vars: ['TAVILY_API_KEY=your_tavily_api_key_here']
    },
    'tavily_map': {
      section: 'Tavily Configuration',
      vars: ['TAVILY_API_KEY=your_tavily_api_key_here']
    },
    'use_aws': {
      section: 'AWS Service Configuration',
      vars: [
        '# Note: AWS credentials are typically set globally above',
        '# Additional AWS service-specific variables can be configured here'
      ]
    },
    'editor': {
      section: 'Editor Configuration',
      vars: ['EDITOR_PATH=your_editor_path_here', 'EDITOR_ARGS=your_editor_args_here']
    }
  };
  
  // Tools that share the same API key (group them together)
  const openaiTools = ['generate_image', 'speak'];
  const tavilyTools = ['tavily_search', 'tavily_extract', 'tavily_crawl', 'tavily_map'];

  // Process each selected tool
  selected.forEach(toolId => {
    // First, check if tool has user-configured env vars from toolConfigurations
    const tc = toolConfigurations[toolId];
    if (tc?.envVars) {
      Object.entries(tc.envVars).forEach(([k, v]) => { 
        // For public config, ALWAYS sanitize values to prevent exposure
        const value = sanitizeValue(k, v);
        if (value && !value.startsWith('#')) {
          toolVarsMap.set(k, value);
          // Track which section this belongs to (if any)
          if (TOOL_ENV_VARS[toolId]) {
            toolSectionsMap.set(k, TOOL_ENV_VARS[toolId].section);
          }
        }
      });
    }
  });

  // Group tools by shared API keys to avoid duplicates
  const openaiToolsSelected = selected.filter(t => openaiTools.includes(t));
  const tavilyToolsSelected = selected.filter(t => tavilyTools.includes(t));
  
  // Add OpenAI API key if any OpenAI tool is selected
  if (openaiToolsSelected.length > 0 && !toolVarsMap.has('OPENAI_API_KEY')) {
    toolVarsMap.set('OPENAI_API_KEY', 'your_openai_api_key_here');
    toolSectionsMap.set('OPENAI_API_KEY', 'OpenAI Configuration');
  }
  
  // Add Tavily API key if any Tavily tool is selected
  if (tavilyToolsSelected.length > 0 && !toolVarsMap.has('TAVILY_API_KEY')) {
    toolVarsMap.set('TAVILY_API_KEY', 'your_tavily_api_key_here');
    toolSectionsMap.set('TAVILY_API_KEY', 'Tavily Configuration');
  }

  // Add other tool-specific required env vars
  selected.forEach(toolId => {
    if (TOOL_ENV_VARS[toolId]) {
      const toolConfig = TOOL_ENV_VARS[toolId];
      toolConfig.vars.forEach(varLine => {
        // Skip comment lines
        if (varLine.trim().startsWith('#')) {
          return;
        }
        const [varName, defaultValue] = varLine.split('=', 2);
        // Only add if not already set by user configuration
        if (!toolVarsMap.has(varName)) {
          toolVarsMap.set(varName, defaultValue || `your_${varName.toLowerCase()}_here`);
          toolSectionsMap.set(varName, toolConfig.section);
        }
      });
    }
  });

  // Group tool vars by section for better organization
  const toolVarsBySection = new Map();
  toolVarsMap.forEach((value, varName) => {
    const section = toolSectionsMap.get(varName) || 'Additional Tool Configuration';
    if (!toolVarsBySection.has(section)) {
      toolVarsBySection.set(section, []);
    }
    toolVarsBySection.get(section).push(`${varName}=${value}`);
  });

  // Add ungrouped tool vars (from user configuration but not in TOOL_ENV_VARS)
  const ungroupedVars = [];
  toolVarsMap.forEach((value, varName) => {
    if (!toolSectionsMap.has(varName)) {
      ungroupedVars.push(`${varName}=${value}`);
    }
  });

  if (toolVarsBySection.size > 0 || ungroupedVars.length > 0) {
    env.push('# Tool-Specific Environment Variables');
    
    // Add grouped vars by section (deduplicate sections)
    const addedSections = new Set();
    toolVarsBySection.forEach((vars, section) => {
      if (!addedSections.has(section)) {
        env.push(`# ${section}`);
        vars.forEach(v => env.push(v));
        env.push('');
        addedSections.add(section);
      }
    });
    
    // Add ungrouped vars
    if (ungroupedVars.length > 0) {
      env.push('# Additional Tool Configuration');
      ungroupedVars.forEach(v => env.push(v));
      env.push('');
    }
  }

  // Custom tools env vars - SANITIZE for public
  const customTools = agentData?.customTools || [];
  const customVars = [];
  customTools.forEach(tool => {
    Object.entries(tool.environmentVariables || {}).forEach(([k, v]) => { 
      if (v) {
        const sanitized = sanitizeValue(k, v);
        customVars.push(`${k}=${sanitized}`); 
      }
    });
  });
  if (customVars.length > 0) {
    env.push('# Custom Tool Environment Variables');
    env.push(...customVars);
    env.push('');
  }

  // Marketplace tools env vars - SANITIZE for public
  const marketplaceTools = agentData?.marketplaceTools || [];
  const marketplaceVars = [];
  marketplaceTools.forEach(tool => {
    Object.entries(tool.environmentVariables || {}).forEach(([k, envVar]) => {
      const value = typeof envVar === 'object' ? envVar.value : envVar;
      if (value) {
        const sanitized = sanitizeValue(k, value);
        marketplaceVars.push(`${k}=${sanitized}`);
      }
    });
  });
  if (marketplaceVars.length > 0) {
    env.push('# Marketplace Tool Environment Variables');
    env.push(...marketplaceVars);
    env.push('');
  }

  // Mem0 environment variables when Mem0 provider is enabled - SANITIZE for public
  if ((agentData?.memory?.provider || 'agentcore') === 'mem0' && agentData?.memory?.mem0Enabled) {
    const mem0EnvVars = agentData?.memory?.mem0EnvVars || {};
    const placeholderConfig = agentData?.memory?.placeholderConfig?.mem0 || {};
    
    env.push('# Mem0 Environment Variables');
    
    // MEM0_API_KEY - ALWAYS sanitize for public
    if (isPublic || placeholderConfig.MEM0_API_KEY) {
      env.push('# MEM0_API_KEY=your_mem0_api_key_here');
    } else if (mem0EnvVars.MEM0_API_KEY) {
      const sanitized = sanitizeValue('MEM0_API_KEY', mem0EnvVars.MEM0_API_KEY);
      env.push(`MEM0_API_KEY=${sanitized}`);
    } else {
      env.push('# MEM0_API_KEY=your_mem0_api_key');
    }
    
    // OPENSEARCH_HOST - ALWAYS sanitize for public
    if (isPublic || placeholderConfig.OPENSEARCH_HOST) {
      env.push('# OPENSEARCH_HOST=your_opensearch_host_here');
    } else if (mem0EnvVars.OPENSEARCH_HOST) {
      const sanitized = sanitizeValue('OPENSEARCH_HOST', mem0EnvVars.OPENSEARCH_HOST);
      env.push(`OPENSEARCH_HOST=${sanitized}`);
    } else {
      env.push('# OPENSEARCH_HOST=your_opensearch_host');
    }
    
    // AWS_REGION (for OpenSearch) - ALWAYS sanitize for public
    if (isPublic || placeholderConfig.AWS_REGION) {
      env.push('# AWS_REGION=your_aws_region_here');
    } else if (mem0EnvVars.AWS_REGION) {
      const sanitized = sanitizeValue('AWS_REGION', mem0EnvVars.AWS_REGION);
      env.push(`AWS_REGION=${sanitized}`);
    } else {
      env.push('# AWS_REGION=us-west-2');
    }
    
    // DEV mode (optional) - safe to include as-is
    if (mem0EnvVars.DEV === 'true') {
      env.push('DEV=true');
    }
    
    env.push('');
  }

  return env.join('\n');
}

function generateMainFile(agentData, agentFileName) {
  const agentName = agentData?.name || 'MyAgent';
  // MCP config
  const mcpConfig = agentData?.mcp || { enabled: false, clients: [] };
  const enabledClients = (mcpConfig.clients || []).filter(c => c && c.enabled);
  const hasMcp = Boolean(mcpConfig?.enabled) || enabledClients.length > 0;
  const mcpClientVarNames = enabledClients.map((client, index) => (
    client.name ? client.name.toLowerCase().replace(/\s+/g, '_') : `mcp_client_${index}`
  ));

  // Generate agent initialization code (shared by both modes)
  const agentInitCode = hasMcp && mcpClientVarNames.length > 0
    ? `# Initialize MCP clients and discover tools
        aggregated_tools = []
        _mcp_context_stack = ExitStack()
        _mcp_context_stack.__enter__()
        try:
${mcpClientVarNames.map(name => `            try:
                stdio_mcp_client = ${name}.__enter__()
                tools = stdio_mcp_client.list_tools_sync()
                aggregated_tools.extend(tools)
            except Exception as e:
                print(f"⚠️ MCP '${name}' unavailable: {e}", file=sys.stderr)`).join('\n')}
            _agent_instance = create_agent(aggregated_tools)
        except Exception:
            if _mcp_context_stack:
                try:
                    _mcp_context_stack.__exit__(None, None, None)
                except Exception:
                    pass
            raise`
    : `_agent_instance = create_agent()`;

  // Generate local CLI code (existing interactive loop)
  const localCliCode = hasMcp && mcpClientVarNames.length > 0
    ? `# Initialize MCP clients and discover tools within active context
        aggregated_tools = []
        with ExitStack() as stack:
${mcpClientVarNames.map(name => `            try:
                stdio_mcp_client = stack.enter_context(${name})
                tools = stdio_mcp_client.list_tools_sync()
                aggregated_tools.extend(tools)
            except Exception as e:
                print(f"⚠️ MCP '${name}' unavailable: {e}")`).join('\n')}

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
                        elif hasattr(event, 'current_tool_use') and getattr(event, 'current_tool_use', {}).get('name'):
                            print(f"🔧 USING TOOL: {event.current_tool_use['name']}")
                    print()
                except KeyboardInterrupt:
                    print("👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"❌ Error: {e}")
                    print("🔄 Please try again.")
                    print()
            return 0`
    : `# Initialize the agent without MCP tools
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
                    elif hasattr(event, 'current_tool_use') and getattr(event, 'current_tool_use', {}).get('name'):
                        print(f"🔧 USING TOOL: {event.current_tool_use['name']}")
                print()
            except KeyboardInterrupt:
                print("👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                print("🔄 Please try again.")
                print()
        return 0`;

  const mcpImports = hasMcp && mcpClientVarNames.length > 0
    ? `\n# Import MCP clients generated in tools.py\nfrom tools.tools import ${mcpClientVarNames.join(', ')}`
    : '';

  return `"""
${agentName} - Main Entry Point
Generated by WeWake Agent Studio
Supports both local CLI and AgentCore runtime deployment
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from contextlib import ExitStack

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
os.environ.setdefault('OTEL_RESOURCE_ATTRIBUTES', 'service.name=${agentName}')
os.environ.setdefault('OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED', 'false')

# Load environment variables
load_dotenv()

# Import the agent factory
from agents.${agentFileName} import create_agent${mcpImports}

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
${hasMcp && mcpClientVarNames.length > 0 ? `        # Initialize MCP clients and discover tools
        aggregated_tools = []
        _mcp_context_stack = ExitStack()
        _mcp_context_stack.__enter__()
        try:
${mcpClientVarNames.map(name => `            try:
                stdio_mcp_client = ${name}.__enter__()
                tools = stdio_mcp_client.list_tools_sync()
                aggregated_tools.extend(tools)
            except Exception as e:
                print(f"⚠️ MCP '${name}' unavailable: {e}", file=sys.stderr)`).join('\n')}
            _agent_instance = create_agent(aggregated_tools)
        except Exception:
            if _mcp_context_stack:
                try:
                    _mcp_context_stack.__exit__(None, None, None)
                except Exception:
                    pass
            raise` : `        _agent_instance = create_agent()`}
    
    return _agent_instance

# AgentCore Runtime Entrypoint
# This entrypoint is called by: agentcore invoke '{"prompt": "Hello"}'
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
            return {"error": str(e)}

# Local CLI Mode
async def main():
    """
    Interactive CLI mode.
    Run with: python main.py
    """
    print("🚀 Starting ${agentName}...")
    
    try:
${localCliCode}
        
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    # Check if running under AgentCore runtime
    # AgentCore uses: agentcore launch --local or agentcore launch
    # This starts the runtime server (app.run()) which listens for invoke requests
    # When using: agentcore invoke '{"prompt": "Hello"}' - it calls the @app.entrypoint function
    if AGENTCORE_AVAILABLE and os.getenv("AGENTCORE_RUNTIME"):
        # Running under AgentCore - start the runtime server (no chat interface)
        app.run()
    else:
        # Running locally with python main.py - start interactive CLI
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
`;
}

function generateIamPy() {
  return `"""
IAM Utilities
Generated by WeWake Agent Studio
"""
# IAM utilities can be added here as needed
`;
}

function generateAuthUtilsPy() {
  return `"""
Authentication Utilities
Generated by WeWake Agent Studio
"""
# Authentication utilities can be added here as needed
`;
}

function generateMcpUtilsFile() {
  return `"""
MCP Utilities
Generated by WeWake Agent Studio
"""
from typing import Any, List
import requests


def get_all_mcp_tools_from_mcp_client(client) -> list:
    """List all tools from an MCP client, following pagination if supported."""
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


def tool_search(gateway_endpoint: str, jwt_token: str, query: str) -> list:
    """Query AgentCore Gateway for tools using a semantic search API.

    This helper expects the Gateway to expose a search endpoint that returns a
    JSON object with a 'tools' list compatible with MCP tool schema.
    """
    headers = {"Authorization": f"Bearer {jwt_token}"}
    url = f"{gateway_endpoint.rstrip('/')}/tools/search"
    try:
        resp = requests.post(url, headers=headers, json={"query": query}, timeout=10)
        resp.raise_for_status()
        data = resp.json() if resp.content else {}
        return data.get("tools", [])
    except Exception as e:
        print(f"Warning: tool_search failed: {e}")
        return []
`;
}

function generateMemoryUtilsFile() {
  return `"""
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
    return str(uuid4())


def resolve_session_id(mode: str, manual_value: str = '', env_var: str = 'SESSION_ID', default_value: str = 'default_session') -> str:
    import os
    if mode == 'runtime_dynamic':
        return os.getenv(env_var, default_value)
    if mode == 'manual_constant':
        return manual_value or default_value
    return str(uuid4())


class MemoryHookProvider(HookProvider):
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
`;
}



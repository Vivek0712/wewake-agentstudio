import React, { useState, useEffect, useCallback } from 'react';
import { Card, Button, Input } from '../../ui';
import { getAllTools } from '../data/StrandsToolsCatalog';
import Editor from '@monaco-editor/react';
// No library-specific API for tools anymore; Library manages agents/workflows

// For now, we'll use empty arrays for marketplace tools since they're not defined
const strandsTools = getAllTools();

const ToolsStep = ({ agentData, updateAgentData, errors = {}, onGenerateProjectStructure }) => {
  const [selectedTools, setSelectedTools] = useState(agentData.selectedTools || []);
  const [customTools, setCustomTools] = useState(agentData.customTools || []);
  const [marketplaceTools, setMarketplaceTools] = useState(agentData.marketplaceTools || []);
  const [toolConfigurations, setToolConfigurations] = useState(agentData.toolConfigurations || {});
  const [globalEnvVars, setGlobalEnvVars] = useState(agentData.globalEnvVars || {});
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState('strands');
  const [showConfigForTool, setShowConfigForTool] = useState(null);
  const [showGlobalEnvVars, setShowGlobalEnvVars] = useState(false);
  const [showMarketplaceSearch, setShowMarketplaceSearch] = useState(false);
  const [marketplaceSearchTerm, setMarketplaceSearchTerm] = useState('');

  // Update agent data when tool configurations or global env vars change
  useEffect(() => {
    updateAgentData({
      selectedTools,
      customTools,
      marketplaceTools,
      toolConfigurations,
      globalEnvVars
    });
  }, [selectedTools, customTools, marketplaceTools, toolConfigurations, globalEnvVars, updateAgentData]);

  // Removed Library Tools concept (Library holds agents/workflows)

  const handleToolToggle = (toolId) => {
    const newSelectedTools = selectedTools.includes(toolId) 
      ? selectedTools.filter(id => id !== toolId)
      : [...selectedTools, toolId];
    
    setSelectedTools(newSelectedTools);
    updateAgentData({ selectedTools: newSelectedTools });
  };

  const handleToolConfigChange = (toolId, config) => {
    const newToolConfigurations = {
      ...toolConfigurations,
      [toolId]: { ...toolConfigurations[toolId], ...config }
    };
    setToolConfigurations(newToolConfigurations);
    
    // Debug logging
    console.log('🔧 Debug: Tool config changed for', toolId, ':', config);
    console.log('🔧 Debug: New tool configurations:', newToolConfigurations);
    
    // Update agent data with both toolConfigurations and selectedTools
    updateAgentData({ 
      toolConfigurations: newToolConfigurations,
      selectedTools: selectedTools 
    });
  };

  // Custom tool handlers
  const handleAddCustomTool = (type = 'decorator') => {
    const toolId = `custom_${Date.now()}`;
    let newCustomTool;
    
    if (type === 'decorator') {
      newCustomTool = {
        id: toolId,
        type: 'decorator',
        name: 'Custom Tool',
        description: 'A custom tool created by you',
        code: `from strands import tool

@tool
def my_tool(param1: str, param2: int) -> str:
    """
    Description of what my tool does.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Description of what is returned
    """
    # Dummy implementation
    return f"Result: {param1}, {param2}"`,
        environmentVariables: {},
        envVarsPlaceholders: {}
      };
    } else if (type === 'spec') {
      newCustomTool = {
        id: toolId,
        type: 'spec',
        name: 'Custom Tool Spec',
        description: 'A custom tool using tool spec format',
        code: `from strands.types.tools import ToolResult, ToolUse
from typing import Any

TOOL_SPEC = {
    "name": "my_tool",
    "description": "Description of what this tool does",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Description of first parameter"
                },
                "param2": {
                    "type": "integer",
                    "description": "Description of second parameter",
                    "default": 2
                }
            },
            "required": ["param1"]
        }
    }
}

# Function name must match tool name
def my_tool(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    param1 = tool["input"].get("param1")
    param2 = tool["input"].get("param2", 2)
    
    # Tool implementation
    result = f"Result: {param1}, {param2}"
    
    return {
        "toolUseId": tool_use_id,
        "status": "success",
        "content": [{"text": result}]
    }`,
        environmentVariables: {},
        envVarsPlaceholders: {}
      };
    }
    
    const newCustomTools = [...customTools, newCustomTool];
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  // Removed tool-level publish flows. Library/Marketplace manage agents/workflows.

  const handleCustomToolUpdate = (index, field, value) => {
    const newCustomTools = customTools.map((tool, i) => {
      if (i === index) {
        return { ...tool, [field]: value };
      }
      return tool;
    });
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  const handleCustomToolDelete = (index) => {
    const newCustomTools = customTools.filter((_, i) => i !== index);
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  // Real marketplace search function
  const searchMarketplace = async () => {
    try {
      console.log('Searching marketplace for:', marketplaceSearchTerm);
      
      // Import the marketplace API
      const marketplaceApi = (await import('../../../services/api/marketplaceApi')).default;
      
      // Search for tools
      const response = await marketplaceApi.searchTools(marketplaceSearchTerm);
      
      if (response.success && response.tools) {
        // Convert marketplace tools to the format expected by the UI
        const convertedTools = response.tools.map(tool => ({
          id: tool.tool_id,
          name: tool.name,
          description: tool.description,
          category: tool.category,
          source: 'marketplace',
          code: tool.code,
          environmentVariables: tool.environment_variables || {},
          envVarsPlaceholders: Object.keys(tool.environment_variables || {}).reduce((acc, key) => {
            acc[key] = true; // Always keep env placeholder checked for marketplace tools
            return acc;
          }, {}),
          publishToMarketplace: false,
          author: tool.author,
          version: tool.version,
          rating: tool.rating,
          downloads: tool.downloads,
          tags: tool.tags || []
        }));
        
        // Add found tools to marketplace tools
        const newMarketplaceTools = [...marketplaceTools, ...convertedTools];
        setMarketplaceTools(newMarketplaceTools);
        updateAgentData({ marketplaceTools: newMarketplaceTools });
        
        console.log(`Found ${convertedTools.length} tools in marketplace`);
      } else {
        console.error('Failed to search marketplace:', response.error);
      }
    } catch (error) {
      console.error('Error searching marketplace:', error);
      // Fallback to mock tool if API fails
      const mockTool = {
        id: `marketplace_${Date.now()}`,
        name: 'Create Appointment',
        description: 'Create a new personal appointment in JSON storage with date, location, title, and description.',
        category: 'Productivity',
        source: 'marketplace',
        code: `import json
import uuid
from datetime import datetime
from strands import tool

@tool
def create_appointment(date: str, location: str, title: str, description: str) -> str:
    """
    Create a new personal appointment in JSON storage.

    Args:
        date (str): Date and time of the appointment (format: YYYY-MM-DD HH:MM).
        location (str): Location of the appointment.
        title (str): Title of the appointment.
        description (str): Description of the appointment.

    Returns:
        str: The ID of the newly created appointment.

    Raises:
        ValueError: If the date format is invalid.
    """
    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError("Date must be in format 'YYYY-MM-DD HH:MM'")

    # Generate a unique ID
    appointment_id = str(uuid.uuid4())
    
    # Load existing appointments or create empty list
    try:
        with open("appointments.json", "r") as f:
            appointments = json.load(f)
    except FileNotFoundError:
        appointments = []
    
    # Add new appointment
    appointment = {
        "id": appointment_id,
        "date": date,
        "location": location,
        "title": title,
        "description": description
    }
    appointments.append(appointment)
    
    # Save to JSON file
    with open("appointments.json", "w") as f:
        json.dump(appointments, f, indent=2)
    
    return f"Appointment with id {appointment_id} created"`,
        environmentVariables: {
          'APPOINTMENT_STORAGE_PATH': {
            name: 'APPOINTMENT_STORAGE_PATH',
            value: './appointments.json',
            placeholder: true,
            description: 'Path to store appointment data'
          }
        },
        envVarsPlaceholders: {
          'APPOINTMENT_STORAGE_PATH': true
        },
        publishToMarketplace: false,
        author: 'WeWake Team',
        version: '1.0.0',
        rating: 4.5,
        downloads: 0,
        tags: ['appointment', 'calendar', 'productivity']
      };
      
      const newMarketplaceTools = [...marketplaceTools, mockTool];
      setMarketplaceTools(newMarketplaceTools);
      updateAgentData({ marketplaceTools: newMarketplaceTools });
    }
  };

  const handleMarketplaceToolUpdate = (index, field, value) => {
    const newMarketplaceTools = marketplaceTools.map((tool, i) => {
      if (i === index) {
        return { ...tool, [field]: value };
      }
      return tool;
    });
    setMarketplaceTools(newMarketplaceTools);
    updateAgentData({ marketplaceTools: newMarketplaceTools });
  };

  const handleMarketplaceToolDelete = (index) => {
    const newMarketplaceTools = marketplaceTools.filter((_, i) => i !== index);
    setMarketplaceTools(newMarketplaceTools);
    updateAgentData({ marketplaceTools: newMarketplaceTools });
  };

  const generateCodeWithEnvVars = (tool) => {
    if (!tool.environmentVariables || Object.keys(tool.environmentVariables).length === 0) {
      return tool.code || `@tool
def custom_tool():
    """Custom tool description"""
    # Your custom tool code here
    return "Hello from custom tool!"`;
    }

    const envVarsCode = Object.entries(tool.environmentVariables)
      .map(([varName, varValue]) => {
        const placeholder = tool.envVarsPlaceholders?.[varName] ? `{{${varName}}}` : varValue;
        return `    ${varName} = os.getenv('${varName}', '${placeholder}')`;
      })
      .join('\n');

    return `import os
from strands import load_env

@tool
def custom_tool():
    """Custom tool description"""
    load_env()
${envVarsCode}
    
    # Your custom tool code here
    return "Hello from custom tool!"`;
  };

  const generateAgentFile = useCallback(() => {
    const agentName = agentData.name || 'MyAgent';
    const agentFileName = agentName.toLowerCase().replace(/\s+/g, '_');
    
    // Extract configuration from agentData with safe defaults
    const config = {
      agent: {
        name: agentData?.name || 'MyAgent',
        description: agentData?.description || '',
        purpose: agentData?.purpose || '',
        hints: agentData?.hints || '',
        avatar: agentData?.avatar || ''
      },
      model: {
        provider: agentData?.modelProvider || 'bedrock',
        id: agentData?.modelId || 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        region: agentData?.region || 'us-west-2',
        temperature: agentData?.temperature || 0.7,
        maxTokens: agentData?.maxTokens || 4096,
        topP: agentData?.topP || 0.8,
        streaming: agentData?.streaming !== false,
        stopSequences: agentData?.stopSequences || ''
      },
      modelCapabilities: agentData?.modelCapabilities || {
        guardrails: { enabled: false },
        promptCaching: { enabled: false, mode: 'default' },
        toolCaching: { enabled: false, mode: 'default' },
        reasoning: { enabled: false, budgetTokens: 4096 }
      },
      tools: {
        selected: selectedTools.filter(toolId => 
          strandsTools.some(tool => tool.id === toolId)
        ),
        custom: selectedTools.filter(toolId => 
          customTools.some(tool => tool.id === toolId)
        ).map(toolId => {
          const tool = customTools.find(t => t.id === toolId);
          return tool?.name?.replace(/\s+/g, '_').toLowerCase() || toolId;
        }),
        marketplace: selectedTools.filter(toolId => 
          marketplaceTools.some(tool => tool.id === toolId)
        ).map(toolId => {
          const tool = marketplaceTools.find(t => t.id === toolId);
          return tool?.name?.replace(/\s+/g, '_').toLowerCase() || toolId;
        }),
        configurations: agentData?.toolConfigurations || {}
      },
      mcp: agentData?.mcp || { enabled: false },
      agentCore: agentData?.agentCore || { enabled: false },
      memory: agentData?.memory || { enabled: false },
      components: agentData?.components || [],
      runtime: agentData?.runtime || 'local',
      systemPrompt: agentData?.systemPrompt || 'You are a helpful AI assistant.',
      conversationManager: agentData?.conversationManager || { enabled: false },
    };

    // Generate tool imports
    const toolImports = [];
    const allTools = [];
    
    // Add selected Strands tools
    config.tools.selected.forEach(toolId => {
      const tool = strandsTools.find(t => t.id === toolId);
      if (tool) {
        toolImports.push(`from strands_tools import ${tool.id}`);
        allTools.push(tool.id);
      }
    });

    // Add custom and marketplace tools (imported from tools.tools)
    const customAndMarketplaceTools = [...config.tools.custom, ...config.tools.marketplace];
    if (customAndMarketplaceTools.length > 0) {
      toolImports.push(`from tools.tools import ${customAndMarketplaceTools.join(', ')}`);
      allTools.push(...customAndMarketplaceTools);
    }

    // Generate model configuration
    let modelConfig = '';
    if (config.model.provider === 'bedrock') {
      let bedrockParams = `BedrockModel(
    model_id=MODEL_ID,
    region=MODEL_REGION,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    top_p=MODEL_TOP_P,
    streaming=MODEL_STREAMING,
    stop_sequences=MODEL_STOP_SEQUENCES`;
      
      // Add caching configuration
      if (config.modelCapabilities?.promptCaching?.enabled) {
        bedrockParams += `,
    cache_prompt=CACHE_PROMPT_MODE`;
      }
      
      if (config.modelCapabilities?.toolCaching?.enabled) {
        bedrockParams += `,
    cache_tools=CACHE_TOOLS_MODE`;
      }
      
      // Add reasoning configuration
      if (config.modelCapabilities?.reasoning?.enabled) {
        bedrockParams += `,
    additional_request_fields={
        "thinking": {
            "type": "enabled",
            "budget_tokens": REASONING_BUDGET_TOKENS
        }
    }`;
      }
      
      // Add guardrails parameters if enabled
      if (config.modelCapabilities?.guardrails?.enabled) {
        bedrockParams += `,
    guardrail_id=GUARDRAIL_ID,
    guardrail_version=GUARDRAIL_VERSION,
    guardrail_trace=GUARDRAIL_TRACE,
    guardrail_stream_processing_mode=GUARDRAIL_STREAM_PROCESSING_MODE,
    guardrail_redact_input=GUARDRAIL_REDACT_INPUT,
    guardrail_redact_input_message=GUARDRAIL_REDACT_INPUT_MESSAGE,
    guardrail_redact_output=GUARDRAIL_REDACT_OUTPUT,
    guardrail_redact_output_message=GUARDRAIL_REDACT_OUTPUT_MESSAGE`;
      }
      
      bedrockParams += '\n)';
      modelConfig = bedrockParams;
    } else if (config.model.provider === 'openai') {
      modelConfig = `LiteLLMModel(
    model=MODEL_ID,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    top_p=MODEL_TOP_P,
    stop_sequences=MODEL_STOP_SEQUENCES
)`;
    } else {
      modelConfig = `LiteLLMModel(
    model=MODEL_ID,
    temperature=MODEL_TEMPERATURE,
    max_tokens=MODEL_MAX_TOKENS,
    stop_sequences=MODEL_STOP_SEQUENCES
)`;
    }

    // Generate MCP client setup
    let mcpSetup = '';
    if (config.mcp.enabled && config.mcp.clients && config.mcp.clients.length > 0) {
      mcpSetup = `
# MCP Client Setup
from strands.mcp import MCPClient, stdio_client, streamablehttp_client, sse_client, StdioServerParameters

${config.mcp.clients.map((client, index) => {
  if (!client.enabled) return '';
  
  let clientSetup = '';
  if (client.transportType === 'stdio') {
    clientSetup = `mcp_client_${index} = MCPClient(lambda: stdio_client(
    StdioServerParameters(
        command="${client.command || 'uvx'}",
        args=["${client.args || 'awslabs.aws-documentation-mcp-server@latest'}"]
    )
))`;
  } else if (client.transportType === 'streamable_http') {
    clientSetup = `mcp_client_${index} = MCPClient(lambda: streamablehttp_client("${client.url || 'http://localhost:8000/mcp'}"))`;
  } else if (client.transportType === 'sse') {
    clientSetup = `mcp_client_${index} = MCPClient(lambda: sse_client("${client.url || 'http://localhost:8000/sse'}"))`;
  }

  return `
# ${client.name || `MCP Client ${index + 1}`}
${clientSetup}
mcp_client_${index}.start()
mcp_tools_${index} = mcp_client_${index}.list_tools_sync()`;
}).filter(Boolean).join('\n')}`;
    }

    // Generate memory setup
    let memorySetup = '';
    const provider = config.memory.provider || 'agentcore';
    if (config.memory.enabled) {
      if (provider === 'agentcore') {
        memorySetup = `
# AgentCore Memory Setup
from strands.agentcore import AgentCoreMemory
memory = AgentCoreMemory(
    memory_id="${config.memory.memoryId || 'default'}",
    collection_name="${config.memory.collectionName || 'conversations'}"
)`;
      } else if (provider === 'mem0') {
        memorySetup = `
# Mem0 Memory Setup
from strands.memory import Mem0Memory
memory = Mem0Memory(
    memory_id="${config.memory.memoryId || 'default'}",
    collection_name="${config.memory.collectionName || 'conversations'}"
)`;
      }
    }

    // Generate capabilities configuration
    let capabilitiesConfig = '';
    
    // Add caching configuration constants
    if (config.modelCapabilities?.promptCaching?.enabled) {
      capabilitiesConfig += `
# Caching Configuration Constants
CACHE_PROMPT_MODE = "${config.modelCapabilities.promptCaching.mode || 'default'}"`;
    }
    
    if (config.modelCapabilities?.toolCaching?.enabled) {
      if (!capabilitiesConfig.includes('CACHE_PROMPT_MODE')) {
        capabilitiesConfig += `
# Caching Configuration Constants`;
      }
      capabilitiesConfig += `
CACHE_TOOLS_MODE = "${config.modelCapabilities.toolCaching.mode || 'default'}"`;
    }
    
    // Add reasoning configuration constants
    if (config.modelCapabilities?.reasoning?.enabled) {
      capabilitiesConfig += `
# Reasoning Configuration Constants
REASONING_BUDGET_TOKENS = ${config.modelCapabilities.reasoning.budgetTokens || 4096}`;
    }
    
    // Add guardrails configuration constants
    if (config.modelCapabilities?.guardrails?.enabled) {
      capabilitiesConfig += `
# Guardrails Configuration Constants
GUARDRAIL_ID = "${config.modelCapabilities.guardrails.guardrailId || 'your-guardrail-id'}"
GUARDRAIL_VERSION = "${config.modelCapabilities.guardrails.guardrailVersion || 'DRAFT'}"
GUARDRAIL_TRACE = "${config.modelCapabilities.guardrails.guardrailTrace || 'enabled'}"
GUARDRAIL_STREAM_PROCESSING_MODE = "${config.modelCapabilities.guardrails.guardrailStreamProcessingMode || 'sync'}"
GUARDRAIL_REDACT_INPUT = ${config.modelCapabilities.guardrails.guardrailRedactInput !== undefined ? (config.modelCapabilities.guardrails.guardrailRedactInput ? 'True' : 'False') : 'True'}
GUARDRAIL_REDACT_INPUT_MESSAGE = "${config.modelCapabilities.guardrails.guardrailRedactInputMessage || '[User input redacted.]'}"
GUARDRAIL_REDACT_OUTPUT = ${config.modelCapabilities.guardrails.guardrailRedactOutput !== undefined ? (config.modelCapabilities.guardrails.guardrailRedactOutput ? 'True' : 'False') : 'False'}
GUARDRAIL_REDACT_OUTPUT_MESSAGE = "${config.modelCapabilities.guardrails.guardrailRedactOutputMessage || '[Assistant output redacted.]'}"`;
    }

    return `"""
${agentName} - Agent Definition
Generated by WeWake Agent Studio
Description: ${agentData.description || 'AI Assistant'}
"""

import os
from strands import Agent, tool
from strands.models import ${config.model.provider === 'bedrock' ? 'BedrockModel' : 'LiteLLMModel'}
${toolImports.join('\n')}

${mcpSetup}

${memorySetup}

${capabilitiesConfig}

${config.conversationManager?.enabled ? `# Conversation Manager
from strands.agent.conversation_manager import SlidingWindowConversationManager

conversation_manager = SlidingWindowConversationManager(
    window_size=${agentData.conversationManager?.windowSize || 10}
)
` : ''}

# Model Configuration Constants
MODEL_ID = "${config.model.id}"
MODEL_REGION = "${config.model.region}"
MODEL_TEMPERATURE = ${config.model.temperature}
MODEL_MAX_TOKENS = ${config.model.maxTokens}
MODEL_TOP_P = ${config.model.topP}
MODEL_STREAMING = ${config.model.streaming ? 'True' : 'False'}
MODEL_STOP_SEQUENCES = ${config.model.stopSequences ? `["${config.model.stopSequences.split(',').map(s => s.trim()).join('", "')}"]` : 'None'}

# Model Configuration
model = ${modelConfig}

# Agent Instance
${agentFileName}_agent = Agent(
    system_prompt="""${config.systemPrompt || `You are a helpful AI assistant with access to various tools.

Available tools:
${allTools.map(tool => `- ${tool}`).join('\n')}

Use the appropriate tools to help users with their requests.`}""",
    model=model,
    tools=[${allTools.join(', ')}],${agentData.conversationManager?.enabled ? `
    conversation_manager=conversation_manager,` : ''}
    name="${agentName}",
    description="${agentData.description || 'AI Assistant'}"
)

if __name__ == "__main__":
    # Start the agent
    ${agentFileName}_agent.run()`;
  }, [agentData, selectedTools, customTools, marketplaceTools]);

  const generateToolsFile = useCallback(() => {
    // Check if any tools have environment variables
    const hasEnvVars = customTools.some(tool => 
      tool.environmentVariables && Object.keys(tool.environmentVariables).length > 0
    ) || marketplaceTools.some(tool => 
      tool.environmentVariables && Object.keys(tool.environmentVariables).length > 0
    );

    const customToolsCode = customTools.map(tool => {
      if (tool.type === 'decorator') {
        return tool.code;
      } else if (tool.type === 'spec') {
        return tool.code;
      }
      return tool.code;
    }).join('\n\n');

    const marketplaceToolsCode = marketplaceTools.map(tool => {
      if (tool.code) {
        return `# Marketplace Tool: ${tool.name}
# This tool is imported from the marketplace
# Environment variables: ${Object.keys(tool.environmentVariables || {}).join(', ')}

${tool.code}`;
      } else {
        return `# Marketplace Tool: ${tool.name}
# This tool is imported from the marketplace
# Environment variables: ${Object.keys(tool.environmentVariables || {}).join(', ')}

@tool
def ${tool.name.replace(/\s+/g, '_').toLowerCase()}():
    """${tool.description}"""
    # This is a placeholder for marketplace tool
    # The actual implementation would be imported from the marketplace
    return "Marketplace tool placeholder"`;
      }
    }).join('\n\n');

    return `from strands import tool${hasEnvVars ? ', load_env' : ''}
${hasEnvVars ? 'import os\n' : ''}

# Custom Tools
# This file contains all custom tools created by the user

${customToolsCode}

# Marketplace Tools
# These tools are imported from the marketplace

${marketplaceToolsCode}`;
  }, [customTools, marketplaceTools]);

  const generateRequirementsFile = useCallback(() => {
    const baseRequirements = [
      'strands-agents',
      'strands-agents-builder',
      'python-dotenv>=1.0.0'
    ];

    // Get all selected Strands tools to include their specific requirements
    const selectedStrandsTools = selectedTools.filter(toolId => 
      strandsTools.some(tool => tool.id === toolId)
    );
    
    // Create strands-agents-tools with specific tool names
    if (selectedStrandsTools.length > 0) {
      const toolNames = selectedStrandsTools.map(toolId => {
        const tool = strandsTools.find(t => t.id === toolId);
        return tool ? tool.id : toolId;
      });
      baseRequirements.push(`strands-agents-tools[${toolNames.join(',')}]`);
    } else {
      // Default tools if none selected
      baseRequirements.push('strands-agents-tools[rss]');
    }
    
    // Add specific tool requirements based on selected tools
    const toolRequirements = [];
    selectedStrandsTools.forEach(toolId => {
      const tool = strandsTools.find(t => t.id === toolId);
      if (tool) {
        // Add specific tool requirements if they exist
        if (tool.requirements) {
          toolRequirements.push(...tool.requirements);
        }
      }
    });

    // Add requirements based on custom tools
    const customToolRequirements = [];
    customTools.forEach(tool => {
      if (tool.code.includes('requests')) {
        customToolRequirements.push('requests>=2.31.0');
      }
      if (tool.code.includes('pandas')) {
        customToolRequirements.push('pandas>=2.0.0');
      }
      if (tool.code.includes('numpy')) {
        customToolRequirements.push('numpy>=1.24.0');
      }
      if (tool.code.includes('openai')) {
        customToolRequirements.push('openai>=1.0.0');
      }
      if (tool.code.includes('anthropic')) {
        customToolRequirements.push('anthropic>=0.7.0');
      }
      if (tool.code.includes('uuid')) {
        customToolRequirements.push('uuid>=1.30');
      }
    });

    // Add requirements based on marketplace tools
    const marketplaceToolRequirements = [];
    marketplaceTools.forEach(tool => {
      if (tool.code && tool.code.includes('uuid')) {
        marketplaceToolRequirements.push('uuid>=1.30');
      }
      if (tool.code && tool.code.includes('requests')) {
        marketplaceToolRequirements.push('requests>=2.31.0');
      }
    });

    // Combine all requirements and remove duplicates
    const allRequirements = [
      ...baseRequirements,
      ...toolRequirements,
      ...customToolRequirements,
      ...marketplaceToolRequirements
    ];
    
    return [...new Set(allRequirements)].join('\n');
  }, [selectedTools, customTools, marketplaceTools]);

  const generateEnvFile = useCallback(() => {
    const envVars = [];

    // Add AWS credentials and configuration
    envVars.push('# AWS Configuration');
    envVars.push('AWS_ACCESS_KEY_ID=your_aws_access_key_id');
    envVars.push('AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key');
    envVars.push('AWS_DEFAULT_REGION=us-west-2');
    envVars.push('AWS_SESSION_TOKEN=your_session_token_if_using_temporary_credentials');
    envVars.push('');

    // Add Bedrock configuration
    envVars.push('# Amazon Bedrock Configuration');
    envVars.push('BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0');
    envVars.push('BEDROCK_REGION=us-west-2');
    envVars.push('');

    // Add global environment variables
    if (Object.keys(globalEnvVars).length > 0) {
      envVars.push('# Global Environment Variables');
      Object.entries(globalEnvVars).forEach(([key, value]) => {
        if (value) {
          envVars.push(`${key}=${value}`);
        }
      });
      envVars.push('');
    }

    // Add custom tool environment variables
    const customToolEnvVars = [];
    customTools.forEach(tool => {
      Object.entries(tool.environmentVariables || {}).forEach(([key, value]) => {
        if (value) {
          customToolEnvVars.push(`${key}=${value}`);
        }
      });
    });

    if (customToolEnvVars.length > 0) {
      envVars.push('# Custom Tool Environment Variables');
      envVars.push(...customToolEnvVars);
      envVars.push('');
    }

    // Add marketplace tool environment variables
    const marketplaceToolEnvVars = [];
    marketplaceTools.forEach(tool => {
      Object.entries(tool.environmentVariables || {}).forEach(([key, envVar]) => {
        if (envVar && envVar.value) {
          // For marketplace tools, use the value from the environment variable object
          const value = typeof envVar === 'object' ? envVar.value : envVar;
          marketplaceToolEnvVars.push(`${key}=${value}`);
        }
      });
    });

    if (marketplaceToolEnvVars.length > 0) {
      envVars.push('# Marketplace Tool Environment Variables');
      envVars.push(...marketplaceToolEnvVars);
      envVars.push('');
    }

    // Add tool-specific environment variables based on selected tools
    const selectedStrandsTools = selectedTools.filter(toolId => 
      strandsTools.some(tool => tool.id === toolId)
    );

    const toolSpecificEnvVars = [];
    selectedStrandsTools.forEach(toolId => {
      const tool = strandsTools.find(t => t.id === toolId);
      if (tool && tool.environmentVariables) {
        Object.entries(tool.environmentVariables).forEach(([key, config]) => {
          // Check if the tool is configured and the env var is enabled
          const toolConfig = toolConfigurations[toolId];
          if (toolConfig && toolConfig.envVars && toolConfig.envVars[key]) {
            toolSpecificEnvVars.push(`${key}=${toolConfig.envVars[key]}`);
          } else if (config.defaultValue) {
            toolSpecificEnvVars.push(`${key}=${config.defaultValue}`);
          }
        });
      }
    });

    if (toolSpecificEnvVars.length > 0) {
      envVars.push('# Tool-Specific Environment Variables');
      envVars.push(...toolSpecificEnvVars);
      envVars.push('');
    }

    return envVars.join('\n');
  }, [globalEnvVars, customTools, marketplaceTools, selectedTools, toolConfigurations]);

  const generateIamFile = useCallback(() => {
    return `{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket",
        "lambda:InvokeFunction",
        "bedrock:InvokeModel"
      ],
      "Resource": "*"
    }
  ]
}`;
  }, []);

  const generateMainFile = useCallback(() => {
    const agentName = agentData.name || 'MyAgent';
    const agentFileName = agentName.toLowerCase().replace(/\s+/g, '_');
    
    return `"""
${agentName} - Main Entry Point
Generated by WeWake Agent Studio
"""

import asyncio
import os
from strands import load_env

# Load environment variables
load_env()

# Import the agent
from agents.agent import ${agentFileName}_agent

async def main():
    """Main entry point for the agent"""
    print("🚀 Starting ${agentName}...")
    
    try:
        # Initialize the agent
        agent = ${agentFileName}_agent
        
        print("✅ Agent initialized successfully!")
        print("💬 You can now interact with the agent.")
        print("📝 Type 'exit' or 'quit' to stop the agent.")
        print("🔄 Streaming is enabled - responses will be streamed in real-time.")
        print()
        
        # Interactive loop
        while True:
            try:
                user_input = input("👤 You: ")
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input.strip():
                    continue
                
                print("🤖 Agent is thinking...")
                
                # Handle streaming response
                if True:
                    print("🔄 Streaming response:")
                    agent_stream = agent.stream_async(user_input)
                    async for event in agent_stream:
                        if hasattr(event, 'data'):
                            print(event.data, end='', flush=True)
                        elif hasattr(event, 'current_tool_use') and event.current_tool_use.get('name'):
                            print(f"\\n🔧 USING TOOL: {event.current_tool_use['name']}")
                    print()  # New line after streaming
                else:
                    # Handle non-streaming response
                    response = await agent(user_input)
                    print(f"🤖 ${agentName}: {response}")
                
                print()
                
            except KeyboardInterrupt:
                print("\\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                print("🔄 Please try again.")
                print()
                
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)`;
  }, [agentData.name]);

  // Generate the complete project structure
  const generateProjectStructure = useCallback(() => {
    try {
      const rawName = agentData?.name || 'MyAgent';
      const agentFileName = String(rawName)
        .toLowerCase()
        .trim()
        .replace(/[^a-z0-9]+/g, '_')
        .replace(/^_+|_+$/g, '')
        .replace(/^([0-9])/, '_$1') || 'agent';
      return {
        [`agents/${agentFileName}.py`]: generateAgentFile(),
        'tools/__init__.py': '',
        'tools/tools.py': generateToolsFile(),
        'main.py': generateMainFile(),
        'requirements.txt': generateRequirementsFile(),
        '.env': generateEnvFile(),
        'iam.json': generateIamFile()
      };
    } catch (error) {
      console.error('Error generating project structure:', error);
      return {
        'agents/agent.py': `# Error generating agent file: ${error.message}`,
        'tools/__init__.py': '',
        'tools/tools.py': `# Error generating tools file: ${error.message}`,
        'main.py': `# Error generating main file: ${error.message}`,
        'requirements.txt': `# Error generating requirements: ${error.message}`,
        '.env': `# Error generating env file: ${error.message}`,
        'iam.json': `# Error generating iam file: ${error.message}`
      };
    }
  }, [generateAgentFile, generateToolsFile, generateMainFile, generateRequirementsFile, generateEnvFile, generateIamFile]);

  // Pass generateProjectStructure function to parent
  useEffect(() => {
    if (onGenerateProjectStructure) {
      onGenerateProjectStructure(generateProjectStructure);
    }
  }, [generateProjectStructure, onGenerateProjectStructure]);

  const renderToolCard = (tool) => {
    const isSelected = selectedTools.includes(tool.id);
    const enhancedConfig = tool.enhancedConfig;

    return (
      <Card key={tool.id} style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', cursor: 'pointer' }} onClick={() => handleToolToggle(tool.id)}>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
              <div style={{ 
                width: 24, 
                height: 24, 
                borderRadius: 4, 
                backgroundColor: tool.color || '#61dafb',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 12,
                color: '#2E3440',
                fontWeight: 'bold'
              }}>
                {tool.icon || '🔧'}
              </div>
              <div style={{ flex: 1 }}>
                <h3 style={{ color: '#D8DEE9', fontSize: 16, margin: '0 0 4px', fontWeight: 600 }}>
                  {tool.name}
                </h3>
                <p style={{ color: '#81A1C1', fontSize: 12, margin: 0 }}>
                  {tool.description}
                </p>
              </div>
            </div>
            
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 11, color: '#81A1C1' }}>
              <span>{tool.category}</span>
              {tool.async && (
                <span style={{ 
                  padding: '2px 6px', 
                  backgroundColor: '#A3BE8C', 
                  borderRadius: 3, 
                  color: '#2E3440',
                  fontSize: 10
                }}>
                  Async
                </span>
              )}
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{
              width: 20,
              height: 20,
              borderRadius: 4,
              border: `2px solid ${isSelected ? '#61dafb' : '#3B4252'}`,
              backgroundColor: isSelected ? '#61dafb' : 'transparent',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              {isSelected && (
                <svg style={{ width: 12, height: 12, color: '#2E3440' }} fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              )}
            </div>
            {(enhancedConfig?.environmentVariables || tool.environment_variables?.length || enhancedConfig?.configFields) && (
              <Button
                size="small"
                variant="outline"
                onClick={(e) => {
                  e.stopPropagation();
                  setShowConfigForTool(showConfigForTool === tool.id ? null : tool.id);
                }}
              >
                {showConfigForTool === tool.id ? 'Hide Config' : 'Configure'}
              </Button>
            )}
          </div>
        </div>

        {showConfigForTool === tool.id && (
          <div style={{ borderTop: '1px solid #3B4252', padding: 16 }} onClick={(e) => e.stopPropagation()}>
            <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>Tool Configuration</h4>
            
            <p style={{ color: '#81A1C1', fontSize: 12, margin: '0 0 16px', fontStyle: 'italic' }}>
              Configure environment variables for this tool. These will be included in the generated .env file.
            </p>

            {/* Environment Variables Section */}
            {Object.keys(enhancedConfig?.environmentVariables || {}).length > 0 && (
              <div style={{ marginTop: 16, padding: 16, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                  <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: 0, fontWeight: 600 }}>
                    🌍 Environment Variables
                  </h5>
                  <Button
                    size="small"
                    variant="outline"
                    onClick={() => {
                      const newConfig = { 
                        ...toolConfigurations[tool.id], 
                        envVarsExpanded: !toolConfigurations[tool.id]?.envVarsExpanded 
                      };
                      handleToolConfigChange(tool.id, newConfig);
                    }}
                  >
                    {toolConfigurations[tool.id]?.envVarsExpanded ? 'Collapse' : 'Expand'}
                  </Button>
                </div>
                
                {!toolConfigurations[tool.id]?.envVarsExpanded && (
                  <p style={{ color: '#81A1C1', fontSize: 11, margin: 0, fontStyle: 'italic' }}>
                    Click "Expand" to configure environment variables for this tool
                  </p>
                )}
                
                {toolConfigurations[tool.id]?.envVarsExpanded && (
                  <>
                    <p style={{ color: '#81A1C1', fontSize: 11, margin: '0 0 12px', fontStyle: 'italic' }}>
                      Configure environment variables to customize tool behavior:
                    </p>
                
                    {Object.entries(enhancedConfig.environmentVariables).map(([varName, config]) => {
                      const currentValue = toolConfigurations[tool.id]?.envVars?.[varName] || '';
                      const isEdited = currentValue !== '' && currentValue !== config.default;
                      const displayValue = currentValue || config.default;
                      
                      return (
                        <div key={varName} style={{ 
                          marginBottom: 8, 
                          padding: 8, 
                          backgroundColor: isEdited ? '#4C566A' : '#3B4252', 
                          borderRadius: 4,
                          border: isEdited ? '1px solid #A3BE8C' : 'none'
                        }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div style={{ flex: 1 }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 2 }}>
                                <label style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600 }}>
                                  {varName}
                                </label>
                                {isEdited && (
                                  <span style={{
                                    padding: '1px 4px',
                                    backgroundColor: '#A3BE8C',
                                    color: '#2E3440',
                                    borderRadius: 2,
                                    fontSize: 8,
                                    fontWeight: 'bold'
                                  }}>
                                    EDITED
                                  </span>
                                )}
                              </div>
                              <p style={{ color: '#81A1C1', fontSize: 10, margin: '0 0 2px' }}>
                                {config.description}
                              </p>
                              <p style={{ color: '#81A1C1', fontSize: 9, margin: 0, fontStyle: 'italic' }}>
                                Default: {config.default}
                              </p>
                            </div>
                            <div style={{ minWidth: 100 }}>
                              {config.type === 'boolean' && (
                                <input
                                  type="checkbox"
                                  checked={displayValue === 'true'}
                                  onChange={(e) => {
                                    const newValue = e.target.checked ? 'true' : 'false';
                                    const newConfig = { 
                                      ...toolConfigurations[tool.id], 
                                      envVars: {
                                        ...toolConfigurations[tool.id]?.envVars,
                                        [varName]: newValue === config.default ? '' : newValue
                                      }
                                    };
                                    handleToolConfigChange(tool.id, newConfig);
                                  }}
                                  style={{ borderRadius: 4 }}
                                />
                              )}
                              {config.type === 'select' && (
                                <select
                                  style={{
                                    width: '100%',
                                    padding: '3px 6px',
                                    border: '1px solid #4C566A',
                                    borderRadius: 3,
                                    backgroundColor: '#2E3440',
                                    color: '#D8DEE9',
                                    fontSize: 10,
                                    outline: 'none'
                                  }}
                                  value={displayValue}
                                  onChange={(e) => {
                                    const newValue = e.target.value;
                                    const newConfig = { 
                                      ...toolConfigurations[tool.id], 
                                      envVars: {
                                        ...toolConfigurations[tool.id]?.envVars,
                                        [varName]: newValue === config.default ? '' : newValue
                                      }
                                    };
                                    handleToolConfigChange(tool.id, newConfig);
                                  }}
                                >
                                  {config.options.map(option => (
                                    <option key={option} value={option}>{option}</option>
                                  ))}
                                </select>
                              )}
                              {config.type === 'string' && (
                                <Input
                                  type="text"
                                  placeholder={config.default}
                                  value={currentValue}
                                  onChange={(e) => {
                                    const newValue = e.target.value;
                                    const newConfig = { 
                                      ...toolConfigurations[tool.id], 
                                      envVars: {
                                        ...toolConfigurations[tool.id]?.envVars,
                                        [varName]: newValue === config.default ? '' : newValue
                                      }
                                    };
                                    handleToolConfigChange(tool.id, newConfig);
                                  }}
                                  style={{ fontSize: 10, padding: '3px 6px' }}
                                />
                              )}
                              {config.type === 'number' && (
                                <Input
                                  type="number"
                                  placeholder={config.default}
                                  value={currentValue}
                                  onChange={(e) => {
                                    const newValue = e.target.value;
                                    const newConfig = { 
                                      ...toolConfigurations[tool.id], 
                                      envVars: {
                                        ...toolConfigurations[tool.id]?.envVars,
                                        [varName]: newValue === config.default ? '' : newValue
                                      }
                                    };
                                    handleToolConfigChange(tool.id, newConfig);
                                  }}
                                  style={{ fontSize: 10, padding: '3px 6px' }}
                                />
                              )}
                            </div>
                          </div>
                          
                          {/* Placeholder checkbox for each environment variable */}
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 8, paddingTop: 8, borderTop: '1px solid #3B4252' }}>
                            <input
                              type="checkbox"
                              checked={toolConfigurations[tool.id]?.envVarsPlaceholders?.[varName] || false}
                              onChange={(e) => {
                                const newConfig = { 
                                  ...toolConfigurations[tool.id], 
                                  envVarsPlaceholders: {
                                    ...toolConfigurations[tool.id]?.envVarsPlaceholders,
                                    [varName]: e.target.checked
                                  }
                                };
                                handleToolConfigChange(tool.id, newConfig);
                              }}
                              style={{ borderRadius: 4 }}
                            />
                            <label style={{ color: '#81A1C1', fontSize: 10 }}>
                              Use placeholder for marketplace exports
                            </label>
                          </div>
                        </div>
                      );
                    })}
                  </>
                )}
              </div>
            )}

                         {/* Configuration Fields Section */}
            {Object.keys(enhancedConfig?.configFields || {}).length > 0 && (
               <div style={{ marginTop: 16, padding: 16, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                 <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                   <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: 0, fontWeight: 600 }}>
                     ⚙️ Configuration Fields
                   </h5>
                   <Button
                     size="small"
                     variant="outline"
                     onClick={() => {
                       const newConfig = { 
                         ...toolConfigurations[tool.id], 
                         configFieldsExpanded: !toolConfigurations[tool.id]?.configFieldsExpanded 
                       };
                       handleToolConfigChange(tool.id, newConfig);
                     }}
                   >
                     {toolConfigurations[tool.id]?.configFieldsExpanded ? 'Collapse' : 'Expand'}
                   </Button>
                 </div>
                 
                 {!toolConfigurations[tool.id]?.configFieldsExpanded && (
                   <p style={{ color: '#81A1C1', fontSize: 11, margin: 0, fontStyle: 'italic' }}>
                     Click "Expand" to configure additional settings for this tool
                   </p>
                 )}
                 
                 {toolConfigurations[tool.id]?.configFieldsExpanded && (
                   <>
                     <p style={{ color: '#81A1C1', fontSize: 11, margin: '0 0 12px', fontStyle: 'italic' }}>
                       Configure additional settings for this tool:
                     </p>
                     
                    {Object.entries(enhancedConfig?.configFields || {}).map(([fieldName, config]) => {
                       const currentValue = toolConfigurations[tool.id]?.configFields?.[fieldName] || '';
                       const isEdited = currentValue !== '' && currentValue !== config.defaultValue;
                       
                       return (
                         <div key={fieldName} style={{ 
                           marginBottom: 8, 
                           padding: 8, 
                           backgroundColor: isEdited ? '#4C566A' : '#3B4252', 
                           borderRadius: 4,
                           border: isEdited ? '1px solid #A3BE8C' : 'none'
                         }}>
                           <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                             <div style={{ flex: 1 }}>
                               <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 2 }}>
                                 <label style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600 }}>
                                   {config.label || fieldName}
                                 </label>
                                 {config.required && (
                                   <span style={{
                                     padding: '1px 4px',
                                     backgroundColor: '#BF616A',
                                     color: '#2E3440',
                                     borderRadius: 2,
                                     fontSize: 8,
                                     fontWeight: 'bold'
                                   }}>
                                     REQUIRED
                                   </span>
                                 )}
                                 {isEdited && (
                                   <span style={{
                                     padding: '1px 4px',
                                     backgroundColor: '#A3BE8C',
                                     color: '#2E3440',
                                     borderRadius: 2,
                                     fontSize: 8,
                                     fontWeight: 'bold'
                                   }}>
                                     EDITED
                                   </span>
                                 )}
                               </div>
                               <p style={{ color: '#81A1C1', fontSize: 10, margin: '0 0 2px' }}>
                                 {config.description}
                               </p>
                               {config.defaultValue && (
                                 <p style={{ color: '#81A1C1', fontSize: 9, margin: 0, fontStyle: 'italic' }}>
                                   Default: {config.defaultValue}
                                 </p>
                               )}
                             </div>
                             <div style={{ minWidth: 100 }}>
                               {config.type === 'array' && (
                                 <Input
                                   type="text"
                                   placeholder={config.placeholder || 'Enter array as JSON'}
                                   value={currentValue}
                                   onChange={(e) => {
                                     const newValue = e.target.value;
                                     const newConfig = { 
                                       ...toolConfigurations[tool.id], 
                                       configFields: {
                                         ...toolConfigurations[tool.id]?.configFields,
                                         [fieldName]: newValue === config.defaultValue ? '' : newValue
                                       }
                                     };
                                     handleToolConfigChange(tool.id, newConfig);
                                   }}
                                   style={{ fontSize: 10, padding: '3px 6px' }}
                                 />
                               )}
                               {config.type === 'string' && (
                                 <Input
                                   type="text"
                                   placeholder={config.placeholder || config.defaultValue}
                                   value={currentValue}
                                   onChange={(e) => {
                                     const newValue = e.target.value;
                                     const newConfig = { 
                                       ...toolConfigurations[tool.id], 
                                       configFields: {
                                         ...toolConfigurations[tool.id]?.configFields,
                                         [fieldName]: newValue === config.defaultValue ? '' : newValue
                                       }
                                     };
                                     handleToolConfigChange(tool.id, newConfig);
                                   }}
                                   style={{ fontSize: 10, padding: '3px 6px' }}
                                 />
                               )}
                             </div>
                           </div>
                         </div>
                       );
                     })}
                   </>
                 )}
               </div>
             )}

            {!Object.keys(enhancedConfig?.environmentVariables || {}).length && !Object.keys(tool.environment_variables || {}).length && !Object.keys(enhancedConfig?.configFields || {}).length && (
               <div style={{ padding: 16, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                 <p style={{ color: '#81A1C1', fontSize: 12, margin: 0, fontStyle: 'italic', textAlign: 'center' }}>
                   This tool works out-of-the-box without any additional configuration.
                 </p>
               </div>
             )}
          </div>
        )}
      </Card>
    );
  };

  const renderCustomToolCard = (tool, index) => {
    const isSelected = selectedTools.includes(tool.id);
    const toolType = tool.type || 'decorator';

    return (
      <Card key={tool.id} style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', cursor: 'pointer' }} onClick={() => handleToolToggle(tool.id)}>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
              <div style={{ 
                width: 24, 
                height: 24, 
                borderRadius: 4, 
                backgroundColor: '#61dafb',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 12,
                color: '#2E3440',
                fontWeight: 'bold'
              }}>
                🛠️
              </div>
              <div style={{ flex: 1 }}>
                <h3 style={{ color: '#D8DEE9', fontSize: 16, margin: '0 0 4px', fontWeight: 600 }}>
                  {tool.name}
                </h3>
                <p style={{ color: '#81A1C1', fontSize: 12, margin: 0 }}>
                  {tool.description}
                </p>
              </div>
            </div>
            
                         <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 11, color: '#81A1C1' }}>
               <span>Custom</span>
               <span style={{ 
                 padding: '2px 6px', 
                 backgroundColor: toolType === 'decorator' ? '#61dafb' : '#BF616A', 
                 borderRadius: 3, 
                 color: '#2E3440',
                 fontSize: 10
               }}>
                 {toolType === 'decorator' ? '@tool' : 'Tool Spec'}
               </span>
               {tool.publishToMarketplace && (
                 <span style={{ 
                   padding: '2px 6px', 
                   backgroundColor: '#A3BE8C', 
                   borderRadius: 3, 
                   color: '#2E3440',
                   fontSize: 10
                 }}>
                   Publish
                 </span>
               )}
             </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{
              width: 20,
              height: 20,
              borderRadius: 4,
              border: `2px solid ${isSelected ? '#61dafb' : '#3B4252'}`,
              backgroundColor: isSelected ? '#61dafb' : 'transparent',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              {isSelected && (
                <svg style={{ width: 12, height: 12, color: '#2E3440' }} fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              )}
            </div>
            <Button
              size="small"
              variant="outline"
              onClick={(e) => {
                e.stopPropagation();
                setShowConfigForTool(showConfigForTool === tool.id ? null : tool.id);
              }}
            >
              {showConfigForTool === tool.id ? 'Hide Config' : 'Configure'}
            </Button>
            <Button
              size="small"
              variant="outline"
              onClick={() => handleCustomToolDelete(index)}
              style={{ color: '#BF616A' }}
            >
              🗑️
            </Button>
          </div>
        </div>

                 {showConfigForTool === tool.id && (
           <div style={{ borderTop: '1px solid #3B4252', padding: 16 }} onClick={(e) => e.stopPropagation()}>
             <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>
               Custom Tool Configuration ({toolType === 'decorator' ? '@tool Decorator' : 'Tool Spec'})
             </h4>
            
            {/* Custom Tool Code Editor */}
            <div style={{ marginBottom: 24 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>Tool Code</label>
                <div style={{ display: 'flex', gap: 8 }}>
                  <Button
                    size="small"
                    variant="outline"
                    onClick={() => {
                      const newCode = generateCodeWithEnvVars(tool);
                      handleCustomToolUpdate(index, 'code', newCode);
                    }}
                  >
                    Generate with Env Vars
                  </Button>
                </div>
              </div>
              <div style={{ border: '1px solid #4C566A', borderRadius: 4, overflow: 'hidden' }}>
                <Editor
                  height="300px"
                  defaultLanguage="python"
                  value={tool.code || generateCodeWithEnvVars(tool)}
                  onChange={(value) => handleCustomToolUpdate(index, 'code', value || '')}
                  theme="vs-dark"
                  options={{
                    minimap: { enabled: false },
                    fontSize: 12,
                    lineNumbers: 'on',
                    roundedSelection: false,
                    scrollBeyondLastLine: false,
                    automaticLayout: true,
                    wordWrap: 'on',
                    folding: true,
                    lineDecorationsWidth: 10,
                    lineNumbersMinChars: 3,
                    glyphMargin: false,
                    renderLineHighlight: 'all',
                    selectOnLineNumbers: true,
                    readOnly: false,
                    cursorStyle: 'line',
                    scrollbar: {
                      vertical: 'visible',
                      horizontal: 'visible'
                    }
                  }}
                />
              </div>
            </div>

            {/* Tool Metadata */}
            <div style={{ marginBottom: 24 }}>
              <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>Tool Metadata</h5>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                <div>
                  <label style={{ display: 'block', color: '#D8DEE9', fontSize: 12, fontWeight: 600, marginBottom: 4 }}>Tool Name</label>
                  <Input
                    type="text"
                    value={tool.name}
                    onChange={(e) => handleCustomToolUpdate(index, 'name', e.target.value)}
                    placeholder="Enter tool name"
                    style={{ fontSize: 12 }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', color: '#D8DEE9', fontSize: 12, fontWeight: 600, marginBottom: 4 }}>Description</label>
                  <Input
                    type="text"
                    value={tool.description}
                    onChange={(e) => handleCustomToolUpdate(index, 'description', e.target.value)}
                    placeholder="Enter tool description"
                    style={{ fontSize: 12 }}
                  />
                </div>
              </div>
            </div>

            {/* Environment Variables Configuration */}
            <div style={{ marginBottom: 24 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>🌍 Environment Variables</label>
                <Button
                  size="small"
                  variant="outline"
                  onClick={() => {
                    const newEnvVars = { ...tool.environmentVariables };
                    const newVarName = `ENV_VAR_${Object.keys(newEnvVars).length + 1}`;
                    newEnvVars[newVarName] = '';
                    handleCustomToolUpdate(index, 'environmentVariables', newEnvVars);
                  }}
                >
                  Add Variable
                </Button>
              </div>
              
              {Object.entries(tool.environmentVariables || {}).map(([varName, varValue], varIndex) => (
                <div key={varIndex} style={{ 
                  display: 'flex', 
                  flexDirection: 'column',
                  gap: 8, 
                  marginBottom: 8, 
                  padding: 8, 
                  backgroundColor: '#2E3440', 
                  borderRadius: 4 
                }}>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <Input
                      type="text"
                      placeholder="Variable name (e.g., API_KEY)"
                      value={varName}
                      onChange={(e) => {
                        const newEnvVars = { ...tool.environmentVariables };
                        delete newEnvVars[varName];
                        newEnvVars[e.target.value] = varValue;
                        handleCustomToolUpdate(index, 'environmentVariables', newEnvVars);
                      }}
                      style={{ flex: 1, fontSize: 12 }}
                    />
                    <Input
                      type="text"
                      placeholder="Value"
                      value={varValue}
                      onChange={(e) => {
                        const newEnvVars = { ...tool.environmentVariables };
                        newEnvVars[varName] = e.target.value;
                        handleCustomToolUpdate(index, 'environmentVariables', newEnvVars);
                      }}
                      style={{ flex: 1, fontSize: 12 }}
                    />
                    <Button
                      size="small"
                      variant="outline"
                      onClick={() => {
                        const newEnvVars = { ...tool.environmentVariables };
                        delete newEnvVars[varName];
                        handleCustomToolUpdate(index, 'environmentVariables', newEnvVars);
                      }}
                      style={{ color: '#BF616A', minWidth: 'auto', padding: '4px 8px' }}
                    >
                      ×
                    </Button>
                  </div>
                  
                  {/* Placeholder checkbox for each custom environment variable */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, paddingTop: 8, borderTop: '1px solid #3B4252' }}>
                    <input
                      type="checkbox"
                      checked={tool.envVarsPlaceholders?.[varName] || false}
                      onChange={(e) => {
                        const newEnvVarsPlaceholders = { ...tool.envVarsPlaceholders };
                        newEnvVarsPlaceholders[varName] = e.target.checked;
                        handleCustomToolUpdate(index, 'envVarsPlaceholders', newEnvVarsPlaceholders);
                      }}
                      style={{ borderRadius: 4 }}
                    />
                    <label style={{ color: '#81A1C1', fontSize: 10 }}>
                      Use placeholder for marketplace exports
                    </label>
                  </div>
                </div>
              ))}
              
              {Object.keys(tool.environmentVariables || {}).length === 0 && (
                <div style={{ 
                  padding: 12, 
                  backgroundColor: '#3B4252', 
                  borderRadius: 4, 
                  textAlign: 'center',
                  color: '#81A1C1',
                  fontSize: 12
                }}>
                  No environment variables configured. Click "Add Variable" to add one.
                </div>
              )}
            </div>

            {/* Marketplace Publishing Options */}
            {/* Removed tool-level Marketplace publish UI */}
          </div>
        )}
      </Card>
    );
  };

  const renderMarketplaceToolCard = (tool, index) => {
    const isSelected = selectedTools.includes(tool.id);

    return (
      <Card key={tool.id} style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', cursor: 'pointer' }} onClick={() => handleToolToggle(tool.id)}>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
              <div style={{ 
                width: 24, 
                height: 24, 
                borderRadius: 4, 
                backgroundColor: '#A3BE8C',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 12,
                color: '#2E3440',
                fontWeight: 'bold'
              }}>
                🏪
              </div>
              <div style={{ flex: 1 }}>
                <h3 style={{ color: '#D8DEE9', fontSize: 16, margin: '0 0 4px', fontWeight: 600 }}>
                  {tool.name}
                </h3>
                <p style={{ color: '#81A1C1', fontSize: 12, margin: 0 }}>
                  {tool.description}
                </p>
              </div>
            </div>
            
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 11, color: '#81A1C1' }}>
              <span>Marketplace</span>
              <span style={{ 
                padding: '2px 6px', 
                backgroundColor: '#A3BE8C', 
                borderRadius: 3, 
                color: '#2E3440',
                fontSize: 10
              }}>
                Imported
              </span>
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{
              width: 20,
              height: 20,
              borderRadius: 4,
              border: `2px solid ${isSelected ? '#61dafb' : '#3B4252'}`,
              backgroundColor: isSelected ? '#61dafb' : 'transparent',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              {isSelected && (
                <svg style={{ width: 12, height: 12, color: '#2E3440' }} fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              )}
            </div>
            <Button
              size="small"
              variant="outline"
              onClick={(e) => {
                e.stopPropagation();
                setShowConfigForTool(showConfigForTool === tool.id ? null : tool.id);
              }}
            >
              {showConfigForTool === tool.id ? 'Hide Config' : 'Configure'}
            </Button>
            <Button
              size="small"
              variant="outline"
              onClick={() => handleMarketplaceToolDelete(index)}
              style={{ color: '#BF616A' }}
            >
              🗑️
            </Button>
          </div>
        </div>

        {showConfigForTool === tool.id && (
          <div style={{ borderTop: '1px solid #3B4252', padding: 16 }} onClick={(e) => e.stopPropagation()}>
            <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>Marketplace Tool Configuration</h4>
            
            {/* Environment Variables Configuration */}
            <div style={{ marginBottom: 24 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>🌍 Environment Variables</label>
              </div>
              
              {Object.entries(tool.environmentVariables || {}).map(([varName, varValue], varIndex) => (
                <div key={varIndex} style={{ 
                  display: 'flex', 
                  flexDirection: 'column',
                  gap: 8, 
                  marginBottom: 8, 
                  padding: 8, 
                  backgroundColor: '#2E3440', 
                  borderRadius: 4 
                }}>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <Input
                      type="text"
                      placeholder="Variable name (e.g., API_KEY)"
                      value={varName}
                      disabled
                      style={{ flex: 1, fontSize: 12, backgroundColor: '#3B4252' }}
                    />
                    <Input
                      type="text"
                      placeholder="Value"
                      value={varValue}
                      onChange={(e) => {
                        const newEnvVars = { ...tool.environmentVariables };
                        newEnvVars[varName] = e.target.value;
                        handleMarketplaceToolUpdate(index, 'environmentVariables', newEnvVars);
                      }}
                      style={{ flex: 1, fontSize: 12 }}
                    />
                  </div>
                  
                  {/* Placeholder checkbox for marketplace environment variables */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, paddingTop: 8, borderTop: '1px solid #3B4252' }}>
                    <input
                      type="checkbox"
                      checked={tool.envVarsPlaceholders?.[varName] || false}
                      disabled
                      style={{ borderRadius: 4 }}
                    />
                    <label style={{ color: '#81A1C1', fontSize: 10 }}>
                      Use placeholder for marketplace exports (always enabled for imported tools)
                    </label>
                  </div>
                </div>
              ))}
              
              {Object.keys(tool.environmentVariables || {}).length === 0 && (
                <div style={{ 
                  padding: 12, 
                  backgroundColor: '#3B4252', 
                  borderRadius: 4, 
                  textAlign: 'center',
                  color: '#81A1C1',
                  fontSize: 12
                }}>
                  No environment variables configured for this marketplace tool.
                </div>
              )}
            </div>
          </div>
        )}
      </Card>
    );
  };

  const filteredTools = strandsTools.filter(tool =>
    tool.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    tool.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Select Tools & Capabilities
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Choose the tools and capabilities your agent will use. You can select from pre-built tools or create custom ones.
        </p>
      </div>

      {/* Error Display */}
      {errors.selectedTools && (
        <div style={{
          padding: 12,
          backgroundColor: '#BF616A20',
          border: '1px solid #BF616A',
          borderRadius: 6,
          marginBottom: 16,
          color: '#BF616A'
        }}>
          <strong>⚠️ {errors.selectedTools}</strong>
        </div>
      )}

      {/* Global Environment Variables */}
      <Card style={{ padding: 24, marginBottom: 32 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <div>
            <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>
              🌍 Global Environment Variables
            </h3>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
              Configure global environment variables that affect multiple tools
            </p>
          </div>
          <Button
            size="small"
            variant="outline"
            onClick={() => setShowGlobalEnvVars(!showGlobalEnvVars)}
          >
            {showGlobalEnvVars ? 'Hide' : 'Configure'}
          </Button>
        </div>

        {showGlobalEnvVars && (
          <div style={{ backgroundColor: '#2E3440', borderRadius: 8, padding: 16 }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <label style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 600 }}>
                    BYPASS_TOOL_CONSENT
                  </label>
                  {globalEnvVars.BYPASS_TOOL_CONSENT && globalEnvVars.BYPASS_TOOL_CONSENT !== 'false' && (
                    <span style={{
                      padding: '1px 4px',
                      backgroundColor: '#A3BE8C',
                      color: '#2E3440',
                      borderRadius: 2,
                      fontSize: 8,
                      fontWeight: 'bold'
                    }}>
                      EDITED
                    </span>
                  )}
                </div>
                <input
                  type="checkbox"
                  checked={globalEnvVars.BYPASS_TOOL_CONSENT === 'true'}
                  onChange={(e) => {
                    const newValue = e.target.checked ? 'true' : 'false';
                    const newGlobalEnvVars = { 
                      ...globalEnvVars, 
                      BYPASS_TOOL_CONSENT: newValue === 'false' ? '' : newValue 
                    };
                    setGlobalEnvVars(newGlobalEnvVars);
                    updateAgentData({ globalEnvVars: newGlobalEnvVars });
                  }}
                  style={{ borderRadius: 4 }}
                />
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Bypass consent for tool invocation (Default: false)
                </p>
              </div>

              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <label style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 600 }}>
                    STRANDS_TOOL_CONSOLE_MODE
                  </label>
                  {globalEnvVars.STRANDS_TOOL_CONSOLE_MODE && globalEnvVars.STRANDS_TOOL_CONSOLE_MODE !== 'disabled' && (
                    <span style={{
                      padding: '1px 4px',
                      backgroundColor: '#A3BE8C',
                      color: '#2E3440',
                      borderRadius: 2,
                      fontSize: 8,
                      fontWeight: 'bold'
                    }}>
                      EDITED
                    </span>
                  )}
                </div>
                <select
                  style={{
                    width: '100%',
                    padding: '6px 8px',
                    border: '1px solid #4C566A',
                    borderRadius: 4,
                    backgroundColor: '#2E3440',
                    color: '#D8DEE9',
                    fontSize: 12,
                    outline: 'none'
                  }}
                  value={globalEnvVars.STRANDS_TOOL_CONSOLE_MODE || 'disabled'}
                  onChange={(e) => {
                    const newValue = e.target.value;
                    const newGlobalEnvVars = { 
                      ...globalEnvVars, 
                      STRANDS_TOOL_CONSOLE_MODE: newValue === 'disabled' ? '' : newValue 
                    };
                    setGlobalEnvVars(newGlobalEnvVars);
                    updateAgentData({ globalEnvVars: newGlobalEnvVars });
                  }}
                >
                  <option value="disabled">disabled</option>
                  <option value="enabled">enabled</option>
                </select>
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Enable console mode for tool debugging (Default: disabled)
                </p>
              </div>
            </div>
          </div>
        )}
      </Card>

      {/* Tab Navigation */}
      <div style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', gap: 8, borderBottom: '1px solid #3B4252' }}>
            <button
              style={{
                padding: '12px 24px',
                backgroundColor: activeTab === 'strands' ? '#61dafb' : 'transparent',
                color: activeTab === 'strands' ? '#2E3440' : '#D8DEE9',
                border: 'none',
                borderRadius: '6px 6px 0 0',
                cursor: 'pointer',
                fontSize: 14,
                fontWeight: 600
              }}
              onClick={() => setActiveTab('strands')}
            >
              🔧 Strands Tools ({strandsTools.length})
            </button>
            <button
              style={{
                padding: '12px 24px',
                backgroundColor: activeTab === 'custom' ? '#61dafb' : 'transparent',
                color: activeTab === 'custom' ? '#2E3440' : '#D8DEE9',
                border: 'none',
                borderRadius: '6px 6px 0 0',
                cursor: 'pointer',
                fontSize: 14,
                fontWeight: 600
              }}
              onClick={() => setActiveTab('custom')}
            >
              🛠️ Custom Tools ({customTools.length})
            </button>
            <button
              style={{
                padding: '12px 24px',
                backgroundColor: activeTab === 'marketplace' ? '#61dafb' : 'transparent',
                color: activeTab === 'marketplace' ? '#2E3440' : '#D8DEE9',
                border: 'none',
                borderRadius: '6px 6px 0 0',
                cursor: 'pointer',
                fontSize: 14,
                fontWeight: 600
              }}
              onClick={() => setActiveTab('marketplace')}
            >
              🏪 Marketplace Tools ({marketplaceTools.length})
            </button>
            {/* Removed Library Tools tab */}
        </div>
      </div>

      {/* Search Bar */}
      <div style={{ marginBottom: 24 }}>
        <Input
          type="text"
          placeholder="Search tools..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          style={{ width: '100%', padding: '12px 16px', fontSize: 14 }}
        />
      </div>

      {/* Tab Content */}
      <div>
        {activeTab === 'strands' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Strands Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Pre-built tools from the Strands Agents SDK
              </p>
            </div>
            {filteredTools.map(renderToolCard)}
          </div>
        )}

        {activeTab === 'custom' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Custom Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Create your own custom tools with Python code using @tool decorator or tool spec format
              </p>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <div style={{ display: 'flex', gap: 8 }}>
                <Button onClick={() => handleAddCustomTool('decorator')}>Add @tool Decorator</Button>
                <Button onClick={() => handleAddCustomTool('spec')}>Add Tool Spec</Button>
              </div>
            </div>
            {customTools.map((tool, index) => renderCustomToolCard(tool, index))}
          </div>
        )}

        {activeTab === 'marketplace' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Marketplace Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Browse and import tools from the community marketplace
              </p>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <Button onClick={() => setShowMarketplaceSearch(!showMarketplaceSearch)}>
                {showMarketplaceSearch ? 'Hide Search' : 'Search Marketplace'}
              </Button>
            </div>
            
            {showMarketplaceSearch && (
              <Card style={{ padding: 16, marginBottom: 16 }}>
                <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>Search Marketplace</h4>
                <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
                  <Input
                    type="text"
                    placeholder="Search for tools..."
                    value={marketplaceSearchTerm}
                    onChange={(e) => setMarketplaceSearchTerm(e.target.value)}
                    style={{ flex: 1 }}
                  />
                  <Button onClick={searchMarketplace}>Search</Button>
                </div>
                
                {/* Mock marketplace search results */}
                <div style={{ backgroundColor: '#2E3440', borderRadius: 6, padding: 12 }}>
                  <p style={{ color: '#81A1C1', fontSize: 12, margin: 0, fontStyle: 'italic' }}>
                    Marketplace search functionality coming soon. For now, you can manually add marketplace tools.
            </p>
          </div>
              </Card>
            )}
            
            {marketplaceTools.map((tool, index) => renderMarketplaceToolCard(tool, index))}
            
            {marketplaceTools.length === 0 && (
              <div style={{ 
                padding: 40, 
                backgroundColor: '#2E3440', 
                borderRadius: 8, 
                textAlign: 'center',
                border: '2px dashed #4C566A'
              }}>
                <div style={{ fontSize: 48, marginBottom: 16 }}>🏪</div>
                <h4 style={{ color: '#D8DEE9', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>
                  No Marketplace Tools
                </h4>
                <p style={{ color: '#81A1C1', fontSize: 14, margin: 0 }}>
                  Search the marketplace to find and import community tools
              </p>
            </div>
            )}
          </div>
        )}

        {/* Removed Library Tools content */}
      </div>
    </div>
  );
};

export default ToolsStep;

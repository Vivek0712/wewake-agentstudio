import React, { useState } from 'react';
import { Card, Button } from '../../ui';
import SaveSuccessModal from '../SaveSuccessModal';
import { FLOW_TYPE } from '../../../types/workflow';
import SaveChoiceModal from '../SaveChoiceModal';
import PublishToLibraryModal from '../../Library/PublishToLibraryModal';
import workflowService from '../../../services/workflowService';

const SaveStep = ({ agentData, updateAgentData, errors = {}, workflowId, workflow, onSave, onExit, initialAgentIndex }) => {
  const [isSaving, setIsSaving] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [showChoiceModal, setShowChoiceModal] = useState(false);
  const [showPublishModal, setShowPublishModal] = useState(false);

  // Support both creation (explicit workflowId) and edit (workflow.workflow_id)
  const effectiveWorkflowId = workflowId || (workflow ? workflow.workflow_id : null);

  // Standardize token retrieval (fallback to legacy key if present)
  const getAuthToken = () => {
    try {
      const tokensStr = localStorage.getItem('authTokens');
      const tokens = tokensStr ? JSON.parse(tokensStr) : null;
      return tokens?.access_token || localStorage.getItem('accessToken');
    } catch (_) {
      return localStorage.getItem('accessToken');
    }
  };
  

  const generateRequirements = () => {
    const requirements = [
      'strands>=0.1.0',
      'strands_tools>=0.1.0'
    ];

    // Add model provider dependencies
    if (agentData.modelProvider === 'bedrock') {
      requirements.push('boto3>=1.26.0');
    } else if (agentData.modelProvider === 'openai') {
      requirements.push('openai>=1.0.0');
    }

    // Add memory dependencies
    const provider = agentData.memory?.provider || 'agentcore';
    if (provider === 'agentcore' && agentData.memory?.enabled) {
      requirements.push('strands_tools.agent_core_memory');
    }
    if (provider === 'mem0' && agentData.memory?.mem0Enabled) {
      requirements.push('strands_tools.mem0memory');
    }

    // Add MCP dependencies
    if (agentData.mcp?.enabled) {
      requirements.push('mcp>=1.0.0');
      requirements.push('uvx>=0.1.0');
    }

    // Add advanced tools dependencies
    if (agentData.selectedAdvancedTools && agentData.selectedAdvancedTools.length > 0) {
      requirements.push('strands_tools.advanced');
    }

    // Add specific tool dependencies based on selected tools
    const toolDependencies = {
      'slack': 'slack-sdk>=3.21.0',
      'github_mcp': 'PyGithub>=1.59.0',
      'cron': 'croniter>=1.4.0',
      'file_read': 'pathlib2>=2.3.7',
      'file_write': 'pathlib2>=2.3.7',
      'editor': 'rich>=13.0.0'
    };

    agentData.selectedTools?.forEach(tool => {
      if (toolDependencies[tool]) {
        requirements.push(toolDependencies[tool]);
      }
    });

    return requirements.join('\n');
  };

  const generateEnvFile = () => {
    const envVars = [
      '# AWS Configuration',
      `AWS_REGION=${agentData.region || 'us-west-2'}`,
      'AWS_ACCESS_KEY_ID=your_access_key_here',
      'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
      ''
    ];

    // Add model-specific API keys
    if (agentData.modelProvider === 'openai') {
      envVars.push(
        'OPENAI_API_KEY=your_openai_api_key_here',
        ''
      );
    }

    // Add guardrails environment variables
    if (agentData.modelCapabilities?.guardrails?.enabled) {
      envVars.push(
        '# Guardrails Configuration',
        `GUARDRAIL_ID=${agentData.modelCapabilities.guardrails.guardrailId || 'us.guardrail.v1:0'}`,
        `GUARDRAIL_VERSION=${agentData.modelCapabilities.guardrails.guardrailVersion || '4'}`,
        `GUARDRAIL_TRACE=${agentData.modelCapabilities.guardrails.guardrailTrace || 'enabled'}`,
        `GUARDRAIL_STREAM_PROCESSING_MODE=${agentData.modelCapabilities.guardrails.guardrailStreamProcessingMode || 'sync'}`,
        `GUARDRAIL_REDACT_INPUT=${agentData.modelCapabilities.guardrails.guardrailRedactInput ? 'True' : 'False'}`,
        `GUARDRAIL_REDACT_OUTPUT=${agentData.modelCapabilities.guardrails.guardrailRedactOutput ? 'True' : 'False'}`,
        ''
      );
    }

    // Add memory environment variables
    const provider = agentData.memory?.provider || 'agentcore';
    
    if (provider === 'agentcore' && agentData.memory?.enabled) {
      envVars.push(
        '# AgentCore Memory Configuration',
        `MEMORY_ID=${agentData.memory.memoryId || 'memory-123abc'}`
      );
      
      // Add Actor ID and Session ID based on configuration
      const actorIdConfig = agentData.memory?.actorIdConfig || {};
      const sessionIdConfig = agentData.memory?.sessionIdConfig || {};
      
      if (actorIdConfig.mode === 'manual_constant') {
        envVars.push(`MEMORY_ACTOR_ID=${actorIdConfig.value || 'user-456'}`);
      }
      
      if (sessionIdConfig.mode === 'manual_constant') {
        envVars.push(`MEMORY_SESSION_ID=${sessionIdConfig.value || 'session-789'}`);
      }
      
      envVars.push('');
    }

    if (provider === 'mem0' && agentData.memory?.mem0Enabled) {
      envVars.push(
        '# Mem0Memory Configuration',
        `MEM0_API_KEY=${agentData.memory?.mem0EnvVars?.MEM0_API_KEY || '213432klmnjdf'}`,
        ''
      );
    }

    // Add tool-specific environment variables
    if (agentData.selectedTools?.includes('slack')) {
      envVars.push(
        '# Slack Configuration',
        'SLACK_BOT_TOKEN=your_slack_bot_token_here',
        'SLACK_SIGNING_SECRET=your_slack_signing_secret_here',
        ''
      );
    }

    if (agentData.selectedTools?.includes('github_mcp')) {
      envVars.push(
        '# GitHub Configuration',
        'GITHUB_TOKEN=your_github_token_here',
        ''
      );
    }

    // Add conversation manager environment variables
    if (agentData.conversationManager?.enabled) {
      envVars.push(
        '# Conversation Manager Configuration',
        `CONVERSATION_TYPE=${agentData.conversationManager.type || 'sliding_window'}`,
        `CONVERSATION_WINDOW_SIZE=${agentData.conversationManager.windowSize || 20}`,
        `CONVERSATION_TRUNCATE_RESULTS=${agentData.conversationManager.shouldTruncateResults ? 'True' : 'False'}`,
        `CONVERSATION_SUMMARY_RATIO=${agentData.conversationManager.summaryRatio || 0.3}`,
        `CONVERSATION_PRESERVE_RECENT=${agentData.conversationManager.preserveRecentMessages || 10}`,
        ''
      );
    }

    // Add session manager environment variables
    if (agentData.sessionManager?.enabled) {
      envVars.push(
        '# Session Manager Configuration',
        `SESSION_TYPE=${agentData.sessionManager.type || 'default'}`,
        ''
      );
    }

    // Add state manager environment variables
    if (agentData.stateManager?.enabled) {
      envVars.push(
        '# State Manager Configuration',
        `STATE_TYPE=${agentData.stateManager.type || 'default'}`,
        ''
      );
    }

    return envVars.join('\n');
  };

  const generateMainFile = () => {
    const agentName = agentData.name || 'MyAgent';
    const agentFileName = agentName.toLowerCase().replace(/\s+/g, '_');
    const streamingEnabled = agentData.modelCapabilities?.streaming;
    
    return `"""
${agentName} - Main Entry Point
Generated by WeWake Agent Studio
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the agent
from agents.${agentFileName} import ${agentFileName}_agent

async def main():
    """Main entry point for the agent"""
    print("🚀 Starting ${agentName}...")
    
    try:
        # Initialize the agent
        agent = ${agentFileName}_agent
        
        print("✅ Agent initialized successfully!")
        print("💬 You can now interact with the agent.")
        print("📝 Type 'exit' or 'quit' to stop the agent.")
        ${streamingEnabled ? `print("🔄 Streaming is enabled - responses will be streamed in real-time.")` : ''}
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
                ${streamingEnabled ? `
                # Handle streaming response
                if ${streamingEnabled}:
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
                ` : `
                # Handle non-streaming response
                response = await agent(user_input)
                print(f"🤖 ${agentName}: {response}")
                `}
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
    exit(exit_code)
`;
  };

  const generateAgentFile = () => {
    // Normalize agentData - handle nested configuration structure
    // Priority: top-level fields > nested configuration fields
    // When loading from workflow, agent data might be in agentData.configuration or agentData.model
    const normalizedAgentData = agentData.configuration ? {
      ...agentData.configuration,
      ...agentData,  // Top-level fields override nested ones
      // Explicitly preserve model fields from top-level if they exist
      modelProvider: agentData.modelProvider || agentData.configuration?.modelProvider,
      modelId: agentData.modelId || agentData.configuration?.model?.id || agentData.configuration?.modelId,
      region: agentData.region || agentData.configuration?.model?.region || agentData.configuration?.region || 'us-east-1',
      temperature: agentData.temperature ?? agentData.configuration?.model?.temperature ?? agentData.configuration?.temperature ?? 0.3,
      maxTokens: agentData.maxTokens ?? agentData.configuration?.model?.maxTokens ?? agentData.configuration?.maxTokens ?? 4096,
      topP: agentData.topP ?? agentData.configuration?.model?.topP ?? agentData.configuration?.topP ?? 0.8,
      streaming: agentData.streaming !== undefined ? agentData.streaming : (agentData.configuration?.model?.streaming ?? agentData.configuration?.streaming ?? true),
      stopSequences: agentData.stopSequences || agentData.configuration?.model?.stopSequences || agentData.configuration?.stopSequences || ''
    } : agentData;
    
    const agentName = normalizedAgentData.name || 'MyAgent';
    const agentFileName = agentName.toLowerCase().replace(/\s+/g, '_');
    
    // Extract configuration from agentData (now normalized)
    // IMPORTANT: Use the normalized modelId directly - NO defaults that override user selection
    const config = {
      agent: {
        name: normalizedAgentData.name || '',
        description: normalizedAgentData.description || '',
        purpose: normalizedAgentData.purpose || '',
        hints: normalizedAgentData.hints || '',
        avatar: normalizedAgentData.avatar || ''
      },
      model: {
        provider: normalizedAgentData.modelProvider || 'bedrock',
        // Use normalized modelId - only fallback to default if truly missing
        id: normalizedAgentData.modelId || 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        region: normalizedAgentData.region || 'us-east-1',
        temperature: normalizedAgentData.temperature ?? 0.3,
        maxTokens: normalizedAgentData.maxTokens ?? 4096,
        topP: normalizedAgentData.topP ?? 0.8,
        streaming: normalizedAgentData.streaming !== false,
        stopSequences: normalizedAgentData.stopSequences || ''
      },
      capabilities: normalizedAgentData.modelCapabilities || {},
      tools: {
        selected: normalizedAgentData.selectedTools || [],
        advanced: normalizedAgentData.selectedAdvancedTools || [],
        custom: normalizedAgentData.customTools || [],
        mcp: normalizedAgentData.mcpTools || [],
        configurations: normalizedAgentData.toolConfigurations || {},

        autoLoad: normalizedAgentData.autoLoadTools || false,
        directory: normalizedAgentData.toolsDirectory || './tools/',
        asyncSupport: normalizedAgentData.asyncToolSupport || false
      },
      mcp: normalizedAgentData.mcp || {},
      agentCore: normalizedAgentData.agentCore || {},
      memory: normalizedAgentData.memory || {},
      components: normalizedAgentData.components || [],
      runtime: normalizedAgentData.runtime || 'local',
      systemPrompt: normalizedAgentData.systemPrompt || '',
      conversationManager: normalizedAgentData.conversationManager || {},
    };

    // Generate tool imports using shared configuration
    const toolImports = [];
    const allTools = [];
    const toolConfigurations = [];
    
    // Import shared configuration
    const { STRANDS_TOOLS, AGENTCORE_TOOLS_MAPPING } = require('../../../utils/sharedConfig');
    
    // Add selected tools - import actual tool names
    const selectedToolNames = config.tools.selected.filter(toolId => STRANDS_TOOLS.includes(toolId));
    if (selectedToolNames.length > 0) {
      toolImports.push(`from strands_tools import ${selectedToolNames.join(', ')}`);
    }
    
    // Process selected tools and their configurations
    config.tools.selected.forEach(toolId => {
      const toolConfig = normalizedAgentData.toolConfigurations?.[toolId];
      
      // Check if tool has configFields that need to be configured
      if (toolConfig?.configFields && Object.keys(toolConfig.configFields).length > 0) {
        // Generate tool with configuration
        const configParams = Object.entries(toolConfig.configFields)
          .filter(([key, value]) => value && value !== '')
          .map(([key, value]) => {
            // Handle array type - try to parse as JSON
            if (typeof value === 'string' && value.startsWith('[') && value.endsWith(']')) {
              try {
                const parsed = JSON.parse(value);
                return `${key}=${JSON.stringify(parsed)}`;
              } catch {
                return `${key}="${value}"`;
              }
            }
            return `${key}="${value}"`;
          })
          .join(', ');
        
        if (configParams) {
          toolConfigurations.push(`${toolId}(${configParams})`);
        } else {
          allTools.push(toolId);
        }
      } else {
        allTools.push(toolId);
      }
    });

    // Add advanced tools
    config.tools.advanced.forEach(toolId => {
      const toolClassName = AGENTCORE_TOOLS_MAPPING[toolId];
      if (toolClassName) {
        toolImports.push(`from strands.agentcore import ${toolClassName}`);
      }
      allTools.push(toolId);
    });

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
    cache_prompt="${config.modelCapabilities.promptCaching.mode || 'default'}"`;
      }
      
      if (config.modelCapabilities?.toolCaching?.enabled) {
        bedrockParams += `,
    cache_tools="${config.modelCapabilities.toolCaching.mode || 'default'}"`;
      }
      
      // Add reasoning configuration
      if (config.modelCapabilities?.reasoning?.enabled) {
        bedrockParams += `,
    additional_request_fields={
        "thinking": {
            "type": "enabled",
            "budget_tokens": ${config.modelCapabilities.reasoning.budgetTokens || 4096}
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

    // Generate custom tools
    let customTools = '';
    if (config.tools.custom.length > 0) {
      customTools = `
# Custom Tools
${config.tools.custom.map(tool => `
@tool
def ${tool.name || 'custom_tool'}(${tool.parameters || ''}):
    """${tool.description || 'Custom tool'}"""
    ${tool.code || 'pass'}
`).join('\n')}`;
    }

    // Generate MCP client setup
    let mcpSetup = '';
    if (config.mcp.enabled && config.mcp.clients && config.mcp.clients.length > 0) {
      mcpSetup = `
# MCP Client Setup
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
    if (config.modelCapabilities?.guardrails?.enabled) {
      capabilitiesConfig = `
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
Description: ${normalizedAgentData.description || 'AI Assistant'}
"""

import os
from strands import Agent, tool
from strands.models import ${config.model.provider === 'bedrock' ? 'BedrockModel' : 'LiteLLMModel'}
${toolImports.join('\n')}

${customTools}

${mcpSetup}

${memorySetup}

${capabilitiesConfig}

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
    system_prompt="""${config.systemPrompt}""",
    model=model,
    tools=[${[...allTools, ...toolConfigurations].join(', ')}],
    name="${agentName}",
    description="${normalizedAgentData.description || 'AI Assistant'}"
)
`;
  };

  const generateEnvExampleFile = () => {
    const { generateEnvFileContent } = require('../../../utils/sharedConfig');
    return generateEnvFileContent(agentData).join('\n');
  };

  const generateIamFile = () => {
    const iamPolicy = {
      "Version": "2012-10-17",
      "Statement": [
        {
          "Effect": "Allow",
          "Action": [
            "bedrock:InvokeModelWithResponseStream",
            "bedrock:InvokeModel"
          ],
          "Resource": "*"
        }
      ]
    };

    // Add additional permissions based on selected tools
    const additionalPermissions = [];

    if (agentData.selectedTools?.includes('use_aws')) {
      additionalPermissions.push(
        {
          "Effect": "Allow",
          "Action": [
            "s3:GetObject",
            "s3:PutObject",
            "s3:ListBucket"
          ],
          "Resource": [
            "arn:aws:s3:::your-bucket-name",
            "arn:aws:s3:::your-bucket-name/*"
          ]
        }
      );
    }

    if (agentData.selectedTools?.includes('slack')) {
      // Slack doesn't require additional AWS permissions
    }

    if (agentData.selectedTools?.includes('generate_image_stability')) {
      // Stability AI doesn't require additional AWS permissions
    }

    // Add memory-related permissions
    if (agentData.memory?.enabled) {
      if (agentData.memory.provider === 'agentcore') {
        additionalPermissions.push(
          {
            "Effect": "Allow",
            "Action": [
              "dynamodb:GetItem",
              "dynamodb:PutItem",
              "dynamodb:UpdateItem",
              "dynamodb:DeleteItem",
              "dynamodb:Query",
              "dynamodb:Scan"
            ],
            "Resource": [
              "arn:aws:dynamodb:*:*:table/agentcore-memory",
              "arn:aws:dynamodb:*:*:table/agentcore-memory/*"
            ]
          }
        );
      }
    }

    // Add additional statements if there are any
    if (additionalPermissions.length > 0) {
      iamPolicy.Statement.push(...additionalPermissions);
    }

    return JSON.stringify(iamPolicy, null, 2);
  };

  // Removed Download Code CTA from final step per UX update

  const isSingleAgentFlow = () => {
    // Use explicit type from workflow creation response - no computed logic
    const workflowType = workflow?.type;
    if (workflowType === 'single_agent') return true;
    if (workflowType === 'multi_agent') return false;
    
    // Fallback to flowType if explicit type not available
    const flowType = workflow?.configuration?.flowType;
    return flowType === FLOW_TYPE.SINGLE_AGENT;
  };

  const saveAsPrivate = async () => {
    setIsSaving(true);
    try {
      // Check if this is a single agent workflow
      const isSingleAgent = isSingleAgentFlow();
      
      if (isSingleAgent && effectiveWorkflowId) {
        // Update workflow status to private using service
        const result = await workflowService.updateWorkflow(effectiveWorkflowId, {
          status: 'private',
          configuration: {
            ...workflow.configuration,
            agents: [agentData]
          }
        });
        if (!result.success) {
          throw new Error(result.error || 'Failed to update workflow status');
        }
        onSave && onSave(result.workflow);
        setShowChoiceModal(false);
        // Exit only for single-agent flows
        onExit && onExit();
      } else if (isSingleAgent && !effectiveWorkflowId) {
        // Create a new workflow as private when none exists yet
        const result = await workflowService.createWorkflow({
          name: agentData.name || 'My Agent Workflow',
          description: agentData.description || '',
          status: 'private',
          type: 'single_agent', // Use explicit type instead of 'workflow'
          configuration: {
            flowType: FLOW_TYPE.SINGLE_AGENT,
            topology: null,
            agents: [agentData],
            connections: [],
            settings: {}
          }
        });
        if (!result.success) {
          throw new Error(result.error || 'Failed to create workflow');
        }
        onSave && onSave(result.workflow);
        setShowChoiceModal(false);
        // Exit only for single-agent flows
        onExit && onExit();
      } else if (!isSingleAgent && effectiveWorkflowId) {
        // Multi-agent workflow: Add or update the agent in the workflow's agents array
        const currentAgents = workflow?.configuration?.agents || [];
        let updatedAgents;
        
        if (initialAgentIndex !== null && initialAgentIndex >= 0) {
          // Editing existing agent
          updatedAgents = [...currentAgents];
          updatedAgents[initialAgentIndex] = agentData;
          console.log(`✏️ Updating agent at index ${initialAgentIndex}`);
        } else {
          // Adding new agent
          updatedAgents = [...currentAgents, agentData];
          console.log(`➕ Adding new agent (total: ${updatedAgents.length})`);
        }
        
        const result = await workflowService.updateWorkflow(effectiveWorkflowId, {
          status: 'private',
          configuration: {
            ...workflow.configuration,
            agents: updatedAgents
          }
        });
        
        if (!result.success) {
          throw new Error(result.error || 'Failed to save agent to workflow');
        }
        
        console.log('✅ Agent saved to multi-agent workflow');
        onSave && onSave(result.workflow);
        setShowChoiceModal(false);
        onExit && onExit(); // Close the agent builder
      } else {
        // Fallback: No workflow context
        localStorage.setItem(`agent_${Date.now()}`, JSON.stringify({
          ...agentData,
          savedAt: new Date().toISOString(),
          visibility: 'private'
        }));
        setShowChoiceModal(false);
        console.warn('⚠️ No workflow context, saved to localStorage');
      }
    } catch (error) {
      console.error('Error saving agent:', error);
      alert('Failed to save agent: ' + error.message);
    } finally {
      setIsSaving(false);
    }
  };

  // Draft feature removed - workflows are now saved as 'private' by default

  const handleSaveAgentClick = () => {
    // Always show choice modal in Save step to give clear user feedback
    setShowChoiceModal(true);
  };

  const handlePublishToLibrary = () => {
    setShowChoiceModal(false);
    setShowPublishModal(true);
  };

  const handlePublishSuccess = (response) => {
    alert('Successfully published to library!');
    setShowPublishModal(false);
    // Exit the agent builder
    onExit && onExit();
  };

  

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Summary
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Review your agent. When ready, click "Create Agent" in the header to finish.
        </p>
      </div>

      {/* No extra actions here; creation is controlled by the primary button in the builder frame */}



      {/* Agent Summary */}
      <Card padding="large">
        <div style={{ marginBottom: 24 }}>
          <h3 style={{ color: '#ECEFF4', fontSize: 20, margin: '0 0 8px', fontWeight: 600 }}>
            Agent Summary
          </h3>
          <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
            Review your agent configuration before saving or exporting
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 16 }}>
          <div style={{ padding: 16, background: '#2E3440', borderRadius: 8 }}>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Basic Info
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Name:</strong> {agentData.name || 'Unnamed Agent'}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Description:</strong> {agentData.description || 'No description'}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0 }}>
              <strong>Purpose:</strong> {agentData.purpose || 'No purpose defined'}
            </p>
          </div>

          <div style={{ padding: 16, background: '#2E3440', borderRadius: 8 }}>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Model Configuration
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Provider:</strong> {agentData.modelProvider || 'Not set'}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Model:</strong> {agentData.modelId || 'Not set'}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0 }}>
              <strong>Region:</strong> {agentData.region || 'Not set'}
            </p>
          </div>

          <div style={{ padding: 16, background: '#2E3440', borderRadius: 8 }}>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              Tools & Capabilities
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Selected Tools:</strong> {(agentData.selectedTools || []).length}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 4px' }}>
              <strong>Advanced Tools:</strong> {(agentData.selectedAdvancedTools || []).length}
            </p>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0 }}>
              <strong>Memory:</strong> {agentData.memory?.enabled ? 'Enabled' : 'Disabled'}
            </p>
          </div>

          <div style={{ padding: 16, background: '#2E3440', borderRadius: 8 }}>
            <h4 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 8px', fontWeight: 600 }}>
              System Prompt
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, lineHeight: 1.4 }}>
              {agentData.systemPrompt ? 
                agentData.systemPrompt.length > 100 ? 
                  `${agentData.systemPrompt.substring(0, 100)}...` : 
                  agentData.systemPrompt
                : 'No system prompt defined'
              }
            </p>
          </div>
        </div>
      </Card>

    {/* Success Modal */}
    <SaveSuccessModal
      isOpen={showSuccessModal}
      onClose={() => setShowSuccessModal(false)}
      agentName={agentData.name || 'My Agent'}
    />

    {/* Save Choice Modal for Single Agent */}
    <SaveChoiceModal
      isOpen={showChoiceModal}
      onClose={() => setShowChoiceModal(false)}
      onSavePrivate={saveAsPrivate}
      onPublishToLibrary={handlePublishToLibrary}
    />

    {/* Publish to Library Modal */}
    <PublishToLibraryModal
      isOpen={showPublishModal}
      onClose={() => setShowPublishModal(false)}
      itemData={{
        name: agentData.name,
        description: agentData.description,
        configuration: agentData
      }}
      itemType="agent"
      onPublishSuccess={handlePublishSuccess}
    />
      
    </div>
  );
};

export default SaveStep; 
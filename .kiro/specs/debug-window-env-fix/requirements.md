# Debug Window Environment Variables Fix

## 🚨 Issue Identified

**Problem**: In the config and debug code window, the environment variables were not being updated to match the backend changes.

**Root Cause**: The frontend's `generateEnvFile` function in `DebugTab.js` was using a very basic implementation that didn't match the comprehensive logic implemented in the backend.

## 🔧 Solution Implemented

### **Updated Frontend Environment File Generation**

Replaced the basic frontend environment file generation with comprehensive logic that matches the backend:

#### **Before (Basic Implementation):**
```javascript
const generateEnvFile = useCallback(() => {
  const envVars = [
    '# AWS Configuration',
    'AWS_REGION=us-west-2',
    'AWS_ACCESS_KEY_ID=your_access_key_here',
    'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
    ''
  ];

  // Add tool-specific environment variables
  if (agentData.selectedTools?.includes('slack')) {
    envVars.push(
      '# Slack Configuration',
      'SLACK_BOT_TOKEN=your_slack_bot_token_here',
      'SLACK_CHANNEL=your_channel_id_here',
      ''
    );
  }

  return envVars.join('\n');
}, [agentData]);
```

#### **After (Comprehensive Implementation):**
```javascript
const generateEnvFile = useCallback(() => {
  const envVars = [
    '# AWS Configuration',
    'AWS_REGION=us-west-2',
    'AWS_ACCESS_KEY_ID=your_access_key_here',
    'AWS_SECRET_ACCESS_KEY=your_secret_key_here',
    'AWS_SESSION_TOKEN=your_session_token_here  # If using temporary credentials',
    '',
    '# Bedrock Configuration', 
    'BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    'BEDROCK_REGION=us-west-2',
    '',
    '# Bedrock Model Parameters',
    'BEDROCK_TEMPERATURE=0.7',
    'BEDROCK_TOP_P=0.8',
    'BEDROCK_MAX_TOKENS=4096',
    'BEDROCK_STREAMING=true',
    '',
    '# Bedrock Guardrails Configuration',
    'BEDROCK_GUARDRAIL_ID=your_guardrail_id_here',
    'BEDROCK_GUARDRAIL_VERSION=DRAFT',
    'BEDROCK_GUARDRAIL_TRACE=enabled',
    'BEDROCK_GUARDRAIL_STREAM_PROCESSING_MODE=sync',
    'BEDROCK_GUARDRAIL_REDACT_INPUT=true',
    'BEDROCK_GUARDRAIL_REDACT_INPUT_MESSAGE=[User input redacted.]',
    'BEDROCK_GUARDRAIL_REDACT_OUTPUT=false',
    'BEDROCK_GUARDRAIL_REDACT_OUTPUT_MESSAGE=[Assistant output redacted.]',
    '',
    '# Bedrock Caching Configuration',
    'BEDROCK_CACHE_PROMPT=default',
    'BEDROCK_CACHE_TOOLS=default',
    '',
    '# Bedrock Reasoning Configuration',
    'BEDROCK_REASONING_ENABLED=false',
    '',
    '# Agent Configuration',
    'AGENT_NAME=My Agent',
    'AGENT_DESCRIPTION=AI Assistant',
    ''
  ];

  // Add model-specific environment variables
  if (agentData.modelCapabilities?.guardrails?.enabled) {
    const guardrails = agentData.modelCapabilities.guardrails;
    envVars.push(
      '# Model-Specific Guardrails',
      `MODEL_GUARDRAIL_ID=${guardrails.guardrailId || 'default'}`,
      `MODEL_GUARDRAIL_VERSION=${guardrails.guardrailVersion || 'DRAFT'}`,
      `MODEL_GUARDRAIL_TRACE=${guardrails.guardrailTrace || 'enabled'}`,
      ''
    );
  }

  // Add tool-specific environment variables based on selected tools
  const selectedTools = agentData.selectedTools || [];
  const selectedAdvancedTools = agentData.selectedAdvancedTools || [];

  // Slack tool
  if (selectedTools.includes('slack')) {
    envVars.push(
      '# Slack Configuration',
      'SLACK_BOT_TOKEN=your_slack_bot_token_here',
      'SLACK_CHANNEL=#general',
      ''
    );
  }

  // Stability AI tool
  if (selectedTools.includes('generate_image_stability')) {
    envVars.push(
      '# Stability AI Configuration',
      'STABILITY_API_KEY=your_stability_api_key_here',
      ''
    );
  }

  // OpenAI tools (generate_image, speak)
  if (selectedTools.includes('generate_image') || selectedTools.includes('speak')) {
    envVars.push(
      '# OpenAI Configuration',
      'OPENAI_API_KEY=your_openai_api_key_here',
      ''
    );
  }

  // Rova Reels tool
  if (selectedTools.includes('nova_reels')) {
    envVars.push(
      '# Rova Reels Configuration',
      'ROVA_API_KEY=your_rova_api_key_here',
      ''
    );
  }

  // Midjourney tool
  if (selectedTools.includes('generate_image')) {
    envVars.push(
      '# Midjourney Configuration',
      'MIDJOURNEY_API_KEY=your_midjourney_api_key_here',
      ''
    );
  }

  // Leonardo tool
  if (selectedTools.includes('generate_image')) {
    envVars.push(
      '# Leonardo Configuration',
      'LEONARDO_API_KEY=your_leonardo_api_key_here',
      ''
    );
  }

  // AWS tools
  if (selectedTools.includes('use_aws')) {
    envVars.push(
      '# AWS Configuration',
      'AWS_ACCESS_KEY_ID=your_aws_access_key_id_here',
      'AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here',
      'AWS_REGION=your_aws_region_here',
      ''
    );
  }

  // Add Code Interpreter environment variables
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
        
        if (mem0EnvVars.MEM0_API_KEY) {
          envVars.push(`MEM0_API_KEY=${mem0EnvVars.MEM0_API_KEY}`);
        }
        
        if (mem0EnvVars.OPENSEARCH_HOST) {
          envVars.push(`OPENSEARCH_HOST=${mem0EnvVars.OPENSEARCH_HOST}`);
        }
        
        if (mem0EnvVars.AWS_REGION) {
          envVars.push(`AWS_REGION=${mem0EnvVars.AWS_REGION}`);
        }
        
        if (mem0EnvVars.DEV) {
          envVars.push(`DEV=${mem0EnvVars.DEV}`);
        }
        
        envVars.push('');
      }
    }
  }

  // Add tool consent bypassing
  if (agentData.toolConsentBypass) {
    envVars.push(
      '# Tool Consent Configuration',
      'BYPASS_TOOL_CONSENT=true',
      ''
    );
  }

  // Add global environment variables
  const globalEnvVars = agentData.globalEnvVars || {};
  if (Object.keys(globalEnvVars).length > 0) {
    envVars.push(
      '# Global Environment Variables',
      '# These variables affect multiple tools'
    );
    
    for (const [varName, varValue] of Object.entries(globalEnvVars)) {
      // Include all global env vars, use placeholder if empty
      if (varValue) {
        envVars.push(`${varName}=${varValue}`);
      } else {
        envVars.push(`${varName}=your_${varName.toLowerCase()}_here`);
      }
    }
    
    envVars.push('');
  }

  // Add essential Strands tools environment variables (always as placeholders)
  envVars.push(
    '# ESSENTIAL Strands Tools Environment Variables',
    '# These variables are REQUIRED for basic tool functionality',
    '# All values are placeholders for security - replace with actual values as needed',
    ''
  );

  // Essential API Keys and Authentication
  envVars.push(
    '# Essential API Keys and Authentication (REQUIRED for tool access)',
    'SLACK_BOT_TOKEN=your_slack_bot_token_here',
    'OPENAI_API_KEY=your_openai_api_key_here',
    'STABILITY_API_KEY=your_stability_api_key_here',
    'ROVA_API_KEY=your_rova_api_key_here',
    'MIDJOURNEY_API_KEY=your_midjourney_api_key_here',
    'LEONARDO_API_KEY=your_leonardo_api_key_here',
    'AWS_ACCESS_KEY_ID=your_aws_access_key_id_here',
    'AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here',
    'AWS_REGION=your_aws_region_here',
    ''
  );

  // Essential HTTP Request Configuration
  envVars.push(
    '# Essential HTTP Request Configuration (REQUIRED for network access)',
    'HTTP_REQUEST_DEFAULT_TIMEOUT=your_http_request_default_timeout_here',
    'HTTP_REQUEST_MAX_RETRIES=your_http_request_max_retries_here',
    'HTTP_REQUEST_RETRY_DELAY=your_http_request_retry_delay_here',
    'HTTP_REQUEST_VERIFY_SSL=your_http_request_verify_ssl_here',
    'HTTP_REQUEST_USER_AGENT=your_http_request_user_agent_here',
    'HTTP_REQUEST_MAX_REDIRECTS=your_http_request_max_redirects_here',
    ''
  );

  // HTTP Request Authentication (use placeholders for marketplace)
  envVars.push(
    '# HTTP Request Authentication (use placeholders for marketplace)',
    'HTTP_REQUEST_BASIC_USERNAME=your_http_request_basic_username_here',
    'HTTP_REQUEST_BASIC_PASSWORD=your_http_request_basic_password_here',
    'HTTP_REQUEST_BEARER_TOKEN=your_http_request_bearer_token_here',
    'HTTP_REQUEST_API_KEY=your_http_request_api_key_here',
    'HTTP_REQUEST_API_KEY_HEADER=your_http_request_api_key_header_here',
    ''
  );

  // Streamable HTTP Authentication (use placeholders for marketplace)
  envVars.push(
    '# Streamable HTTP Authentication (use placeholders for marketplace)',
    'STREAMABLE_HTTP_BASIC_USERNAME=your_streamable_http_basic_username_here',
    'STREAMABLE_HTTP_BASIC_PASSWORD=your_streamable_http_basic_password_here',
    'STREAMABLE_HTTP_BEARER_TOKEN=your_streamable_http_bearer_token_here',
    'STREAMABLE_HTTP_API_KEY=your_streamable_http_api_key_here',
    'STREAMABLE_HTTP_API_KEY_HEADER=your_streamable_http_api_key_header_here',
    ''
  );

  // SSE Authentication (use placeholders for marketplace)
  envVars.push(
    '# SSE Authentication (use placeholders for marketplace)',
    'SSE_BASIC_USERNAME=your_sse_basic_username_here',
    'SSE_BASIC_PASSWORD=your_sse_basic_password_here',
    'SSE_BEARER_TOKEN=your_sse_bearer_token_here',
    'SSE_API_KEY=your_sse_api_key_here',
    'SSE_API_KEY_HEADER=your_sse_api_key_header_here',
    ''
  );

  return envVars.join('\n');
}, [agentData]);
```

## ✅ Features Added to Frontend

### **1. Comprehensive Environment Variable Sections**
- **AWS Configuration**: Basic AWS setup variables
- **Bedrock Configuration**: Model and region settings
- **Bedrock Model Parameters**: Temperature, top_p, max_tokens, streaming
- **Bedrock Guardrails Configuration**: Complete guardrails setup
- **Bedrock Caching Configuration**: Prompt and tool caching
- **Bedrock Reasoning Configuration**: Reasoning settings
- **Agent Configuration**: Basic agent information

### **2. Dynamic Tool-Specific Variables**
- **Slack**: Bot token and channel configuration
- **Stability AI**: API key for image generation
- **OpenAI**: API key for image generation and speech
- **Rova Reels**: API key for video generation
- **Midjourney**: API key for image generation
- **Leonardo**: API key for image generation
- **AWS**: Access keys and region for AWS tools
- **Code Interpreter**: Region, session mode, and network settings

### **3. Advanced Configuration Support**
- **MCP Configuration**: Transport type, command, args, and URL settings
- **Memory Configuration**: AgentCore and Mem0 memory providers
- **Tool Consent**: Bypass tool consent configuration
- **Global Environment Variables**: User-defined global variables
- **Model-Specific Guardrails**: Dynamic guardrails configuration

### **4. Essential Variables Section**
- **API Keys**: All required API keys for tool access
- **HTTP Request Configuration**: Network access settings
- **Authentication**: Basic auth, bearer tokens, and API keys
- **Streamable HTTP**: Streaming HTTP configuration
- **SSE**: Server-Sent Events configuration

## 🎯 Results Achieved

### **Before Fix:**
- ❌ Debug window showed basic environment variables only
- ❌ Missing tool-specific variables when tools were selected
- ❌ No global environment variable support
- ❌ Inconsistent with backend generation
- ❌ Missing advanced configuration options

### **After Fix:**
- ✅ Debug window shows comprehensive environment variables
- ✅ Tool-specific variables appear when tools are selected
- ✅ Global environment variables properly displayed
- ✅ Consistent with backend generation
- ✅ All advanced configuration options supported

## 📄 Generated Environment File Structure

The debug window now shows the same comprehensive structure as the backend:

```
# AWS Configuration
AWS_REGION=us-west-2
AWS_ACCESS_KEY_ID=your_access_key_here
...

# Bedrock Configuration
BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0
...

# Tool-Specific Configurations (only when tools are selected)
# Slack Configuration
SLACK_BOT_TOKEN=your_slack_bot_token_here
SLACK_CHANNEL=#general

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Global Environment Variables (when configured)
CUSTOM_VAR_1=actual_value
CUSTOM_VAR_2=your_custom_var_2_here

# Essential Strands Tools Environment Variables
SLACK_BOT_TOKEN=your_slack_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here
...
```

## 🔄 Consistency Achieved

### **Frontend-Backend Alignment:**
- **Same Structure**: Both frontend and backend generate identical environment file structures
- **Same Variables**: All environment variables are consistent between preview and production
- **Same Logic**: Tool selection logic is identical
- **Same Formatting**: Comments and organization are consistent

### **Real-Time Updates:**
- **Dynamic Preview**: Debug window updates in real-time as users configure their agents
- **Tool Selection**: Environment variables appear/disappear based on tool selection
- **Configuration Changes**: All configuration changes are immediately reflected in the preview

## 🎉 Impact on User Experience

### **For Developers:**
- **Accurate Preview**: Debug window now accurately shows what will be generated
- **No Surprises**: Preview matches production output exactly
- **Better Testing**: Can test environment variable generation in real-time

### **For End Users:**
- **Confidence**: Users can trust the debug window preview
- **Comprehensive View**: See all environment variables that will be included
- **Real-Time Feedback**: Immediate feedback on configuration changes

This fix ensures that the debug window now provides an accurate, comprehensive preview of the environment variables that will be generated, matching the backend logic exactly and providing users with confidence in their configuration.

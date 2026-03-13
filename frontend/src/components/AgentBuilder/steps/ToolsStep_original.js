import React, { useState, useEffect } from 'react';
import { Card, Button, Input } from '../../ui';
import { STRANDS_TOOLS_CATALOG } from '../data/StrandsToolsCatalog';
import Editor from '@monaco-editor/react';

const ToolsStep = ({ agentData, updateAgentData, errors = {} }) => {
  const [activeTab, setActiveTab] = useState('strands');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTools, setSelectedTools] = useState(agentData.selectedTools || []);
  const [customTools, setCustomTools] = useState(agentData.customTools || []);
  const [uploadedTools, setUploadedTools] = useState(agentData.uploadedTools || []);
  const [toolConfigurations, setToolConfigurations] = useState(agentData.toolConfigurations || {});
  const [showConfigForTool, setShowConfigForTool] = useState(null);
  const [placeholderConfig, setPlaceholderConfig] = useState(agentData.placeholderConfig || {});
  const [showGlobalEnvVars, setShowGlobalEnvVars] = useState(false);
  const [globalEnvVars, setGlobalEnvVars] = useState(agentData.globalEnvVars || {});

  // Helper function to determine if a field should have placeholder options
  const shouldShowPlaceholderOption = (fieldName, fieldValue) => {
    const fieldLower = fieldName.toLowerCase();
    const valueLower = (fieldValue || '').toLowerCase();
    
    // Check for sensitive field names
    const sensitiveFieldNames = [
      'api', 'key', 'token', 'secret', 'password', 'auth', 'credential',
      'id', 'url', 'endpoint', 'uri', 'host', 'domain'
    ];
    
    // Check for sensitive field values (URLs, API keys, etc.)
    const sensitivePatterns = [
      /^https?:\/\//, // URLs
      /^sk-[a-zA-Z0-9]+$/, // OpenAI-style API keys
      /^[a-zA-Z0-9]{20,}$/, // Long alphanumeric strings (likely API keys)
      /^[a-zA-Z0-9_-]{20,}$/, // Long strings with underscores/dashes
      /^[a-zA-Z0-9]{8,}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/, // Email-like patterns
    ];
    
    // Check field name
    const hasSensitiveFieldName = sensitiveFieldNames.some(name => fieldLower.includes(name));
    
    // Check field value patterns
    const hasSensitiveValue = sensitivePatterns.some(pattern => pattern.test(valueLower));
    
    return hasSensitiveFieldName || hasSensitiveValue;
  };

  // Helper function to determine if auth fields should be shown based on auth type
  const shouldShowAuthField = (toolId, paramName, authType) => {
    // Tools that support conditional auth field display
    const authTools = ['http_request'];
    
    if (authTools.includes(toolId)) {
      const currentAuthType = authType || toolConfigurations[toolId]?.auth_type || 'none';
      
      // Always show non-auth fields
      if (!paramName.startsWith('auth_')) {
        return true;
      }
      
      // Show auth fields based on selected auth type
      switch (currentAuthType) {
        case 'basic':
          return ['auth_username', 'auth_password'].includes(paramName);
        case 'bearer':
          return paramName === 'auth_token';
        case 'api_key':
          return ['auth_token', 'auth_header_name'].includes(paramName);
        default:
          return false;
      }
    }
    
    // For other tools, show all fields
    return true;
  };

  // Filter to only show the approved tools
  const approvedToolIds = [
    'editor', 'file_read', 'file_write', 'environment', 'shell', 'cron',
    'python_repl', 'http_request', 'slack', 'generate_image_stability',
    'image_reader', 'generate_image', 'nova_reels', 'speak', 'use_aws',
    'calculator', 'current_time', 'load_tool', 'retrieve'
  ];

  const strandsTools = Object.values(STRANDS_TOOLS_CATALOG).filter(tool =>
    approvedToolIds.includes(tool.id)
  );

  // Tools that require explicit configuration (only show configure button for these)
  const toolsRequiringConfig = [
    'slack', 'generate_image_stability', 'generate_image', 'speak', 'use_aws', 'http_request'
  ];

  // Enhanced tool configurations
  const enhancedToolConfigs = {
    slack: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        token: { type: 'string', required: true, description: 'Slack Bot Token' },
        channel: { type: 'string', required: true, description: 'Default channel' }
      },
      environmentVariables: {
        SLACK_DEFAULT_EVENT_COUNT: { description: 'Default number of events to retrieve', default: '42', type: 'number' },
        STRANDS_SLACK_AUTO_REPLY: { description: 'Enable automatic replies to messages', default: 'false', type: 'boolean' },
        STRANDS_SLACK_LISTEN_ONLY_TAG: { description: 'Only process messages containing this tag', default: 'None', type: 'string' }
      }
    },
    shell: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {
        allowedCommands: { type: 'array', description: 'List of allowed shell commands' }
      },
      environmentVariables: {
        SHELL_DEFAULT_TIMEOUT: { description: 'Default timeout in seconds for shell commands', default: '900', type: 'number' }
      }
    },
    calculator: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        CALCULATOR_MODE: { description: 'Default calculation mode', default: 'evaluate', type: 'string' },
        CALCULATOR_PRECISION: { description: 'Number of decimal places for results', default: '10', type: 'number' },
        CALCULATOR_SCIENTIFIC: { description: 'Whether to use scientific notation for numbers', default: 'False', type: 'boolean' },
        CALCULATOR_FORCE_NUMERIC: { description: 'Force numeric evaluation of symbolic expressions', default: 'False', type: 'boolean' },
        CALCULATOR_FORCE_SCIENTIFIC_THRESHOLD: { description: 'Threshold for automatic scientific notation', default: '1e21', type: 'string' },
        CALCULATOR_DERIVE_ORDER: { description: 'Default order for derivatives', default: '1', type: 'number' },
        CALCULATOR_SERIES_POINT: { description: 'Default point for series expansion', default: '0', type: 'number' },
        CALCULATOR_SERIES_ORDER: { description: 'Default order for series expansion', default: '5', type: 'number' }
      }
    },
    current_time: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        DEFAULT_TIMEZONE: { description: 'Default timezone for current_time tool', default: 'UTC', type: 'string' }
      }
    },
    file_read: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        FILE_READ_RECURSIVE_DEFAULT: { description: 'Default setting for recursive file searching', default: 'true', type: 'boolean' },
        FILE_READ_CONTEXT_LINES_DEFAULT: { description: 'Default number of context lines around search matches', default: '2', type: 'number' },
        FILE_READ_START_LINE_DEFAULT: { description: 'Default starting line number for lines mode', default: '0', type: 'number' },
        FILE_READ_CHUNK_OFFSET_DEFAULT: { description: 'Default byte offset for chunk mode', default: '0', type: 'number' },
        FILE_READ_DIFF_TYPE_DEFAULT: { description: 'Default diff type for file comparisons', default: 'unified', type: 'string' },
        FILE_READ_USE_GIT_DEFAULT: { description: 'Default setting for using git in time machine mode', default: 'true', type: 'boolean' },
        FILE_READ_NUM_REVISIONS_DEFAULT: { description: 'Default number of revisions to show in time machine mode', default: '5', type: 'number' }
      }
    },
    editor: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        EDITOR_DIR_TREE_MAX_DEPTH: { description: 'Maximum depth for directory tree visualization', default: '2', type: 'number' },
        EDITOR_DEFAULT_STYLE: { description: 'Default style for output panels', default: 'default', type: 'string' },
        EDITOR_DEFAULT_LANGUAGE: { description: 'Default language for syntax highlighting', default: 'python', type: 'string' }
      }
    },
    environment: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        ENV_VARS_MASKED_DEFAULT: { description: 'Default setting for masking sensitive values', default: 'true', type: 'boolean' }
      }
    },
    python_repl: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {},
      environmentVariables: {
        PYTHON_REPL_BINARY_MAX_LEN: { description: 'Maximum length for binary content before truncation', default: '100', type: 'number' }
      }
    },
    file_write: {
      requiresConfig: false,
      asyncSupported: false,
      configFields: {
        allowedPaths: { type: 'array', description: 'Allowed file paths' }
      }
    },
    generate_image_stability: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        apiKey: { type: 'string', required: true, description: 'Stability AI API Key' },
        model: { type: 'select', options: ['stable-diffusion-v1-6', 'stable-diffusion-xl-1024-v1-0'], default: 'stable-diffusion-v1-6' }
      },
      environmentVariables: {
        AWS_REGION: { description: 'Default AWS region for AWS operations', default: 'us-west-2', type: 'string' }
      }
    },
    generate_image: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        apiKey: { type: 'string', required: true, description: 'OpenAI API Key' },
        model: { type: 'select', options: ['dall-e-2', 'dall-e-3'], default: 'dall-e-3' }
      },
      environmentVariables: {
        AWS_REGION: { description: 'Default AWS region for AWS operations', default: 'us-west-2', type: 'string' }
      }
    },
    speak: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        apiKey: { type: 'string', required: true, description: 'OpenAI API Key' },
        voice: { type: 'select', options: ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer'], default: 'alloy' }
      },
      environmentVariables: {
        SPEAK_DEFAULT_STYLE: { description: 'Default style for status messages', default: 'green', type: 'string' },
        SPEAK_DEFAULT_MODE: { description: 'Default speech mode (fast/polly)', default: 'fast', type: 'select', options: ['fast', 'polly'] },
        SPEAK_DEFAULT_VOICE_ID: { description: 'Default Polly voice ID', default: 'Joanna', type: 'string' },
        SPEAK_DEFAULT_OUTPUT_PATH: { description: 'Default audio output path', default: 'speech_output.mp3', type: 'string' },
        SPEAK_DEFAULT_PLAY_AUDIO: { description: 'Whether to play audio by default', default: 'True', type: 'boolean' }
      }
    },
    use_aws: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        accessKeyId: { type: 'string', required: true, description: 'AWS Access Key ID' },
        secretAccessKey: { type: 'string', required: true, description: 'AWS Secret Access Key' },
        region: { type: 'string', default: 'us-west-2', description: 'AWS Region' }
      },
      environmentVariables: {
        AWS_REGION: { description: 'Default AWS region for AWS operations', default: 'us-west-2', type: 'string' },
        AWS_PROFILE: { description: 'AWS profile name to use from ~/.aws/credentials', default: 'default', type: 'string' }
      }
    },
    http_request: {
      requiresConfig: true,
      asyncSupported: true,
      configFields: {
        authType: { type: 'select', options: ['none', 'basic', 'bearer', 'api_key'], default: 'none', description: 'Authentication Type' },
        authUsername: { type: 'string', required: false, description: 'Username for basic auth' },
        authPassword: { type: 'string', required: false, description: 'Password for basic auth' },
        authToken: { type: 'string', required: false, description: 'Bearer token or API key' },
        authHeaderName: { type: 'string', required: false, default: 'Authorization', description: 'Header name for API key auth' }
      },
      environmentVariables: {
        HTTP_REQUEST_DEFAULT_TIMEOUT: { description: 'Default timeout for HTTP requests', default: '30.0', type: 'number' },
        HTTP_REQUEST_MAX_RETRIES: { description: 'Maximum number of retries', default: '3', type: 'number' },
        HTTP_REQUEST_RETRY_DELAY: { description: 'Delay between retries in seconds', default: '1', type: 'number' },
        HTTP_REQUEST_BASIC_USERNAME: { description: 'Username for basic authentication', default: '', type: 'string' },
        HTTP_REQUEST_BASIC_PASSWORD: { description: 'Password for basic authentication', default: '', type: 'string' },
        HTTP_REQUEST_BEARER_TOKEN: { description: 'Bearer token for authentication', default: '', type: 'string' },
        HTTP_REQUEST_API_KEY: { description: 'API key for authentication', default: '', type: 'string' },
        HTTP_REQUEST_API_KEY_HEADER: { description: 'Header name for API key', default: 'Authorization', type: 'string' },
        HTTP_REQUEST_VERIFY_SSL: { description: 'Verify SSL certificates', default: 'true', type: 'boolean' },
        HTTP_REQUEST_USER_AGENT: { description: 'User agent string', default: 'Strands-HTTP-Client/1.0', type: 'string' },
        HTTP_REQUEST_MAX_REDIRECTS: { description: 'Maximum number of redirects', default: '5', type: 'number' }
      }
    },


  };

  // Marketplace tools - will be fetched from actual marketplace API
  const marketplaceTools = [];

  useEffect(() => {
    updateAgentData({
      selectedTools,
      customTools,
      uploadedTools,
      toolConfigurations,
      placeholderConfig,
      globalEnvVars
    });
  }, [selectedTools, customTools, uploadedTools, toolConfigurations, placeholderConfig, globalEnvVars, updateAgentData]);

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
    
    // If auth_type is being changed, clear other auth fields to avoid confusion
    if (config.auth_type && config.auth_type !== 'none') {
      const currentConfig = newToolConfigurations[toolId];
      const authTools = ['http_request', 'mcp'];
      
      if (authTools.includes(toolId)) {
        // Clear auth fields that are not relevant to the new auth type
        const fieldsToClear = {};
        
        switch (config.auth_type) {
          case 'basic':
            // Clear bearer and api_key fields
            fieldsToClear.auth_token = '';
            fieldsToClear.auth_header_name = '';
            break;
          case 'bearer':
            // Clear basic and api_key fields
            fieldsToClear.auth_username = '';
            fieldsToClear.auth_password = '';
            fieldsToClear.auth_header_name = '';
            break;
          case 'api_key':
            // Clear basic and bearer fields
            fieldsToClear.auth_username = '';
            fieldsToClear.auth_password = '';
            break;
          default:
            // Clear all auth fields
            fieldsToClear.auth_username = '';
            fieldsToClear.auth_password = '';
            fieldsToClear.auth_token = '';
            fieldsToClear.auth_header_name = '';
        }
        
        newToolConfigurations[toolId] = { ...currentConfig, ...fieldsToClear };
      }
    }
    
    setToolConfigurations(newToolConfigurations);
    updateAgentData({ toolConfigurations: newToolConfigurations });
  };





  const handlePlaceholderConfigChange = (toolId, field, usePlaceholder) => {
    setPlaceholderConfig(prev => ({
      ...prev,
      [toolId]: {
        ...prev[toolId],
        [field]: usePlaceholder
      }
    }));
    updateAgentData({ placeholderConfig: {
      ...placeholderConfig,
      [toolId]: {
        ...placeholderConfig[toolId],
        [field]: usePlaceholder
      }
    }});
  };

  const handleCustomToolAdd = () => {
    const newTool = {
      id: `custom_${Date.now()}`,
      code: '',
      requirements: ['python-dotenv'],
      environmentVariables: {},
      envVarsPlaceholders: {},
      publishToMarketplace: false,
      isPublic: false,
      usePlaceholders: false
    };
    
    // Generate initial code
    newTool.code = generateCodeWithEnvVars(newTool);
    
    const newCustomTools = [...customTools, newTool];
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  const handleCustomToolUpdate = (index, field, value) => {
    const newCustomTools = customTools.map((tool, i) => {
      if (i === index) {
        const updatedTool = { ...tool, [field]: value };
        
        // If updating environment variables, also update the code
        if (field === 'environmentVariables') {
          updatedTool.code = generateCodeWithEnvVars(updatedTool);
        }
        
        return updatedTool;
      }
      return tool;
    });
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  // Function to generate code with environment variables
  const generateCodeWithEnvVars = (tool) => {
    const envVars = tool.environmentVariables || {};
    const envVarNames = Object.keys(envVars).filter(name => envVars[name]); // Only include non-empty variables
    
    let code = `import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@tool
def my_tool(param1: str) -> str:
    """Tool description.
    
    Args:
        param1: Description of parameter
        
    Returns:
        str: Description of return value
    """
    # Access environment variables`;

    // Add environment variable access code for each configured variable
    if (envVarNames.length > 0) {
      code += '\n';
      envVarNames.forEach(varName => {
        const varNameLower = varName.toLowerCase().replace(/[^a-z0-9]/g, '_');
        code += `    ${varNameLower} = os.getenv('${varName}')\n`;
      });
      code += '\n    # Your tool implementation here';
    } else {
      code += `
    # api_key = os.getenv('MY_API_KEY')
    # base_url = os.getenv('MY_BASE_URL')
    
    # Your tool implementation here`;
    }
    
    code += `
    result = f"Processed: {param1}"
    return result`;
    
    return code;
  };

  const handleCustomToolDelete = (index) => {
    const newCustomTools = customTools.filter((_, i) => i !== index);
    setCustomTools(newCustomTools);
    updateAgentData({ customTools: newCustomTools });
  };

  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file && file.type === 'application/json') {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const toolSpec = JSON.parse(e.target.result);
          
          const newTool = {
            id: `uploaded_${Date.now()}`,
            name: toolSpec.name || 'Uploaded Tool',
            description: toolSpec.description || '',
            code: toolSpec.code || JSON.stringify(toolSpec, null, 2),
            requirements: toolSpec.requirements || [],
            environmentVariables: toolSpec.environmentVariables || {},
            envVarsPlaceholders: toolSpec.envVarsPlaceholders || {},
            publishToMarketplace: false
          };
          
          const newUploadedTools = [...uploadedTools, newTool];
          setUploadedTools(newUploadedTools);
          updateAgentData({ uploadedTools: newUploadedTools });
          
          // Reset file input
          event.target.value = '';
        } catch (error) {
          alert('Invalid JSON file: ' + error.message);
        }
      };
      reader.readAsText(file);
    } else {
      alert('Please select a valid JSON file');
    }
  };

  const handleUploadedToolUpdate = (index, field, value) => {
    const newUploadedTools = uploadedTools.map((tool, i) => 
      i === index ? { ...tool, [field]: value } : tool
    );
    setUploadedTools(newUploadedTools);
    updateAgentData({ uploadedTools: newUploadedTools });
  };

  const handleUploadedToolDelete = (index) => {
    const newUploadedTools = uploadedTools.filter((_, i) => i !== index);
    setUploadedTools(newUploadedTools);
    updateAgentData({ uploadedTools: newUploadedTools });
  };

  const renderToolCard = (tool) => {
    const isSelected = selectedTools.includes(tool.id);
    const needsConfig = toolsRequiringConfig.includes(tool.id);
    const enhancedConfig = enhancedToolConfigs[tool.id];
    const showConfig = showConfigForTool === tool.id;

    return (
      <Card
        key={tool.id}
        style={{
          marginBottom: 16,
          cursor: 'pointer',
          transition: 'all 0.2s',
          border: isSelected ? '2px solid #61dafb' : '1px solid #3B4252',
          backgroundColor: isSelected ? '#61dafb10' : 'transparent'
        }}
        onClick={() => handleToolToggle(tool.id)}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span style={{ fontSize: 24 }}>{tool.icon}</span>
            <div>
              <h3 style={{ color: '#D8DEE9', fontSize: 16, margin: 0, fontWeight: 600 }}>{tool.name}</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: '4px 0', opacity: 0.8 }}>{tool.description}</p>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 8 }}>
                <span style={{
                  background: '#3B4252',
                  color: '#D8DEE9',
                  padding: '2px 8px',
                  borderRadius: 4,
                  fontSize: 12
                }}>{tool.category}</span>


                {enhancedConfig?.asyncSupported && (
                  <span style={{
                    background: '#A3BE8C20',
                    color: '#A3BE8C',
                    padding: '2px 8px',
                    borderRadius: 4,
                    fontSize: 12
                  }}>
                    Async
                  </span>
                )}
              </div>
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            {isSelected && (enhancedConfig?.configFields || tool.parameters) && (
              <Button
                size="small"
                variant="outline"
                onClick={(e) => {
                  e.stopPropagation();
                  setShowConfigForTool(showConfig ? null : tool.id);
                }}
              >
                {showConfig ? 'Hide Config' : 'Configure'}
              </Button>
            )}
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
          </div>
        </div>

        {isSelected && showConfig && (
          <div style={{ borderTop: '1px solid #3B4252', padding: 16 }} onClick={(e) => e.stopPropagation()}>
            <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>Environment Variables Configuration</h4>
            
            <p style={{ color: '#81A1C1', fontSize: 12, margin: '0 0 16px', fontStyle: 'italic' }}>
              Configure environment variables for this tool. These will be included in the generated .env file.
            </p>
            
            {enhancedConfig && enhancedConfig.configFields && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>


                {enhancedConfig.configFields && Object.entries(enhancedConfig.configFields)
                  .filter(([field, config]) => {
                    // For auth tools, only show non-auth fields in enhanced config
                    const authTools = ['http_request'];
                    if (authTools.includes(tool.id) && field.startsWith('auth')) {
                      return false; // Don't show auth fields in enhanced config
                    }
                    return true; // Show all other fields
                  })
                  .map(([field, config]) => (
                    <div key={field}>
                      <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                        {config.description}
                      </label>
                      {config.type === 'string' && (
                        <Input
                          type="text"
                          placeholder={config.placeholder || ''}
                          value={toolConfigurations[tool.id]?.[field] || ''}
                          onChange={(e) => handleToolConfigChange(tool.id, { [field]: e.target.value })}
                          required={config.required}
                        />
                      )}
                      {config.type === 'select' && (
                        <select
                          style={{
                            width: '100%',
                            padding: '8px 12px',
                            border: '1px solid #3B4252',
                            borderRadius: 6,
                            backgroundColor: '#2E3440',
                            color: '#D8DEE9',
                            outline: 'none'
                          }}
                          value={toolConfigurations[tool.id]?.[field] || config.default}
                          onChange={(e) => handleToolConfigChange(tool.id, { [field]: e.target.value })}
                        >
                          {config.options.map(option => (
                            <option key={option} value={option}>{option}</option>
                          ))}
                        </select>
                      )}
                      {config.type === 'boolean' && (
                        <input
                          type="checkbox"
                          checked={toolConfigurations[tool.id]?.[field] || config.default}
                          onChange={(e) => handleToolConfigChange(tool.id, { [field]: e.target.checked })}
                          style={{ borderRadius: 4 }}
                        />
                      )}
                      
                      {/* Placeholder Configuration for Marketplace Export - Only for sensitive fields */}
                      {(config.type === 'string' || config.type === 'select') && 
                       shouldShowPlaceholderOption(field, toolConfigurations[tool.id]?.[field]) && (
                        <div style={{ marginTop: 8, padding: 8, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                          <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                            <input
                              type="checkbox"
                              checked={placeholderConfig[tool.id]?.[field] || false}
                              onChange={(e) => handlePlaceholderConfigChange(tool.id, field, e.target.checked)}
                              style={{ margin: 0, borderRadius: 4 }}
                            />
                            <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                              🔒 Replace with placeholder when publishing to marketplace
                            </span>
                          </label>
                          <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                            This ensures sensitive configuration values are not exposed in public marketplace versions
                          </p>
                        </div>
                      )}
                    </div>
                  ))}
              </div>
            )}

            {tool.parameters && Object.keys(tool.parameters).length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                {/* First render non-auth parameters */}
                {Object.entries(tool.parameters)
                  .filter(([paramName, param]) => paramName !== 'auth_type' && !paramName.startsWith('auth_'))
                  .map(([paramName, param]) => (
                    <div key={paramName} style={{ marginBottom: 12 }}>
                      <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                        {param.description}
                      </label>
                      {param.type === 'string' && (
                        <Input
                          type="text"
                          placeholder={param.placeholder}
                          value={toolConfigurations[tool.id]?.[paramName] || ''}
                          onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                          required={param.required}
                        />
                      )}
                      {param.type === 'select' && (
                        <select
                          style={{
                            width: '100%',
                            padding: '8px 12px',
                            border: '1px solid #3B4252',
                            borderRadius: 6,
                            backgroundColor: '#2E3440',
                            color: '#D8DEE9',
                            outline: 'none'
                          }}
                          value={toolConfigurations[tool.id]?.[paramName] || param.default}
                          onChange={(e) => {
                            const newValue = e.target.value;
                            handleToolConfigChange(tool.id, { [paramName]: newValue });
                            
                            // If this is auth_type, we need to force a re-render to show/hide auth fields
                            if (paramName === 'auth_type') {
                              // Force re-render by updating state
                              setTimeout(() => {
                                setToolConfigurations(prev => ({ ...prev }));
                              }, 0);
                            }
                          }}
                        >
                          {param.options.map(option => (
                            <option key={option} value={option}>{option}</option>
                          ))}
                        </select>
                      )}
                      {param.type === 'textarea' && (
                        <textarea
                          style={{
                            width: '100%',
                            padding: '8px 12px',
                            border: '1px solid #3B4252',
                            borderRadius: 6,
                            backgroundColor: '#2E3440',
                            color: '#D8DEE9',
                            outline: 'none',
                            minHeight: '80px',
                            resize: 'vertical'
                          }}
                          placeholder={param.placeholder}
                          value={toolConfigurations[tool.id]?.[paramName] || ''}
                          onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                          required={param.required}
                        />
                      )}
                      {param.type === 'number' && (
                        <Input
                          type="number"
                          placeholder={param.placeholder}
                          value={toolConfigurations[tool.id]?.[paramName] || param.default || ''}
                          onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                          required={param.required}
                        />
                      )}
                      
                      {/* Placeholder Configuration for Marketplace Export - Only for sensitive fields */}
                      {(param.type === 'string' || param.type === 'select' || param.type === 'textarea' || param.type === 'number') && 
                       shouldShowPlaceholderOption(paramName, toolConfigurations[tool.id]?.[paramName]) && (
                        <div style={{ marginTop: 8, padding: 8, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                          <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                            <input
                              type="checkbox"
                              checked={placeholderConfig[tool.id]?.[paramName] || false}
                              onChange={(e) => handlePlaceholderConfigChange(tool.id, paramName, e.target.checked)}
                              style={{ margin: 0, borderRadius: 4 }}
                            />
                            <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                              🔒 Replace with placeholder when publishing to marketplace
                            </span>
                          </label>
                          <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                            This ensures sensitive configuration values are not exposed in public marketplace versions
                          </p>
                        </div>
                      )}
                    </div>
                  ))}

                {/* Render auth_type field in basic parameters */}
                {tool.parameters.auth_type && (
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                      {tool.parameters.auth_type.description}
                    </label>
                    <select
                      style={{
                        width: '100%',
                        padding: '8px 12px',
                        border: '1px solid #3B4252',
                        borderRadius: 6,
                        backgroundColor: '#2E3440',
                        color: '#D8DEE9',
                        outline: 'none'
                      }}
                      value={toolConfigurations[tool.id]?.auth_type || tool.parameters.auth_type.default}
                      onChange={(e) => {
                        const newValue = e.target.value;
                        handleToolConfigChange(tool.id, { auth_type: newValue });
                        
                        // Force re-render to show/hide auth fields
                        setTimeout(() => {
                          setToolConfigurations(prev => ({ ...prev }));
                        }, 0);
                      }}
                    >
                      {tool.parameters.auth_type.options.map(option => (
                        <option key={option} value={option}>{option}</option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Then render auth parameters in a separate section */}
                {(() => {
                  const authParams = Object.entries(tool.parameters)
                    .filter(([paramName, param]) => paramName.startsWith('auth_'))
                    .filter(([paramName, param]) => shouldShowAuthField(tool.id, paramName));
                  
                  if (authParams.length === 0) return null;
                  
                  return (
                    <div style={{ 
                      borderTop: '1px solid #3B4252', 
                      paddingTop: 16,
                      marginTop: 8
                    }}>
                      <h5 style={{ 
                        color: '#A3BE8C', 
                        fontSize: 14, 
                        fontWeight: 600, 
                        margin: '0 0 12px',
                        display: 'flex',
                        alignItems: 'center',
                        gap: 8
                      }}>
                        🔐 Authentication Configuration
                      </h5>
                      {authParams.map(([paramName, param]) => (
                        <div key={paramName} style={{ marginBottom: 12 }}>
                          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                            {param.description}
                          </label>
                          {param.type === 'string' && (
                            <Input
                              type="text"
                              placeholder={param.placeholder}
                              value={toolConfigurations[tool.id]?.[paramName] || ''}
                              onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                              required={param.required}
                            />
                          )}
                          {param.type === 'select' && (
                            <select
                              style={{
                                width: '100%',
                                padding: '8px 12px',
                                border: '1px solid #3B4252',
                                borderRadius: 6,
                                backgroundColor: '#2E3440',
                                color: '#D8DEE9',
                                outline: 'none'
                              }}
                              value={toolConfigurations[tool.id]?.[paramName] || param.default}
                              onChange={(e) => {
                                const newValue = e.target.value;
                                handleToolConfigChange(tool.id, { [paramName]: newValue });
                                
                                // If this is auth_type, we need to force a re-render to show/hide auth fields
                                if (paramName === 'auth_type') {
                                  // Force re-render by updating state
                                  setTimeout(() => {
                                    setToolConfigurations(prev => ({ ...prev }));
                                  }, 0);
                                }
                              }}
                            >
                              {param.options.map(option => (
                                <option key={option} value={option}>{option}</option>
                              ))}
                            </select>
                          )}
                          {param.type === 'textarea' && (
                            <textarea
                              style={{
                                width: '100%',
                                padding: '8px 12px',
                                border: '1px solid #3B4252',
                                borderRadius: 6,
                                backgroundColor: '#2E3440',
                                color: '#D8DEE9',
                                outline: 'none',
                                minHeight: '80px',
                                resize: 'vertical'
                              }}
                              placeholder={param.placeholder}
                              value={toolConfigurations[tool.id]?.[paramName] || ''}
                              onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                              required={param.required}
                            />
                          )}
                          {param.type === 'number' && (
                            <Input
                              type="number"
                              placeholder={param.placeholder}
                              value={toolConfigurations[tool.id]?.[paramName] || param.default || ''}
                              onChange={(e) => handleToolConfigChange(tool.id, { [paramName]: e.target.value })}
                              required={param.required}
                            />
                          )}
                          
                          {/* Placeholder Configuration for Marketplace Export - Only for sensitive fields */}
                          {(param.type === 'string' || param.type === 'select' || param.type === 'textarea' || param.type === 'number') && 
                           shouldShowPlaceholderOption(paramName, toolConfigurations[tool.id]?.[paramName]) && (
                            <div style={{ marginTop: 8, padding: 8, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                              <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                                <input
                                  type="checkbox"
                                  checked={placeholderConfig[tool.id]?.[paramName] || false}
                                  onChange={(e) => handlePlaceholderConfigChange(tool.id, paramName, e.target.checked)}
                                  style={{ margin: 0, borderRadius: 4 }}
                                />
                                <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                                  🔒 Replace with placeholder when publishing to marketplace
                                </span>
                              </label>
                              <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                                This ensures sensitive configuration values are not exposed in public marketplace versions
                              </p>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  );
                })()}
              </div>
            )}

                            {(!enhancedConfig || !enhancedConfig.configFields) && 
             (!tool.parameters || Object.keys(tool.parameters).length === 0) && (
              <div style={{ padding: 16, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                <p style={{ color: '#A3BE8C', fontSize: 13, margin: 0, fontWeight: 600 }}>
                  ✓ No configuration required
                </p>
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  This tool works out-of-the-box without any additional configuration.
                </p>
              </div>
            )}

            {/* Environment Variables Section */}
            {(enhancedConfig?.environmentVariables || tool.environment_variables?.length > 0) && (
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
                
                                  {/* Enhanced Config Environment Variables */}
                  {enhancedConfig?.environmentVariables && Object.entries(enhancedConfig.environmentVariables).map(([varName, config]) => {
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
                
                {/* Tool Catalog Environment Variables */}
                {tool.environment_variables?.length > 0 && (
                  <div>
                    <p style={{ color: '#D8DEE9', fontSize: 11, margin: '8px 0 4px', fontWeight: 600 }}>
                      Additional Supported Environment Variables:
                    </p>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                      {tool.environment_variables.map(varName => (
                        <span key={varName} style={{
                          padding: '2px 6px',
                          backgroundColor: '#4C566A',
                          borderRadius: 3,
                          fontSize: 10,
                          color: '#D8DEE9',
                          fontFamily: 'monospace'
                        }}>
                          {varName}
                        </span>
                      ))}
                    </div>
                    <p style={{ color: '#81A1C1', fontSize: 9, margin: '8px 0 0', fontStyle: 'italic' }}>
                      Set these environment variables in your deployment environment to configure tool behavior.
                    </p>
                  </div>
                )}

                {/* Environment Variables Configuration Options */}
                <div style={{ marginTop: 16, padding: 12, backgroundColor: '#3B4252', borderRadius: 4 }}>
                  <h6 style={{ color: '#A3BE8C', fontSize: 12, margin: '0 0 8px', fontWeight: 600 }}>
                    Configuration Options
                  </h6>
                  
                  <div>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                      <input
                        type="checkbox"
                        checked={toolConfigurations[tool.id]?.envVarsConfig?.usePlaceholders || false}
                        onChange={(e) => {
                          const newConfig = { 
                            ...toolConfigurations[tool.id], 
                            envVarsConfig: {
                              ...toolConfigurations[tool.id]?.envVarsConfig,
                              usePlaceholders: e.target.checked
                            }
                          };
                          handleToolConfigChange(tool.id, newConfig);
                        }}
                        style={{ borderRadius: 4 }}
                      />
                      <span style={{ color: '#D8DEE9', fontSize: 11 }}>
                        Use placeholders for marketplace exports
                      </span>
                    </label>
                    <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Replace sensitive values with placeholders when publishing to marketplace
                    </p>
                  </div>
                  
                  <div style={{ marginTop: 12 }}>
                    <label style={{ color: '#D8DEE9', fontSize: 11, fontWeight: 600, display: 'block', marginBottom: 4 }}>
                      Environment File Section Name
                    </label>
                    <Input
                      type="text"
                      placeholder={`${tool.name} Tool Environment Variables`}
                      value={toolConfigurations[tool.id]?.envVarsConfig?.sectionName || ''}
                      onChange={(e) => {
                        const newConfig = { 
                          ...toolConfigurations[tool.id], 
                          envVarsConfig: {
                            ...toolConfigurations[tool.id]?.envVarsConfig,
                            sectionName: e.target.value
                          }
                        };
                        handleToolConfigChange(tool.id, newConfig);
                      }}
                      style={{ fontSize: 11, padding: '4px 8px' }}
                    />
                    <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Custom name for this tool's environment variables section in .env file
                    </p>
                  </div>
                </div>
                  </>
                )}
              </div>
            )}
          </div>
        )}
      </Card>
    );
  };

  const renderMarketplaceTool = (tool) => (
    <Card key={tool.id} style={{ marginBottom: 16, padding: 16 }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
          <span style={{ fontSize: 24 }}>{tool.icon}</span>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <h3 style={{ color: '#D8DEE9', fontSize: 16, margin: 0, fontWeight: 600 }}>{tool.name}</h3>
              <span style={{
                background: '#61dafb20',
                color: '#61dafb',
                padding: '2px 8px',
                borderRadius: 4,
                fontSize: 12
              }}>{tool.price}</span>
            </div>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: '4px 0', opacity: 0.8 }}>{tool.description}</p>
            <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginTop: 8, fontSize: 12, color: '#81A1C1' }}>
              <span>By {tool.author}</span>
              <span>📥 {tool.downloads.toLocaleString()}</span>
              <span>⭐ {tool.rating}</span>
            </div>
          </div>
        </div>
        <Button size="small" variant="outline">
          Add to Project
        </Button>
      </div>
    </Card>
  );

  const filteredTools = strandsTools.filter(tool =>
    tool.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    tool.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const filteredMarketplaceTools = marketplaceTools.filter(tool =>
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
                  <option value="enabled">enabled</option>
                  <option value="disabled">disabled</option>
                </select>
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Enable rich UI for tools (Default: disabled)
                </p>
              </div>



              <div>
                <label style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 600, display: 'block', marginBottom: 4 }}>
                  LOG_LEVEL
                </label>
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
                  value={globalEnvVars.LOG_LEVEL || 'WARNING'}
                  onChange={(e) => {
                    const newGlobalEnvVars = { ...globalEnvVars, LOG_LEVEL: e.target.value };
                    setGlobalEnvVars(newGlobalEnvVars);
                    updateAgentData({ globalEnvVars: newGlobalEnvVars });
                  }}
                >
                  <option value="DEBUG">DEBUG</option>
                  <option value="INFO">INFO</option>
                  <option value="WARNING">WARNING</option>
                  <option value="ERROR">ERROR</option>
                </select>
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Logging level for all tools
                </p>
              </div>
            </div>
          </div>
        )}
      </Card>



      {/* Tab Navigation */}
      <div style={{ borderBottom: '1px solid #3B4252', marginBottom: 24 }}>
        <nav style={{ display: 'flex', gap: 32, marginBottom: -1 }}>
          {['strands', 'marketplace', 'custom', 'uploaded'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              style={{
                padding: '8px 4px',
                borderBottom: `2px solid ${activeTab === tab ? '#61dafb' : 'transparent'}`,
                color: activeTab === tab ? '#61dafb' : '#81A1C1',
                fontSize: 14,
                fontWeight: 500,
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                textTransform: 'capitalize'
              }}
            >
              {tab === 'strands' ? 'Strands Tools' : tab}
            </button>
          ))}
        </nav>
      </div>

      {/* Search */}
      <div style={{ position: 'relative', marginBottom: 24 }}>
        <Input
          type="text"
          placeholder="Search tools..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          style={{ paddingLeft: 40 }}
        />
        <svg style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', width: 16, height: 16, color: '#81A1C1' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
      </div>

      {/* Tab Content */}
      <div style={{ minHeight: 400 }}>
        {activeTab === 'strands' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Built-in Strands Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Select from approved Strands tools. Most tools work out-of-the-box, but some require configuration.
              </p>
            </div>
            {filteredTools.map(renderToolCard)}
          </div>
        )}

        {activeTab === 'marketplace' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Tool Marketplace</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Browse and add tools from the community marketplace.
              </p>
            </div>
            {filteredMarketplaceTools.map(renderMarketplaceTool)}
          </div>
        )}

        {activeTab === 'custom' && (
          <div>
            <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Custom Tools</h3>
                <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                  Create your own tools using Python functions with the @tool decorator.
                </p>
              </div>
              <Button onClick={handleCustomToolAdd} variant="outline">
                Add Custom Tool
              </Button>
            </div>
            
            {customTools.map((tool, index) => (
              <Card key={index} style={{ marginBottom: 16, padding: 16 }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                  <div>
                    <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>Tool Code</label>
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
                  
                  {/* Environment Variables Configuration */}
                  <div>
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
                  <div style={{ 
                    padding: 12, 
                    backgroundColor: '#3B4252', 
                    borderRadius: 4,
                    border: '1px solid #4C566A'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                      <span style={{ color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>🚀 Marketplace Publishing</span>
                    </div>
                    
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <input
                          type="checkbox"
                          checked={tool.publishToMarketplace || false}
                          onChange={(e) => handleCustomToolUpdate(index, 'publishToMarketplace', e.target.checked)}
                          style={{ borderRadius: 4 }}
                        />
                        <label style={{ color: '#D8DEE9', fontSize: 12 }}>
                          Allow tool to be made available in marketplace separately
                        </label>
                      </div>
                    </div>
                  </div>
                  
                  <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                    <Button
                      variant="outline"
                      size="small"
                      onClick={() => handleCustomToolDelete(index)}
                      style={{ color: '#BF616A' }}
                    >
                      Delete Tool
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        {activeTab === 'uploaded' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Upload Tool Specification</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: '0 0 16px', opacity: 0.8 }}>
                Upload a JSON file containing tool specifications to add custom tools.
              </p>
              
              <div style={{
                border: '2px dashed #3B4252',
                borderRadius: 8,
                padding: 24,
                textAlign: 'center',
                marginBottom: 24
              }}>
                <input
                  type="file"
                  accept=".json"
                  onChange={handleFileUpload}
                  style={{ display: 'none' }}
                  id="tool-upload"
                />
                <label htmlFor="tool-upload" style={{ cursor: 'pointer' }}>
                  <svg style={{ margin: '0 auto', height: 48, width: 48, color: '#81A1C1' }} stroke="currentColor" fill="none" viewBox="0 0 48 48">
                    <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                  <p style={{ margin: '8px 0 0', color: '#D8DEE9', fontSize: 14 }}>Click to upload tool specification JSON</p>
                  <p style={{ color: '#81A1C1', fontSize: 12, margin: 0 }}>Supports .json files</p>
                </label>
              </div>
            </div>
            
            {/* Display Uploaded Tools */}
            {uploadedTools.length > 0 && (
              <div>
                <h4 style={{ color: '#D8DEE9', fontSize: 16, margin: '0 0 16px', fontWeight: 600 }}>
                  Uploaded Tools ({uploadedTools.length})
                </h4>
                
                {uploadedTools.map((tool, index) => (
                  <Card key={index} style={{ marginBottom: 16, padding: 16 }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                        <div>
                          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>Tool Name</label>
                          <Input
                            type="text"
                            value={tool.name}
                            onChange={(e) => handleUploadedToolUpdate(index, 'name', e.target.value)}
                            placeholder="Tool name"
                          />
                        </div>
                        <div>
                          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>Description</label>
                          <Input
                            type="text"
                            value={tool.description}
                            onChange={(e) => handleUploadedToolUpdate(index, 'description', e.target.value)}
                            placeholder="Tool description"
                          />
                        </div>
                      </div>
                      
                      <div>
                        <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>Tool Code</label>
                        <div style={{ border: '1px solid #4C566A', borderRadius: 4, overflow: 'hidden' }}>
                          <Editor
                            height="200px"
                            defaultLanguage="python"
                            value={tool.code}
                            onChange={(value) => handleUploadedToolUpdate(index, 'code', value || '')}
                            theme="vs-dark"
                            options={{
                              minimap: { enabled: false },
                              fontSize: 12,
                              lineNumbers: 'on',
                              wordWrap: 'on',
                              folding: true,
                              automaticLayout: true
                            }}
                          />
                        </div>
                      </div>
                      
                      {/* Environment Variables for Uploaded Tools */}
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>🌍 Environment Variables</label>
                          <Button
                            size="small"
                            variant="outline"
                            onClick={() => {
                              const newEnvVars = { ...tool.environmentVariables };
                              const newVarName = `ENV_VAR_${Object.keys(newEnvVars).length + 1}`;
                              newEnvVars[newVarName] = '';
                              handleUploadedToolUpdate(index, 'environmentVariables', newEnvVars);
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
                                  handleUploadedToolUpdate(index, 'environmentVariables', newEnvVars);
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
                                  handleUploadedToolUpdate(index, 'environmentVariables', newEnvVars);
                                }}
                                style={{ flex: 1, fontSize: 12 }}
                              />
                              <Button
                                size="small"
                                variant="outline"
                                onClick={() => {
                                  const newEnvVars = { ...tool.environmentVariables };
                                  delete newEnvVars[varName];
                                  handleUploadedToolUpdate(index, 'environmentVariables', newEnvVars);
                                }}
                                style={{ color: '#BF616A', minWidth: 'auto', padding: '4px 8px' }}
                              >
                                ×
                              </Button>
                            </div>
                            
                            {/* Placeholder checkbox for each uploaded environment variable */}
                            <div style={{ display: 'flex', alignItems: 'center', gap: 8, paddingTop: 8, borderTop: '1px solid #3B4252' }}>
                              <input
                                type="checkbox"
                                checked={tool.envVarsPlaceholders?.[varName] || false}
                                onChange={(e) => {
                                  const newEnvVarsPlaceholders = { ...tool.envVarsPlaceholders };
                                  newEnvVarsPlaceholders[varName] = e.target.checked;
                                  handleUploadedToolUpdate(index, 'envVarsPlaceholders', newEnvVarsPlaceholders);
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
                      <div style={{ 
                        padding: 12, 
                        backgroundColor: '#3B4252', 
                        borderRadius: 4,
                        border: '1px solid #4C566A'
                      }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                          <span style={{ color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>🚀 Marketplace Publishing</span>
                        </div>
                        
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <input
                              type="checkbox"
                              checked={tool.publishToMarketplace || false}
                              onChange={(e) => handleUploadedToolUpdate(index, 'publishToMarketplace', e.target.checked)}
                              style={{ borderRadius: 4 }}
                            />
                            <label style={{ color: '#D8DEE9', fontSize: 12 }}>
                              Allow tool to be made available in marketplace separately
                            </label>
                          </div>
                        </div>
                      </div>
                      
                      <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                        <Button
                          variant="outline"
                          size="small"
                          onClick={() => handleUploadedToolDelete(index)}
                          style={{ color: '#BF616A' }}
                        >
                          Delete Tool
                        </Button>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ToolsStep; 
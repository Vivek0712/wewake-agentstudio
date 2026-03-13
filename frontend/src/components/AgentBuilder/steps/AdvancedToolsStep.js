import React, { useState, useEffect } from 'react';
import { Button, Card, Input, TextArea } from '../../ui';

const agentCoreTools = [
  {
    id: 'code_interpreter',
    name: 'Code Interpreter',
    description: 'Execute code in a secure sandbox environment with AWS Bedrock AgentCore',
    category: 'development',
    icon: '💻',
    agentCore: true,
    requiresConfig: true,
    configFields: {
      region: { type: 'select', options: ['us-west-2', 'us-east-1', 'eu-west-1'], default: 'us-west-2', description: 'AWS Region' },
      sessionMode: { type: 'select', options: ['new_session', 'reuse_session'], default: 'new_session', description: 'Session management mode' }
    }
  },
  {
    id: 'browser_tool',
    name: 'Browser Tool',
    description: 'Automate web tasks and interact with websites',
    category: 'automation',
    icon: '🌐',
    agentCore: true,
    disabled: true,
    futureFeature: true
  },
  {
    id: 'agentcore_gateway',
    name: 'AgentCore Gateway',
    description: 'Future feature - Advanced gateway capabilities for AgentCore',
    category: 'infrastructure',
    icon: '🚪',
    agentCore: true,
    disabled: true,
    futureFeature: true
  }
];

const mcpTools = [
  {
    id: 'github_mcp',
    name: 'GitHub MCP',
    description: 'Interact with GitHub repositories and issues',
    category: 'development',
    icon: '🐙',
    mcp: true,
    transport: 'http',
    config: {
      url: 'https://api.github.com',
      auth: 'token'
    }
  },
  {
    id: 'slack_mcp',
    name: 'Slack MCP',
    description: 'Send messages and interact with Slack workspaces',
    category: 'communication',
    icon: '💬',
    mcp: true,
    transport: 'http',
    config: {
      url: 'https://slack.com/api',
      auth: 'bearer'
    }
  },
  {
    id: 'aws_mcp',
    name: 'AWS Services MCP',
    description: 'Interact with AWS services and resources',
    category: 'cloud',
    icon: '☁️',
    mcp: true,
    transport: 'stdio',
    config: {
      command: 'aws-mcp-server',
      auth: 'aws'
    }
  }
];

const codeInterpreterOperations = [
  {
    id: 'executeCode',
    name: 'Code Execution',
    description: 'Execute Python or JavaScript code in the sandbox',
    icon: '💻',
    parameters: [
      { name: 'language', type: 'select', options: ['python', 'javascript'], default: 'python', description: 'Programming language' },
      { name: 'code', type: 'textarea', default: 'print("Hello, world!")', description: 'Code to execute' }
    ]
  },
  {
    id: 'writeFiles',
    name: 'Write Files',
    description: 'Write files to the sandbox environment',
    icon: '📝',
    parameters: [
      { name: 'content', type: 'json', default: '[{"path": "data.txt", "text": "Hello from sandbox!"}]', description: 'Array of file objects with path and content' }
    ]
  },
  {
    id: 'listFiles',
    name: 'List Files',
    description: 'List files in the sandbox directory',
    icon: '📁',
    parameters: [
      { name: 'directoryPath', type: 'input', default: '', description: 'Directory path to list' }
    ]
  },
  {
    id: 'readFiles',
    name: 'Read Files',
    description: 'Read files from the sandbox environment',
    icon: '📖',
    parameters: [
      { name: 'paths', type: 'json', default: '["data.txt"]', description: 'Array of file paths to read' }
    ]
  },
  {
    id: 'executeCommand',
    name: 'Execute Command',
    description: 'Execute terminal commands immediately',
    icon: '🖥️',
    parameters: [
      { name: 'command', type: 'input', default: 'ls -la', description: 'Command to execute' }
    ]
  },
  {
    id: 'startCommandExecution',
    name: 'Start Command Execution',
    description: 'Start long-running terminal commands',
    icon: '⏳',
    parameters: [
      { name: 'command', type: 'input', default: 'sleep 10 && echo "Task completed"', description: 'Command to start' }
    ]
  },
  {
    id: 'getTask',
    name: 'Get Task',
    description: 'Get status of running tasks',
    icon: '📊',
    parameters: [
      { name: 'taskId', type: 'input', default: '', description: 'Task ID to check' }
    ]
  },
  {
    id: 'stopTask',
    name: 'Stop Task',
    description: 'Stop running tasks',
    icon: '⏹️',
    parameters: [
      { name: 'taskId', type: 'input', default: '', description: 'Task ID to stop' }
    ]
  }
];

const AdvancedToolsStep = ({ agentData, updateAgentData, errors = {} }) => {
  const [activeTab, setActiveTab] = useState('agentcore');
  const [mcpConfig, setMcpConfig] = useState({
    type: 'stdio',
    url: '',
    auth: '',
    command: ''
  });
  const [showCodeInterpreterConfig, setShowCodeInterpreterConfig] = useState(false);
  const [codeInterpreterConfig, setCodeInterpreterConfig] = useState({
    region: 'us-west-2',
    sessionMode: 'new_session',
    selectedOperations: ['executeCode'],
    operationConfigs: {
      executeCode: {
        language: 'python',
        code: 'print("Hello, world!")'
      }
    }
  });

  // Initialize configuration from existing agent data
  useEffect(() => {
    console.log('🔧 AdvancedToolsStep: agentData received:', agentData);
    if (agentData.codeInterpreterConfig) {
      console.log('✅ Loading existing Code Interpreter config:', agentData.codeInterpreterConfig);
      setCodeInterpreterConfig(agentData.codeInterpreterConfig);
    } else {
      console.log('⚠️ No existing Code Interpreter config found, using defaults');
      // Initialize with default values if no config exists
      setCodeInterpreterConfig({
        region: 'us-west-2',
        sessionMode: 'new_session',
        selectedOperations: ['executeCode'],
        operationConfigs: {
          executeCode: {
            language: 'python',
            code: 'print("Hello, world!")'
          }
        }
      });
    }
  }, [agentData.codeInterpreterConfig, agentData]);

  // Auto-save configuration when it changes
  useEffect(() => {
    if (codeInterpreterConfig && Object.keys(codeInterpreterConfig).length > 0) {
      console.log('🔄 Auto-saving Code Interpreter configuration:', codeInterpreterConfig);
      updateAgentData({
        codeInterpreterConfig: codeInterpreterConfig
      });
    }
  }, [codeInterpreterConfig, updateAgentData]);

  const isToolSelected = (toolId) => {
    return agentData.selectedAdvancedTools?.includes(toolId) || false;
  };

  const toggleTool = (toolId) => {
    const currentTools = agentData.selectedAdvancedTools || [];
    if (isToolSelected(toolId)) {
      updateAgentData({
        selectedAdvancedTools: currentTools.filter(id => id !== toolId)
      });
    } else {
      updateAgentData({
        selectedAdvancedTools: [...currentTools, toolId]
      });
    }
  };

  const updateOperationConfig = (operationId, field, value) => {
    setCodeInterpreterConfig(prev => ({
      ...prev,
      operationConfigs: {
        ...prev.operationConfigs,
        [operationId]: {
          ...prev.operationConfigs?.[operationId],
          [field]: value
        }
      }
    }));
  };

  const renderParameterInput = (operation, param) => {
    const currentValue = codeInterpreterConfig.operationConfigs?.[operation.id]?.[param.name] || param.default || '';
    
    switch (param.type) {
      case 'select':
        return (
          <select
            value={currentValue}
            onChange={(e) => updateOperationConfig(operation.id, param.name, e.target.value)}
            style={{
              width: '100%',
              padding: '8px 12px',
              border: '1px solid #3B4252',
              borderRadius: 6,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              outline: 'none',
              fontSize: 12
            }}
          >
            {param.options.map(option => (
              <option key={option} value={option}>{option}</option>
            ))}
          </select>
        );
      
      case 'textarea':
        return (
          <TextArea
            value={currentValue}
            onChange={(e) => updateOperationConfig(operation.id, param.name, e.target.value)}
            placeholder={param.description}
            rows={4}
            style={{
              fontSize: 12,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              border: '1px solid #3B4252',
              borderRadius: 6,
              fontFamily: 'monospace'
            }}
          />
        );
      
      case 'json':
        return (
          <TextArea
            value={currentValue}
            onChange={(e) => updateOperationConfig(operation.id, param.name, e.target.value)}
            placeholder={param.description}
            rows={4}
            style={{
              fontSize: 12,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              border: '1px solid #3B4252',
              borderRadius: 6,
              fontFamily: 'monospace'
            }}
          />
        );
      
      default:
        return (
          <Input
            value={currentValue}
            onChange={(e) => updateOperationConfig(operation.id, param.name, e.target.value)}
            placeholder={param.description}
            style={{
              fontSize: 12,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              border: '1px solid #3B4252',
              borderRadius: 6
            }}
          />
        );
    }
  };

  const renderToolCard = (tool) => {
    const isSelected = isToolSelected(tool.id);
    
    return (
      <Card
        key={tool.id}
        title={`${tool.icon} ${tool.name}`}
        padding="medium"
        style={{
          border: isSelected ? '2px solid #61dafb' : '1px solid #3B4252',
          background: isSelected ? '#61dafb10' : 'transparent',
          cursor: tool.disabled ? 'not-allowed' : 'pointer',
          transition: 'all 0.2s ease',
          opacity: tool.disabled ? 0.6 : 1
        }}
        onClick={() => !tool.disabled && toggleTool(tool.id)}
      >
        <div style={{ marginBottom: 12 }}>
          <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
            {tool.description}
          </p>
          {tool.futureFeature && (
            <div style={{ 
              marginTop: 8, 
              padding: '8px 12px', 
              background: '#EBCB8B20', 
              borderRadius: 4,
              border: '1px solid #EBCB8B'
            }}>
              <p style={{ color: '#EBCB8B', fontSize: 12, margin: 0, fontWeight: 600 }}>
                🔮 Future Feature - Coming Soon
              </p>
            </div>
          )}
        </div>
        
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', gap: 8 }}>
            <span style={{
              background: '#3B4252',
              color: '#D8DEE9',
              padding: '4px 8px',
              borderRadius: 4,
              fontSize: 12,
              fontWeight: 600
            }}>
              {tool.category}
            </span>
            {tool.agentCore && (
              <span style={{
                background: '#A3BE8C20',
                color: '#A3BE8C',
                padding: '4px 8px',
                borderRadius: 4,
                fontSize: 12,
                fontWeight: 600
              }}>
                AgentCore
              </span>
            )}
            {tool.mcp && (
              <span style={{
                background: '#EBCB8B20',
                color: '#EBCB8B',
                padding: '4px 8px',
                borderRadius: 4,
                fontSize: 12,
                fontWeight: 600
              }}>
                MCP
              </span>
            )}

          </div>
          
          <div style={{
            width: 20,
            height: 20,
            borderRadius: '50%',
            border: '2px solid #61dafb',
            background: isSelected ? '#61dafb' : 'transparent',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            {isSelected && (
              <div style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: '#181A20'
              }} />
            )}
          </div>
        </div>

        {isSelected && tool.id === 'code_interpreter' && (
          <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px solid #3B4252' }}>
            <Button
              variant="outline"
              size="small"
              onClick={() => setShowCodeInterpreterConfig(!showCodeInterpreterConfig)}
            >
              {showCodeInterpreterConfig ? 'Hide Configuration' : 'Configure Code Interpreter'}
            </Button>
          </div>
        )}
      </Card>
    );
  };

  const renderOperationConfig = (operation) => {
    const isSelected = codeInterpreterConfig.selectedOperations?.includes(operation.id) || false;
    if (!isSelected) return null;

    return (
      <Card 
        key={`config-${operation.id}`}
        title={`⚙️ Configure ${operation.name}`} 
        padding="medium" 
        style={{ marginBottom: 16 }}
      >
        <div style={{ marginBottom: 16 }}>
          <p style={{ color: '#D8DEE9', fontSize: 14, margin: '0 0 12px', opacity: 0.8 }}>
            Configure parameters for {operation.name}:
          </p>
        </div>

        <div style={{ display: 'grid', gap: 16 }}>
          {operation.parameters.map((param, index) => (
            <div key={index}>
              <label style={{ 
                display: 'block', 
                color: '#A3BE8C', 
                fontSize: 14, 
                marginBottom: 8,
                fontWeight: 600
              }}>
                {param.name}
              </label>
              <p style={{ 
                color: '#D8DEE9', 
                fontSize: 12, 
                margin: '0 0 8px', 
                opacity: 0.8 
              }}>
                {param.description}
              </p>
              {renderParameterInput(operation, param)}
            </div>
          ))}
        </div>
      </Card>
    );
  };

  const renderCodeInterpreterConfig = () => (
    <Card title="🔧 Code Interpreter Configuration" padding="medium" style={{ marginTop: 16 }}>
      <div style={{ marginBottom: 16 }}>
        <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 8px', fontWeight: 600 }}>
          AWS Bedrock AgentCore Code Interpreter Setup
        </h4>
        <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
          Configure the Code Interpreter with AWS Bedrock AgentCore for secure code execution.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 24 }}>
        <div>
          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
            AWS Region
          </label>
          <select
            value={codeInterpreterConfig.region}
            onChange={(e) => setCodeInterpreterConfig(prev => ({ ...prev, region: e.target.value }))}
            style={{
              width: '100%',
              padding: '8px 12px',
              border: '1px solid #3B4252',
              borderRadius: 6,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              outline: 'none'
            }}
          >
            <option value="us-west-2">us-west-2</option>
            <option value="us-east-1">us-east-1</option>
            <option value="eu-west-1">eu-west-1</option>
          </select>
        </div>

        <div>
          <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
            Session Management
          </label>
          <select
            value={codeInterpreterConfig.sessionMode}
            onChange={(e) => setCodeInterpreterConfig(prev => ({ ...prev, sessionMode: e.target.value }))}
            style={{
              width: '100%',
              padding: '8px 12px',
              border: '1px solid #3B4252',
              borderRadius: 6,
              backgroundColor: '#2E3440',
              color: '#D8DEE9',
              outline: 'none'
            }}
          >
            <option value="new_session">Invoke new session every run</option>
            <option value="reuse_session">Reuse existing session</option>
          </select>
        </div>
      </div>

      {/* Operation Configurations */}
      {codeInterpreterConfig.selectedOperations?.length > 0 && (
        <Card title="⚙️ Operation Configurations" padding="medium" style={{ marginBottom: 16 }}>
          <div style={{ marginBottom: 12 }}>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: '0 0 8px', opacity: 0.8 }}>
              Configure parameters for selected operations:
            </p>
          </div>
          
          {codeInterpreterConfig.selectedOperations.map(operationId => {
            const operation = codeInterpreterOperations.find(op => op.id === operationId);
            return operation ? renderOperationConfig(operation) : null;
          })}
        </Card>
      )}

      <div style={{ display: 'flex', gap: 12, marginTop: 16 }}>
        <Button
          variant="primary"
          onClick={() => {
            console.log('💾 Saving Code Interpreter configuration:', codeInterpreterConfig);
            updateAgentData({
              codeInterpreterConfig: codeInterpreterConfig
            });
            console.log('✅ Code Interpreter configuration saved to agent data');
          }}
        >
          Save Configuration
        </Button>
        <Button
          variant="outline"
          onClick={() => setShowCodeInterpreterConfig(false)}
        >
          Close
        </Button>
      </div>
    </Card>
  );

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Advanced Tools & Integrations
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Configure advanced tools including AgentCore capabilities and MCP (Model Context Protocol) integrations.
        </p>
      </div>

      {/* Tab Navigation */}
      <div style={{ 
        display: 'flex', 
        gap: 16, 
        marginBottom: 24,
        borderBottom: '1px solid #3B4252'
      }}>
        {[
          { id: 'agentcore', label: 'AgentCore Tools', icon: '⚡' },
          { id: 'mcp', label: 'MCP Integration', icon: '🔌' },
          { id: 'selected', label: `Selected (${(agentData.selectedAdvancedTools || []).length})`, icon: '✅' }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: '12px 20px',
              background: 'none',
              border: 'none',
              color: activeTab === tab.id ? '#61dafb' : '#D8DEE9',
              fontSize: 16,
              fontWeight: 600,
              cursor: 'pointer',
              borderBottom: activeTab === tab.id ? '2px solid #61dafb' : '2px solid transparent',
              transition: 'all 0.2s ease'
            }}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* AgentCore Tools Tab */}
      {activeTab === 'agentcore' && (
        <div>
          <Card title="⚡ AgentCore Tools" padding="medium" style={{ marginBottom: 24 }}>
            <div style={{ marginBottom: 16 }}>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                AgentCore provides advanced capabilities for your agent including code interpretation and web browsing.
              </p>
            </div>
            
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: 16 }}>
              {agentCoreTools.map(renderToolCard)}
            </div>
          </Card>

          {/* Code Interpreter Configuration */}
          {isToolSelected('code_interpreter') && showCodeInterpreterConfig && renderCodeInterpreterConfig()}
        </div>
      )}

      {/* MCP Integration Tab */}
      {activeTab === 'mcp' && (
        <div>
          <Card title="🔌 MCP (Model Context Protocol) Integration" padding="medium" style={{ marginBottom: 24 }}>
            <div style={{ marginBottom: 16 }}>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Connect to external services and tools using MCP. Choose from built-in MCP servers or configure your own.
              </p>
            </div>

            <div style={{ display: 'grid', gap: 16 }}>
              <div>
                <label style={{ 
                  display: 'block', 
                  color: '#D8DEE9', 
                  fontSize: 14, 
                  marginBottom: 8,
                  fontWeight: 600
                }}>
                  Transport Type
                </label>
                <select
                  value={mcpConfig.type}
                  onChange={(e) => setMcpConfig(prev => ({ ...prev, type: e.target.value }))}
                  style={{
                    width: '100%',
                    padding: '12px 16px',
                    borderRadius: 8,
                    border: '1px solid #3B4252',
                    background: '#2E3440',
                    color: '#D8DEE9',
                    fontSize: 14
                  }}
                >
                  <option value="stdio">Standard I/O (stdio)</option>
                  <option value="http">HTTP/SSE</option>
                  <option value="custom">Custom</option>
                </select>
              </div>

              {mcpConfig.type === 'http' && (
                <>
                  <Input
                    label="Server URL"
                    value={mcpConfig.url}
                    onChange={(e) => setMcpConfig(prev => ({ ...prev, url: e.target.value }))}
                    placeholder="https://your-mcp-server.com"
                  />
                  <Input
                    label="Authentication"
                    value={mcpConfig.auth}
                    onChange={(e) => setMcpConfig(prev => ({ ...prev, auth: e.target.value }))}
                    placeholder="Bearer token or API key"
                  />
                </>
              )}

              {mcpConfig.type === 'stdio' && (
                <Input
                  label="Command"
                  value={mcpConfig.command}
                  onChange={(e) => setMcpConfig(prev => ({ ...prev, command: e.target.value }))}
                  placeholder="mcp-server-command"
                />
              )}

              <div style={{ marginTop: 16 }}>
                <Button
                  variant="primary"
                  onClick={() => {
                    // Add MCP configuration to agent data
                    updateAgentData({
                      mcpConfig: mcpConfig
                    });
                  }}
                >
                  Add MCP Configuration
                </Button>
              </div>
            </div>
          </Card>

          {/* Built-in MCP Tools */}
          <Card title="🔌 Built-in MCP Tools" padding="medium">
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 16 }}>
              {mcpTools.map(renderToolCard)}
            </div>
          </Card>
        </div>
      )}

      {/* Selected Tools Tab */}
      {activeTab === 'selected' && (
        <div>
          <Card title={`✅ Selected Advanced Tools (${(agentData.selectedAdvancedTools || []).length})`} padding="medium">
            {agentData.selectedAdvancedTools && agentData.selectedAdvancedTools.length > 0 ? (
              <div style={{ display: 'grid', gap: 16 }}>
                {agentData.selectedAdvancedTools.map(toolId => {
                  const tool = [...agentCoreTools, ...mcpTools].find(t => t.id === toolId);
                  return tool ? (
                    <div
                      key={toolId}
                      style={{
                        padding: 16,
                        border: '1px solid #3B4252',
                        borderRadius: 8,
                        background: '#2E3440',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                      }}
                    >
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                          <span style={{ fontSize: 20 }}>{tool.icon}</span>
                          <h4 style={{ color: '#61dafb', fontSize: 16, margin: 0 }}>{tool.name}</h4>
                        </div>
                        <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                          {tool.description}
                        </p>
                      </div>
                      <Button
                        variant="ghost"
                        onClick={() => toggleTool(toolId)}
                        style={{ fontSize: 12 }}
                      >
                        Remove
                      </Button>
                    </div>
                  ) : null;
                })}
              </div>
            ) : (
              <p style={{ color: '#6B7280', fontSize: 14, textAlign: 'center', margin: 0 }}>
                No advanced tools selected yet. Browse tools to get started.
              </p>
            )}
          </Card>
        </div>
      )}
    </div>
  );
};

export default AdvancedToolsStep; 
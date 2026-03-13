import React, { useState } from 'react';
import { Card, Button, Input } from '../../ui';

const MemoryStep = ({ agentData, updateAgentData, errors = {} }) => {
  console.log('🔧 MemoryStep (Step 6 - Memory Configuration) rendered');

  // Initialize placeholder configuration for Memory
  const [memoryPlaceholderConfig, setMemoryPlaceholderConfig] = useState(agentData.memory?.placeholderConfig || {});

  const updateMemory = (updates) => {
    updateAgentData({
      memory: { ...agentData.memory, ...updates }
    });
  };

  // Utility function to generate UUID
  const generateUUID = () => {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      const r = (Math.random() * 16) | 0;
      const v = c === 'x' ? r : ((r & 0x3) | 0x8);
      return v.toString(16);
    });
  };

  // Handle placeholder configuration changes
  const handleMemoryPlaceholderConfigChange = (scope, field, usePlaceholder) => {
    const newMemoryPlaceholderConfig = {
      ...memoryPlaceholderConfig,
      [scope]: {
        ...memoryPlaceholderConfig[scope],
        [field]: usePlaceholder
      }
    };
    setMemoryPlaceholderConfig(newMemoryPlaceholderConfig);
    updateMemory({ placeholderConfig: newMemoryPlaceholderConfig });
  };

  // Handle memory provider selection
  const handleMemoryProviderChange = (provider) => {
    // Clear other provider's data when switching
    const memoryUpdate = {
      provider,
      enabled: true
    };
    
    if (provider === 'agentcore') {
      memoryUpdate.mem0Enabled = false;
    } else if (provider === 'mem0') {
      memoryUpdate.enabled = false;
      memoryUpdate.memoryId = '';
      memoryUpdate.actorId = '';
      memoryUpdate.sessionId = '';
      memoryUpdate.actorIdConfig = { mode: 'runtime_dynamic', value: '' };
      memoryUpdate.sessionIdConfig = { mode: 'runtime_dynamic', value: '', generateNew: true };
    }
    
    updateMemory(memoryUpdate);
  };

  // Handle Actor ID configuration
  const handleActorIdModeChange = (mode) => {
    const actorIdConfig = {
      mode,
      value: agentData.memory?.actorIdConfig?.value || '',
      generated: mode === 'auto_generate' ? generateUUID() : ''
    };
    updateMemory({ actorIdConfig });
  };

  // Handle Session ID configuration  
  const handleSessionIdModeChange = (mode) => {
    const sessionIdConfig = {
      mode,
      value: agentData.memory?.sessionIdConfig?.value || '',
      generateNew: mode === 'auto_per_run'
    };
    updateMemory({ sessionIdConfig });
  };

  // Generate new session ID
  const generateNewSessionId = () => {
    const newSessionId = generateUUID();
    updateMemory({
      sessionIdConfig: {
        ...agentData.memory?.sessionIdConfig,
        value: newSessionId
      }
    });
  };

  const memoryProviders = [
    { value: 'agentcore', label: 'AgentCore Memory', description: 'Use AgentCore Memory for persistent storage' },
    { value: 'mem0', label: 'Mem0 Memory', description: 'Use Mem0 Memory for AI-powered memory management' }
  ];

  const generateMemoryCode = () => {
    const provider = agentData.memory?.provider || 'agentcore';
    
    if (provider === 'agentcore') {
      // Generate Actor ID based on configuration
      let actorIdCode = '';
      const actorConfig = agentData.memory?.actorIdConfig || {};
      
      if (actorConfig.mode === 'runtime_dynamic') {
        actorIdCode = `user_id  # Pass user ID at runtime`;
      } else {
        actorIdCode = `"${agentData.memory?.actorId || actorConfig.value || 'user-456'}"  # Manual constant`;
      }
      
      // Generate Session ID based on configuration
      let sessionIdCode = '';
      const sessionConfig = agentData.memory?.sessionIdConfig || {};
      
      if (sessionConfig.mode === 'auto_generate') {
        sessionIdCode = `str(uuid.uuid4())  # Generate new session each run`;
      } else if (sessionConfig.mode === 'runtime_dynamic') {
        sessionIdCode = `session_id  # Pass session ID at runtime`;
      } else {
        sessionIdCode = `"${agentData.memory?.sessionId || sessionConfig.value || 'session-789'}"  # Manual constant`;
      }
      
      return `from strands import Agent
from strands_tools.agent_core_memory import AgentCoreMemoryToolProvider
${sessionConfig.mode === 'auto_generate' || actorConfig.mode === 'runtime_dynamic' || sessionConfig.mode === 'runtime_dynamic' ? 'import uuid' : ''}

# Configure AgentCore Memory Provider
${actorConfig.mode === 'runtime_dynamic' || sessionConfig.mode === 'runtime_dynamic' ? '# Note: Pass user_id and session_id parameters when creating the agent' : ''}
provider = AgentCoreMemoryToolProvider(
    memory_id="${agentData.memory?.memoryId || 'memory-123abc'}",  # Required
    actor_id=${actorIdCode},
    session_id=${sessionIdCode}
)

agent = Agent(tools=provider.tools)

# Create a new memory
result = agent.tool.agent_core_memory(
    action="record",
    content="I am allergic to shellfish"
)`;
    } else if (provider === 'mem0') {
      return `from strands import Agent
from strands_tools.mem0memory import mem0_memory

# Configure Mem0Memory Provider
# Note: MEM0_API_KEY environment variable must be set
agent = Agent(tools=mem0_memory)

# Use Mem0Memory
result = agent.tool.mem0_memory(
    action="record",
    content="I am allergic to shellfish"
)`;
    }
    
    return '';
  };

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Memory Configuration (Step 6)
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Configure memory for persistent storage and state management
        </p>
      </div>

      {/* Error Display */}
      {errors.memory && (
        <div style={{
          padding: 12,
          backgroundColor: '#BF616A20',
          border: '1px solid #BF616A',
          borderRadius: 6,
          marginBottom: 16,
          color: '#BF616A'
        }}>
          <strong>⚠️ {errors.memory}</strong>
        </div>
      )}

      {/* Memory Provider Selection */}
      <Card padding="large" style={{ marginBottom: 24 }}>
        <div style={{ marginBottom: 24 }}>
          <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 16px', fontWeight: 600 }}>
            🧠 Memory Provider Selection
          </h4>
          <p style={{ color: '#D8DEE9', fontSize: 14, margin: '0 0 16px', opacity: 0.8 }}>
            Choose one memory provider for your agent. You can only use one memory system at a time.
          </p>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            {memoryProviders.map(provider => (
              <label key={provider.value} style={{ 
                display: 'flex', 
                flexDirection: 'column',
                cursor: 'pointer',
                padding: 16,
                border: (agentData.memory?.provider || 'agentcore') === provider.value ? '2px solid #61dafb' : '1px solid #3B4252',
                borderRadius: 8,
                backgroundColor: (agentData.memory?.provider || 'agentcore') === provider.value ? '#61dafb10' : '#2E3440'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                  <input
                    type="radio"
                    name="memoryProvider"
                    value={provider.value}
                    checked={(agentData.memory?.provider || 'agentcore') === provider.value}
                    onChange={(e) => handleMemoryProviderChange(e.target.value)}
                    style={{ margin: 0 }}
                  />
                  <span style={{ color: '#D8DEE9', fontSize: 16, fontWeight: 600 }}>{provider.label}</span>
                </div>
                <p style={{ color: '#81A1C1', fontSize: 13, margin: 0, opacity: 0.8 }}>{provider.description}</p>
              </label>
            ))}
          </div>
        </div>

        {/* AgentCore Memory Configuration */}
        {(agentData.memory?.provider || 'agentcore') === 'agentcore' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <div>
                <h4 style={{ color: '#ECEFF4', fontSize: 18, margin: 0, marginBottom: 4 }}>
                  AgentCore Memory Configuration
                </h4>
                <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                  Configure AgentCore Memory for persistent storage
                </p>
              </div>
              <Button
                variant={agentData.memory?.enabled ? 'primary' : 'outline'}
                onClick={() => updateMemory({ enabled: !agentData.memory?.enabled })}
              >
                {agentData.memory?.enabled ? 'Enabled' : 'Enable Memory'}
              </Button>
            </div>

            {agentData.memory?.enabled && (
              <div>
                {/* Memory ID */}
                <div style={{ marginBottom: 24 }}>
                  <Input
                    label="Memory ID"
                    placeholder="e.g., memory-123abc"
                    value={agentData.memory?.memoryId || ''}
                    onChange={(e) => updateMemory({ memoryId: e.target.value })}
                    hint="Required: Unique identifier for the memory instance"
                  />
                </div>

                {/* Region */}
                <div style={{ marginBottom: 24 }}>
                  <Input
                    label="Region"
                    placeholder="e.g., us-east-1"
                    value={agentData.memory?.region || 'us-east-1'}
                    onChange={(e) => updateMemory({ region: e.target.value })}
                    hint="AWS Region for AgentCore Memory (default: us-east-1)"
                  />
                </div>

                {/* Enhanced Actor ID Configuration */}
                <div style={{ marginBottom: 24 }}>
                  <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
                    👤 Actor ID Configuration
                  </h5>
                  <div style={{ marginBottom: 16 }}>
                    <label style={{ display: 'block', color: '#D8DEE9', fontSize: 14, fontWeight: 600, marginBottom: 8 }}>
                      Actor ID Mode
                    </label>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                      {[
                        { value: 'runtime_dynamic', label: 'Runtime Dynamic', description: 'Pass user_id at runtime' },
                        { value: 'manual_constant', label: 'Manual Constant', description: 'Use a fixed value' },
                        { value: 'agent_name', label: 'Agent Name', description: 'Use agent name as constant' },
                        { value: 'auto_generate', label: 'Auto Generate', description: 'Generate UUID automatically' }
                      ].map(mode => (
                        <label key={mode.value} style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="radio"
                            name="actorIdMode"
                            value={mode.value}
                            checked={(agentData.memory?.actorIdConfig?.mode || 'runtime_dynamic') === mode.value}
                            onChange={() => handleActorIdModeChange(mode.value)}
                            style={{ margin: 0 }}
                          />
                          <div>
                            <span style={{ color: '#D8DEE9', fontSize: 14, fontWeight: 500 }}>{mode.label}</span>
                            <p style={{ color: '#81A1C1', fontSize: 12, margin: '2px 0 0', opacity: 0.8 }}>{mode.description}</p>
                          </div>
                        </label>
                      ))}
                    </div>
                  </div>

                  {(agentData.memory?.actorIdConfig?.mode || 'runtime_dynamic') === 'manual_constant' && (
                    <div style={{ marginBottom: 16 }}>
                      <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
                        <div style={{ flex: 1 }}>
                          <Input
                            label="Actor ID Value"
                            placeholder="e.g., user-456"
                            value={agentData.memory?.actorIdConfig?.value || ''}
                            onChange={(e) => updateMemory({
                              actorIdConfig: {
                                ...agentData.memory?.actorIdConfig,
                                value: e.target.value
                              }
                            })}
                            hint="Manual constant value for Actor ID"
                          />
                        </div>
                        <Button
                          size="small"
                          variant="outline"
                          onClick={() => {
                            const newActorId = generateUUID();
                            updateMemory({
                              actorIdConfig: {
                                ...agentData.memory?.actorIdConfig,
                                value: newActorId
                              }
                            });
                          }}
                        >
                          Generate New
                        </Button>
                      </div>
                    </div>
                  )}

                  {(agentData.memory?.actorIdConfig?.mode || 'runtime_dynamic') === 'agent_name' && (
                    <div style={{ marginBottom: 16, padding: 12, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                      <p style={{ color: '#A3BE8C', fontSize: 13, margin: 0, fontWeight: 600 }}>
                        Using Agent Name as Actor ID
                      </p>
                      <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                        The agent name will be used as a constant Actor ID
                      </p>
                    </div>
                  )}

                  {(agentData.memory?.actorIdConfig?.mode || 'runtime_dynamic') === 'auto_generate' && (
                    <div style={{ marginBottom: 16, padding: 12, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                      <p style={{ color: '#A3BE8C', fontSize: 13, margin: 0, fontWeight: 600 }}>
                        Auto-Generated Actor ID
                      </p>
                      <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                        A UUID will be automatically generated and used for the Actor ID
                      </p>
                    </div>
                  )}
                </div>

                {/* Enhanced Session ID Configuration */}
                <div style={{ marginBottom: 24 }}>
                  <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
                    🕐 Session ID Configuration
                  </h5>
                  <div style={{ marginBottom: 16 }}>
                    <label style={{ display: 'block', color: '#D8DEE9', fontSize: 14, fontWeight: 600, marginBottom: 8 }}>
                      Session ID Mode
                    </label>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                      {[
                        { value: 'runtime_dynamic', label: 'Runtime Dynamic', description: 'Pass session_id at runtime' },
                        { value: 'manual_constant', label: 'Manual Constant', description: 'Use a fixed value' },
                        { value: 'auto_generate', label: 'Auto Generate', description: 'Generate new session each run' }
                      ].map(mode => (
                        <label key={mode.value} style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="radio"
                            name="sessionIdMode"
                            value={mode.value}
                            checked={(agentData.memory?.sessionIdConfig?.mode || 'runtime_dynamic') === mode.value}
                            onChange={() => handleSessionIdModeChange(mode.value)}
                            style={{ margin: 0 }}
                          />
                          <div>
                            <span style={{ color: '#D8DEE9', fontSize: 14, fontWeight: 500 }}>{mode.label}</span>
                            <p style={{ color: '#81A1C1', fontSize: 12, margin: '2px 0 0', opacity: 0.8 }}>{mode.description}</p>
                          </div>
                        </label>
                      ))}
                    </div>
                  </div>

                  {(agentData.memory?.sessionIdConfig?.mode || 'runtime_dynamic') === 'manual_constant' && (
                    <div style={{ marginBottom: 16 }}>
                      <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
                        <div style={{ flex: 1 }}>
                          <Input
                            label="Session ID Value"
                            placeholder="e.g., session-789"
                            value={agentData.memory?.sessionIdConfig?.value || ''}
                            onChange={(e) => updateMemory({
                              sessionIdConfig: {
                                ...agentData.memory?.sessionIdConfig,
                                value: e.target.value
                              }
                            })}
                            hint="Manual constant value for Session ID"
                          />
                        </div>
                        <Button
                          size="small"
                          variant="outline"
                          onClick={generateNewSessionId}
                        >
                          Generate New
                        </Button>
                      </div>
                    </div>
                  )}

                  {(agentData.memory?.sessionIdConfig?.mode || 'runtime_dynamic') === 'auto_generate' && (
                    <div style={{ marginBottom: 16, padding: 12, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                      <p style={{ color: '#A3BE8C', fontSize: 13, margin: 0, fontWeight: 600 }}>
                        Auto-Generated Session ID
                      </p>
                      <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                        A new UUID will be automatically generated for each agent run
                      </p>
                    </div>
                  )}
                </div>

                {/* AgentCore Placeholder Configuration */}
                <div style={{ marginBottom: 24, padding: 16, backgroundColor: '#2E3440', borderRadius: 8, border: '1px solid #3B4252' }}>
                  <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
                    🔒 Marketplace Export Security
                  </h5>
                  <div style={{ display: 'grid', gap: 12 }}>
                    <div>
                      <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={memoryPlaceholderConfig.agentcore?.memoryId || false}
                          onChange={(e) => handleMemoryPlaceholderConfigChange('agentcore', 'memoryId', e.target.checked)}
                          style={{ margin: 0, borderRadius: 4 }}
                        />
                        <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                          Replace Memory ID with placeholder when publishing to marketplace
                        </span>
                      </label>
                      <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                        Protects your Memory ID from being exposed in public marketplace versions
                      </p>
                    </div>
                    <div>
                      <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={memoryPlaceholderConfig.agentcore?.region || false}
                          onChange={(e) => handleMemoryPlaceholderConfigChange('agentcore', 'region', e.target.checked)}
                          style={{ margin: 0, borderRadius: 4 }}
                        />
                        <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                          Replace Region with placeholder when publishing to marketplace
                        </span>
                      </label>
                      <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                        Protects your AWS Region from being exposed in public marketplace versions
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Mem0 Memory Configuration */}
        {agentData.memory?.provider === 'mem0' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <div>
                <h4 style={{ color: '#ECEFF4', fontSize: 18, margin: 0, marginBottom: 4 }}>
                  Mem0 Memory Configuration
                </h4>
                <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                  Configure Mem0 Memory for AI-powered memory management
                </p>
              </div>
              <Button
                variant={agentData.memory?.mem0Enabled ? 'primary' : 'outline'}
                onClick={() => updateMemory({ mem0Enabled: !agentData.memory?.mem0Enabled })}
              >
                {agentData.memory?.mem0Enabled ? 'Enabled' : 'Enable Mem0 Memory'}
              </Button>
            </div>

            {agentData.memory?.mem0Enabled && (
              <div>

                {/* Mem0 Memory Environment Variables Configuration */}
                <div style={{ marginTop: 24, padding: 16, backgroundColor: '#2E3440', borderRadius: 8, border: '1px solid #3B4252' }}>
                  <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
                    🌍 Mem0 Memory Environment Variables
                  </h5>
                  <p style={{ color: '#81A1C1', fontSize: 11, margin: '0 0 16px', fontStyle: 'italic' }}>
                    The Mem0 Memory Tool supports three different backend configurations: Mem0 Platform, OpenSearch, and FAISS
                  </p>
                  
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                    <div>
                      <label style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600, display: 'block', marginBottom: 4 }}>
                        MEM0_API_KEY
                      </label>
                      <Input
                        type="password"
                        placeholder="your-mem0-api-key"
                        value={agentData.memory?.mem0EnvVars?.MEM0_API_KEY || ''}
                        onChange={(e) => updateMemory({ 
                          mem0EnvVars: { 
                            ...agentData.memory?.mem0EnvVars, 
                            MEM0_API_KEY: e.target.value 
                          } 
                        })}
                        style={{ fontSize: 11, padding: '4px 8px' }}
                      />
                      <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                        Mem0 Platform API key (if set, uses Mem0 Platform)
                      </p>
                    </div>
                    
                    <div>
                      <label style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600, display: 'block', marginBottom: 4 }}>
                        OPENSEARCH_HOST
                      </label>
                      <Input
                        type="text"
                        placeholder="https://your-opensearch-host.com"
                        value={agentData.memory?.mem0EnvVars?.OPENSEARCH_HOST || ''}
                        onChange={(e) => updateMemory({ 
                          mem0EnvVars: { 
                            ...agentData.memory?.mem0EnvVars, 
                            OPENSEARCH_HOST: e.target.value 
                          } 
                        })}
                        style={{ fontSize: 11, padding: '4px 8px' }}
                      />
                      <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                        OpenSearch Host URL (if set, uses OpenSearch)
                      </p>
                    </div>
                    
                    <div>
                      <label style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600, display: 'block', marginBottom: 4 }}>
                        AWS_REGION
                      </label>
                      <Input
                        type="text"
                        placeholder="us-west-2"
                        value={agentData.memory?.mem0EnvVars?.AWS_REGION || 'us-west-2'}
                        onChange={(e) => updateMemory({ 
                          mem0EnvVars: { 
                            ...agentData.memory?.mem0EnvVars, 
                            AWS_REGION: e.target.value 
                          } 
                        })}
                        style={{ fontSize: 11, padding: '4px 8px' }}
                      />
                      <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                        AWS Region for OpenSearch (required for OpenSearch)
                      </p>
                    </div>
                    
                    <div>
                      <label style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                        <input
                          type="checkbox"
                          checked={agentData.memory?.mem0EnvVars?.DEV === 'true'}
                          onChange={(e) => updateMemory({ 
                            mem0EnvVars: { 
                              ...agentData.memory?.mem0EnvVars, 
                              DEV: e.target.checked ? 'true' : 'false' 
                            } 
                          })}
                          style={{ borderRadius: 4 }}
                        />
                        <span style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 600 }}>
                          DEV
                        </span>
                      </label>
                      <p style={{ color: '#81A1C1', fontSize: 9, margin: '4px 0 0', fontStyle: 'italic' }}>
                        Enable development mode (bypasses confirmations)
                      </p>
                    </div>
                  </div>
                  
                  <div style={{ marginTop: 16, padding: 12, backgroundColor: '#3B4252', borderRadius: 6 }}>
                    <p style={{ color: '#A3BE8C', fontSize: 11, margin: '0 0 8px', fontWeight: 600 }}>
                      Backend Selection Logic:
                    </p>
                    <ul style={{ color: '#81A1C1', fontSize: 10, margin: 0, paddingLeft: 16 }}>
                      <li>If <strong>MEM0_API_KEY</strong> is set → Uses <strong>Mem0 Platform</strong></li>
                      <li>If <strong>OPENSEARCH_HOST</strong> is set → Uses <strong>OpenSearch</strong></li>
                      <li>If neither is set → Uses <strong>FAISS</strong> (requires faiss-cpu package)</li>
                    </ul>
                  </div>

                  {/* Mem0 Environment Variables Marketplace Security */}
                  <div style={{ marginTop: 16, padding: 12, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                    <h6 style={{ color: '#A3BE8C', fontSize: 12, margin: '0 0 8px', fontWeight: 600 }}>
                      🔒 Marketplace Export Security
                    </h6>
                    <div style={{ display: 'grid', gap: 8 }}>
                      <div>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="checkbox"
                            checked={memoryPlaceholderConfig.mem0?.MEM0_API_KEY || false}
                            onChange={(e) => handleMemoryPlaceholderConfigChange('mem0', 'MEM0_API_KEY', e.target.checked)}
                            style={{ margin: 0, borderRadius: 4 }}
                          />
                          <span style={{ color: '#D8DEE9', fontSize: 11, fontWeight: 500 }}>
                            Replace MEM0_API_KEY with placeholder when publishing to marketplace
                          </span>
                        </label>
                      </div>
                      <div>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="checkbox"
                            checked={memoryPlaceholderConfig.mem0?.OPENSEARCH_HOST || false}
                            onChange={(e) => handleMemoryPlaceholderConfigChange('mem0', 'OPENSEARCH_HOST', e.target.checked)}
                            style={{ margin: 0, borderRadius: 4 }}
                          />
                          <span style={{ color: '#D8DEE9', fontSize: 11, fontWeight: 500 }}>
                            Replace OPENSEARCH_HOST with placeholder when publishing to marketplace
                          </span>
                        </label>
                      </div>
                      <div>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="checkbox"
                            checked={memoryPlaceholderConfig.mem0?.AWS_REGION || false}
                            onChange={(e) => handleMemoryPlaceholderConfigChange('mem0', 'AWS_REGION', e.target.checked)}
                            style={{ margin: 0, borderRadius: 4 }}
                          />
                          <span style={{ color: '#D8DEE9', fontSize: 11, fontWeight: 500 }}>
                            Replace AWS_REGION with placeholder when publishing to marketplace
                          </span>
                        </label>
                      </div>
                    </div>
                    <p style={{ color: '#81A1C1', fontSize: 9, margin: '8px 0 0', fontStyle: 'italic' }}>
                      Protects sensitive configuration values from being exposed in public marketplace versions
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </Card>

      {/* Memory Configuration Preview */}
      <Card padding="large" style={{ marginBottom: 24 }}>
        <h4 style={{ color: '#A3BE8C', fontSize: 16, margin: '0 0 16px', fontWeight: 600 }}>
          📋 Memory Configuration Summary
        </h4>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16 }}>
          <div>
            <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
              Memory Provider
            </h5>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
              {(agentData.memory?.provider || 'agentcore') === 'agentcore' ? 'AgentCore Memory' : 'Mem0 Memory'}
            </p>
          </div>
          <div>
            <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
              Status
            </h5>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
              {(agentData.memory?.provider || 'agentcore') === 'agentcore' 
                ? (agentData.memory?.enabled ? '✓ Enabled' : 'Disabled')
                : (agentData.memory?.mem0Enabled ? '✓ Enabled' : 'Disabled')
              }
            </p>
          </div>
          {(agentData.memory?.provider || 'agentcore') === 'agentcore' && agentData.memory?.enabled && (
            <>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Memory ID
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {agentData.memory?.memoryId || 'Not set'}
                </p>
              </div>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Actor ID Mode
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {(agentData.memory?.actorIdConfig?.mode || 'runtime_dynamic').replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </p>
              </div>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Session ID Mode
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {(agentData.memory?.sessionIdConfig?.mode || 'runtime_dynamic').replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </p>
              </div>
            </>
          )}
          {agentData.memory?.provider === 'mem0' && agentData.memory?.mem0Enabled && (
            <>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  API Key Status
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {agentData.memory?.mem0EnvVars?.MEM0_API_KEY ? '✓ Configured' : 'Not configured'}
                </p>
              </div>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  OpenSearch Host
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {agentData.memory?.mem0EnvVars?.OPENSEARCH_HOST || 'Not set'}
                </p>
              </div>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  AWS Region
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {agentData.memory?.mem0EnvVars?.AWS_REGION || 'us-west-2'}
                </p>
              </div>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  DEV Mode
                </h5>
                <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {(agentData.memory?.mem0EnvVars?.DEV === 'true') ? 'Enabled' : 'Disabled'}
                </p>
              </div>
            </>
          )}
        </div>
      </Card>

      {/* Code Preview removed for step 6 */}
    </div>
  );
};

export default MemoryStep; 
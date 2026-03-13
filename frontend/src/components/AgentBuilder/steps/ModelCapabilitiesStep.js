import React, { useState } from 'react';
import { Card } from '../../ui';

// Define capabilities outside component to avoid recreation on every render
const CAPABILITIES = [
  {
    id: 'guardrails',
    name: 'Content Guardrails',
    description: 'Apply content safety guardrails to control model outputs',
    icon: '🛡️',
    configurable: true,
    defaultEnabled: false,
    config: {
      guardrailId: 'us.guardrail.v1:0',
      guardrailVersion: 1,
      guardrailTrace: 'enabled',
      guardrailStreamProcessingMode: 'sync',
      guardrailRedactInput: true,
      guardrailRedactInputMessage: '[User input redacted.]',
      guardrailRedactOutput: false,
      guardrailRedactOutputMessage: '[Assistant output redacted.]'
    }
  },
  {
    id: 'promptCaching',
    name: 'Prompt Caching',
    description: 'Cache system prompts for improved performance',
    icon: '⚡',
    configurable: false,
    defaultEnabled: false,
    config: {
      enabled: true,
      mode: 'default'
    }
  },
  {
    id: 'toolCaching',
    name: 'Tool Caching',
    description: 'Cache tools for improved performance',
    icon: '🔧',
    configurable: false,
    defaultEnabled: false,
    config: {
      enabled: true,
      mode: 'default'
    }
  },
  {
    id: 'reasoning',
    name: 'Structured Reasoning',
    description: 'Enable detailed reasoning steps for complex problem solving',
    icon: '🧠',
    configurable: true,
    defaultEnabled: false,
    config: {
      enabled: true,
      budgetTokens: 4096
    }
  }
];

const ModelCapabilitiesStep = ({ agentData, updateAgentData, errors = {} }) => {
  const [selectedCapabilities, setSelectedCapabilities] = useState(
    agentData.modelCapabilities || {
      guardrails: {
        enabled: false,
        guardrailId: 'us.guardrail.v1:0',
        guardrailVersion: 1,
        guardrailTrace: 'enabled',
        guardrailStreamProcessingMode: 'sync',
        guardrailRedactInput: true,
        guardrailRedactInputMessage: '[User input redacted.]',
        guardrailRedactOutput: false,
        guardrailRedactOutputMessage: '[Assistant output redacted.]'
      },
      promptCaching: {
        enabled: false,
        mode: 'default'
      },
      toolCaching: {
        enabled: false,
        mode: 'default'
      },
      reasoning: {
        enabled: false,
        budgetTokens: 4096
      }
    }
  );

  // Validation function for Bedrock reasoning constraints
  const validateReasoningConstraints = (capabilities) => {
    const reasoningEnabled = capabilities.reasoning && typeof capabilities.reasoning === 'object' && capabilities.reasoning.enabled;
    
    if (reasoningEnabled) {
      const budgetTokens = Number(capabilities.reasoning.budgetTokens || 4096);
      const currentMaxTokens = Number(agentData.maxTokens || 4096);
      const currentTopP = Number(agentData.topP || 0.8);
      const currentTemperature = Number(agentData.temperature || 0.7);
      
      const constraints = {
        warnings: [],
        changes: {}
      };
      
      // Rule 1: top_p must be >= 0.95 when thinking is enabled
      if (currentTopP < 0.95) {
        constraints.warnings.push(`top_p must be ≥ 0.95 (current: ${currentTopP})`);
        constraints.changes.topP = 0.95;
      }
      
      // Rule 2: temperature may only be set to 1 when thinking is enabled
      if (currentTemperature !== 1) {
        constraints.warnings.push(`temperature must be 1.0 (current: ${currentTemperature})`);
        constraints.changes.temperature = 1;
      }
      
      // Rule 3: max_tokens must be greater than thinking.budget_tokens
      if (currentMaxTokens <= budgetTokens) {
        const newMaxTokens = Number(budgetTokens) + 1024;
        constraints.warnings.push(`max_tokens must be > ${budgetTokens} (current: ${currentMaxTokens})`);
        constraints.changes.maxTokens = newMaxTokens;
      }
      
      return constraints;
    }
    
    return { warnings: [], changes: {} };
  };

  // Function to apply reasoning constraint changes
  const applyReasoningConstraints = () => {
    const constraints = validateReasoningConstraints(selectedCapabilities);
    if (Object.keys(constraints.changes).length > 0) {
      // Ensure all values are properly typed as numbers
      const typedChanges = {};
      Object.keys(constraints.changes).forEach(key => {
        const value = constraints.changes[key];
        typedChanges[key] = typeof value === 'number' ? value : Number(value);
      });
      
      updateAgentData(typedChanges);
      console.log('🧠 Applied reasoning constraints:', typedChanges);
    }
  };

  const handleCapabilityChange = (capability, enabled) => {
    const updatedCapabilities = {
      ...selectedCapabilities
    };
    
    // Get capability configuration
    const capabilityConfig = CAPABILITIES.find(c => c.id === capability);
    
    if (enabled) {
      // For all capabilities, preserve existing config or use default
      if (capabilityConfig) {
        console.log('🔧 Enabling capability:', capability, 'with config:', capabilityConfig.config);
        updatedCapabilities[capability] = {
          enabled: true,
          ...(selectedCapabilities[capability] && typeof selectedCapabilities[capability] === 'object' 
            ? { ...selectedCapabilities[capability], enabled: true } 
            : capabilityConfig.config)
        };
        console.log('🔧 Updated capability config:', updatedCapabilities[capability]);
      } else {
        updatedCapabilities[capability] = { enabled: true };
      }
    } else {
      // For all capabilities, preserve config but mark as disabled
      if (capabilityConfig) {
        updatedCapabilities[capability] = {
          enabled: false,
          ...(selectedCapabilities[capability] && typeof selectedCapabilities[capability] === 'object' 
            ? { ...selectedCapabilities[capability], enabled: false } 
            : { ...capabilityConfig.config, enabled: false })
        };
      } else {
        updatedCapabilities[capability] = { enabled: false };
      }
    }
    
    setSelectedCapabilities(updatedCapabilities);
    updateAgentData({ modelCapabilities: updatedCapabilities });
    
    // Show warnings for reasoning constraints
    if (capability === 'reasoning' && enabled) {
      const constraints = validateReasoningConstraints(updatedCapabilities);
      if (constraints.warnings.length > 0) {
        console.warn('🧠 Bedrock Reasoning Constraints:', constraints.warnings);
      }
    }
  };

  const handleConfigChange = (capability, field, value) => {
    console.log('🔧 Config Change:', { capability, field, value, currentState: selectedCapabilities[capability] });
    
    const updatedCapabilities = {
      ...selectedCapabilities,
      [capability]: {
        ...selectedCapabilities[capability],
        [field]: value
      }
    };
    
    console.log('🔧 Updated Capabilities:', updatedCapabilities[capability]);
    
    setSelectedCapabilities(updatedCapabilities);
    updateAgentData({ modelCapabilities: updatedCapabilities });
  };

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Configure Model Capabilities
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Select the capabilities your agent will use. These determine what your agent can do beyond basic text generation.
        </p>
      </div>

      {/* Error Display */}
      {errors.modelCapabilities && (
        <div style={{
          padding: 12,
          backgroundColor: '#BF616A20',
          border: '1px solid #BF616A',
          borderRadius: 6,
          marginBottom: 16,
          color: '#BF616A'
        }}>
          <strong>⚠️ {errors.modelCapabilities}</strong>
        </div>
      )}

      {/* Reasoning Constraints Warning */}
      {(() => {
        const constraints = validateReasoningConstraints(selectedCapabilities);
        if (constraints.warnings.length > 0) {
          return (
            <div style={{
              padding: 16,
              backgroundColor: '#E5A50A20',
              border: '1px solid #E5A50A',
              borderRadius: 6,
              marginBottom: 16,
              color: '#E5A50A'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12 }}>
                <div>
                  <strong>🧠 Bedrock Reasoning Constraints:</strong>
                  <p style={{ margin: '8px 0 0 0', fontSize: 14, opacity: 0.9 }}>
                    The following model parameters need to be adjusted for reasoning to work properly:
                  </p>
                </div>
                <button
                  onClick={applyReasoningConstraints}
                  style={{
                    padding: '8px 16px',
                    backgroundColor: '#E5A50A',
                    color: '#2E3440',
                    border: 'none',
                    borderRadius: 4,
                    fontSize: 14,
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.2s ease'
                  }}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#F59E0B'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#E5A50A'}
                >
                  Apply Changes
                </button>
              </div>
              <ul style={{ margin: '0 0 0 0', paddingLeft: 20 }}>
                {constraints.warnings.map((warning, index) => (
                  <li key={index} style={{ fontSize: 14, marginBottom: 4 }}>{warning}</li>
                ))}
              </ul>
            </div>
          );
        }
        return null;
      })()}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>
        {/* Left Column - Capabilities Selection */}
        <div>
          <Card title="🚀 Available Capabilities" padding="medium" style={{ marginBottom: 24 }}>
            <div style={{ marginBottom: 16 }}>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Select the capabilities you want to enable for your agent. Each capability adds specific functionality.
              </p>
            </div>

            <div style={{ display: 'grid', gap: 12 }}>
              {CAPABILITIES.map((capability) => {
                // Check if capability is disabled due to dependencies
                const dependsOnData = capability.dependsOn ? selectedCapabilities[capability.dependsOn] : null;
                const dependsOnEnabled = dependsOnData && typeof dependsOnData === 'object' 
                  ? dependsOnData.enabled 
                  : dependsOnData || false;
                const isDisabled = capability.dependsOn && !dependsOnEnabled;
                // Handle both boolean and object configurations
                const capabilityData = selectedCapabilities[capability.id];
                const isEnabled = capabilityData && typeof capabilityData === 'object' 
                  ? capabilityData.enabled 
                  : capabilityData || false;
                

                

                
                return (
                  <div
                    key={capability.id}
                    style={{
                      padding: 16,
                      border: isEnabled ? '2px solid #61dafb' : '1px solid #3B4252',
                      borderRadius: 8,
                      background: isEnabled ? '#61dafb10' : '#2E3440',
                      transition: 'all 0.2s ease',
                      opacity: capability.futureFeature || isDisabled ? 0.5 : 1
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                        <div style={{ fontSize: 24 }}>{capability.icon}</div>
                        <div>
                          <h4 style={{ 
                            color: capability.futureFeature || isDisabled ? '#6B7280' : '#61dafb', 
                            fontSize: 16, 
                            margin: 0, 
                            marginBottom: 4 
                          }}>
                            {capability.name}
                            {capability.futureFeature && (
                              <span style={{ color: '#A3BE8C', fontSize: 12, marginLeft: 8, fontWeight: 'normal' }}>
                                (Future)
                              </span>
                            )}
                            {isDisabled && (
                              <span style={{ color: '#BF616A', fontSize: 12, marginLeft: 8, fontWeight: 'normal' }}>
                                (Requires {CAPABILITIES.find(c => c.id === capability.dependsOn)?.name || capability.dependsOn})
                              </span>
                            )}
                          </h4>
                          <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                            {capability.description}
                            {isDisabled && (
                              <span style={{ color: '#BF616A', fontSize: 11, display: 'block', marginTop: 4 }}>
                                Enable {CAPABILITIES.find(c => c.id === capability.dependsOn)?.name || capability.dependsOn} first.
                              </span>
                            )}
                          </p>
                        </div>
                      </div>
                      <label style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 8,
                        cursor: capability.futureFeature || isDisabled ? 'not-allowed' : 'pointer'
                      }}>
                        <input
                          type="checkbox"
                          checked={isEnabled}
                          onChange={(e) => {
                            if (!capability.futureFeature && !isDisabled) {
                              handleCapabilityChange(capability.id, e.target.checked);
                            }
                          }}
                          disabled={capability.futureFeature || isDisabled}
                          style={{ margin: 0, opacity: capability.futureFeature || isDisabled ? 0.5 : 1 }}
                        />
                      </label>
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>

          {/* Capabilities Summary */}
          <Card title="📊 Capabilities Summary" padding="medium">
            <div style={{ display: 'grid', gap: 12 }}>
              {CAPABILITIES.map((capability) => {
                const capabilityData = selectedCapabilities[capability.id];
                const isEnabled = capabilityData && typeof capabilityData === 'object' 
                  ? capabilityData.enabled 
                  : capabilityData || false;
                
                return isEnabled ? (
                  <div
                    key={capability.id}
                    style={{
                      padding: 12,
                      background: '#2E3440',
                      borderRadius: 6,
                      border: '1px solid #3B4252'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                      <span style={{ fontSize: 16 }}>{capability.icon}</span>
                      <span style={{ color: '#A3BE8C', fontSize: 14, fontWeight: 600 }}>
                        {capability.name}
                      </span>
                      <span style={{ color: '#6B7280', fontSize: 11 }}>✓ Enabled</span>
                    </div>
                    <p style={{ color: '#D8DEE9', fontSize: 12, margin: 0, opacity: 0.8 }}>
                      {capability.description}
                    </p>
                  </div>
                ) : null;
              })}
            </div>
          </Card>
        </div>

        {/* Right Column - Configuration */}
        <div>
          {/* Guardrails Configuration */}
          {(selectedCapabilities.guardrails && typeof selectedCapabilities.guardrails === 'object' && selectedCapabilities.guardrails.enabled) && (
            <Card title="🛡️ Guardrails Configuration" padding="medium" style={{ marginBottom: 24 }}>
              <div style={{ display: 'grid', gap: 16 }}>
                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Guardrail ID
                  </label>
                  <input
                    type="text"
                    value={selectedCapabilities.guardrails?.guardrailId || 'us.guardrail.v1:0'}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailId', e.target.value)}
                    style={{
                      width: '100%',
                      padding: '12px 16px',
                      borderRadius: 8,
                      border: '1px solid #3B4252',
                      background: '#2E3440',
                      color: '#D8DEE9',
                      fontSize: 14
                    }}
                    placeholder="us.guardrail.v1:0"
                    required
                  />
                  <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                    Default: us.guardrail.v1:0. Enter custom guardrail ID if needed.
                  </p>
                </div>

                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Guardrail Version
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="10"
                    value={selectedCapabilities.guardrails?.guardrailVersion || 1}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailVersion', parseInt(e.target.value) || 1)}
                    style={{
                      width: '100%',
                      padding: '12px 16px',
                      borderRadius: 8,
                      border: '1px solid #3B4252',
                      background: '#2E3440',
                      color: '#D8DEE9',
                      fontSize: 14
                    }}
                  />
                  <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                    Enter the guardrail version number (1-10).
                  </p>
                </div>

                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Guardrail Trace Mode
                  </label>
                  <select
                    value={selectedCapabilities.guardrails?.guardrailTrace || 'enabled'}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailTrace', e.target.value)}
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
                    <option value="enabled">Enabled</option>
                    <option value="disabled">Disabled</option>
                    <option value="enabled_full">Enabled Full</option>
                  </select>
                </div>

                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Processing Mode
                  </label>
                  <select
                    value={selectedCapabilities.guardrails?.guardrailStreamProcessingMode || 'sync'}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailStreamProcessingMode', e.target.value)}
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
                    <option value="sync">Synchronous</option>
                    <option value="async">Asynchronous</option>
                  </select>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  <div>
                    <label style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 8,
                      color: '#D8DEE9',
                      fontSize: 13,
                      cursor: 'pointer'
                    }}>
                      <input
                        type="checkbox"
                        checked={selectedCapabilities.guardrails?.guardrailRedactInput !== undefined ? selectedCapabilities.guardrails.guardrailRedactInput : true}
                        onChange={(e) => {
                          console.log('🔧 Redact Input Checkbox:', { checked: e.target.checked, currentValue: selectedCapabilities.guardrails?.guardrailRedactInput });
                          handleConfigChange('guardrails', 'guardrailRedactInput', e.target.checked);
                        }}
                        style={{ margin: 0 }}
                      />
                      Redact Input (Default: True)
                    </label>
                    <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Replace input with placeholder if guardrail triggers
                    </p>
                  </div>

                  <div>
                    <label style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 8,
                      color: '#D8DEE9',
                      fontSize: 13,
                      cursor: 'pointer'
                    }}>
                      <input
                        type="checkbox"
                        checked={selectedCapabilities.guardrails?.guardrailRedactOutput !== undefined ? selectedCapabilities.guardrails.guardrailRedactOutput : false}
                        onChange={(e) => {
                          console.log('🔧 Redact Output Checkbox:', { checked: e.target.checked, currentValue: selectedCapabilities.guardrails?.guardrailRedactOutput });
                          handleConfigChange('guardrails', 'guardrailRedactOutput', e.target.checked);
                        }}
                        style={{ margin: 0 }}
                      />
                      Redact Output (Default: False)
                    </label>
                    <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Replace output with placeholder if guardrail triggers
                    </p>
                  </div>
                </div>

                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Input Redaction Message
                  </label>
                  <input
                    type="text"
                    value={selectedCapabilities.guardrails?.guardrailRedactInputMessage || '[User input redacted.]'}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailRedactInputMessage', e.target.value)}
                    style={{
                      width: '100%',
                      padding: '12px 16px',
                      borderRadius: 8,
                      border: '1px solid #3B4252',
                      background: '#2E3440',
                      color: '#D8DEE9',
                      fontSize: 14
                    }}
                    placeholder="[User input redacted.]"
                  />
                </div>

                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Output Redaction Message
                  </label>
                  <input
                    type="text"
                    value={selectedCapabilities.guardrails?.guardrailRedactOutputMessage || '[Assistant output redacted.]'}
                    onChange={(e) => handleConfigChange('guardrails', 'guardrailRedactOutputMessage', e.target.value)}
                    style={{
                      width: '100%',
                      padding: '12px 16px',
                      borderRadius: 8,
                      border: '1px solid #3B4252',
                      background: '#2E3440',
                      color: '#D8DEE9',
                      fontSize: 14
                    }}
                    placeholder="[Assistant output redacted.]"
                  />
                </div>
              </div>
            </Card>
          )}



          {/* Reasoning Configuration */}
          {(selectedCapabilities.reasoning && typeof selectedCapabilities.reasoning === 'object' && selectedCapabilities.reasoning.enabled) && (
            <Card title="🧠 Reasoning Configuration" padding="medium" style={{ marginBottom: 24 }}>
              <div style={{ display: 'grid', gap: 16 }}>
                <div>
                  <label style={{ 
                    display: 'block', 
                    color: '#D8DEE9', 
                    fontSize: 14, 
                    marginBottom: 8,
                    fontWeight: 600
                  }}>
                    Reasoning Budget (tokens)
                  </label>
                  <input
                    type="number"
                    value={selectedCapabilities.reasoning?.budgetTokens || 4096}
                    onChange={(e) => handleConfigChange('reasoning', 'budgetTokens', parseInt(e.target.value))}
                    min={1024}
                    max={8192}
                    style={{
                      width: '100%',
                      padding: '12px 16px',
                      borderRadius: 8,
                      border: '1px solid #3B4252',
                      background: '#2E3440',
                      color: '#D8DEE9',
                      fontSize: 14
                    }}
                  />
                  <p style={{ color: '#6B7280', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                    Maximum tokens for reasoning steps (1024-8192)
                  </p>
                </div>


              </div>
            </Card>
          )}







        </div>
      </div>
    </div>
  );
};

export default ModelCapabilitiesStep; 
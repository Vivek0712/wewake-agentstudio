import React, { useState, useEffect } from 'react';
import { Card, Button, Input } from '../../ui';
import { strandsTools, marketplaceTools } from '../data/StrandsToolsCatalog';

const ToolsStep = ({ agentData, updateAgentData, errors = {} }) => {
  const [selectedTools, setSelectedTools] = useState(agentData.selectedTools || []);
  const [customTools, setCustomTools] = useState(agentData.customTools || []);
  const [uploadedTools, setUploadedTools] = useState(agentData.uploadedTools || []);
  const [toolConfigurations, setToolConfigurations] = useState(agentData.toolConfigurations || {});
  const [placeholderConfig, setPlaceholderConfig] = useState(agentData.placeholderConfig || {});
  const [globalEnvVars, setGlobalEnvVars] = useState(agentData.globalEnvVars || {});
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState('strands');
  const [showConfigForTool, setShowConfigForTool] = useState(null);
  const [showGlobalEnvVars, setShowGlobalEnvVars] = useState(false);

  // Update agent data when selections change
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
    setSelectedTools(prev => {
      if (prev.includes(toolId)) {
        return prev.filter(id => id !== toolId);
      } else {
        return [...prev, toolId];
      }
    });
  };

  const handleToolConfigChange = (toolId, config) => {
    const newToolConfigurations = {
      ...toolConfigurations,
      [toolId]: { ...toolConfigurations[toolId], ...config }
    };
    setToolConfigurations(newToolConfigurations);
    updateAgentData({ toolConfigurations: newToolConfigurations });
  };

  const handlePlaceholderConfigChange = (toolId, field, usePlaceholder) => {
    const newPlaceholderConfig = {
      ...placeholderConfig,
      [toolId]: { ...placeholderConfig[toolId], [field]: usePlaceholder }
    };
    setPlaceholderConfig(newPlaceholderConfig);
    updateAgentData({ placeholderConfig: newPlaceholderConfig });
  };

  const shouldShowPlaceholderOption = (field, value) => {
    // Show placeholder option for sensitive fields
    const sensitiveFields = ['api_key', 'token', 'secret', 'password', 'auth'];
    return sensitiveFields.some(sensitive => field.toLowerCase().includes(sensitive));
  };

  const renderToolCard = (tool) => {
    const isSelected = selectedTools.includes(tool.id);
    const showConfig = showConfigForTool === tool.id;
    const enhancedConfig = tool.enhancedConfig;

    return (
      <Card key={tool.id} style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div style={{ flex: 1, cursor: 'pointer' }} onClick={() => handleToolToggle(tool.id)}>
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
            {isSelected && (enhancedConfig?.environmentVariables || tool.environment_variables?.length > 0) && (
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
                  </>
                )}
              </div>
            )}

            {!enhancedConfig?.environmentVariables && !tool.environment_variables?.length && (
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
                  <option value="disabled">disabled</option>
                  <option value="enabled">enabled</option>
                </select>
                <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                  Enable console mode for tool debugging (Default: disabled)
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
            {filteredMarketplaceTools.map(renderToolCard)}
          </div>
        )}

        {activeTab === 'custom' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Custom Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Create and manage your own custom tools.
              </p>
            </div>
            {customTools.map(renderToolCard)}
          </div>
        )}

        {activeTab === 'uploaded' && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <h3 style={{ color: '#A3BE8C', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>Uploaded Tools</h3>
              <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
                Tools uploaded from external sources.
              </p>
            </div>
            {uploadedTools.map(renderToolCard)}
          </div>
        )}
      </div>
    </div>
  );
};

export default ToolsStep;

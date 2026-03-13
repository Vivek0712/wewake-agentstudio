import React, { useState } from 'react';
import { Card, Button, Select, Input } from '../../ui';

const RuntimeStep = ({ agentData, updateAgentData, errors = {} }) => {
  // MCP Configuration - Step 5
  console.log('🔧 RuntimeStep (Step 5 - MCP Configuration) rendered');

  // Initialize placeholder configuration for MCP
  const [mcpPlaceholderConfig, setMcpPlaceholderConfig] = useState(agentData.mcp?.placeholderConfig || {});

  const updateMCP = (updates) => {
    console.log('🔧 Debug: updateMCP called with:', updates);
    console.log('🔧 Debug: Current agentData.mcp:', agentData.mcp);
    const newMcpConfig = { ...agentData.mcp, ...updates };
    console.log('🔧 Debug: New MCP config:', newMcpConfig);
    updateAgentData({
      mcp: newMcpConfig
    });
  };

  const handleMcpPlaceholderConfigChange = (clientId, field, usePlaceholder) => {
    const newMcpPlaceholderConfig = {
      ...mcpPlaceholderConfig,
      [clientId]: {
        ...mcpPlaceholderConfig[clientId],
        [field]: usePlaceholder
      }
    };
    setMcpPlaceholderConfig(newMcpPlaceholderConfig);
    updateAgentData({ 
      mcp: { 
        ...agentData.mcp, 
        placeholderConfig: newMcpPlaceholderConfig 
      } 
    });
  };

  const addMCPClient = () => {
    const newClient = {
      id: `mcp_${Date.now()}`,
      name: `MCP Client ${(agentData.mcp?.clients?.length || 0) + 1}`,
      enabled: false,
      transportType: 'stdio',
      command: '',
      args: '',
      url: '',
      selectedServer: '',
      discoveryMode: 'list',
      semanticQuery: ''
    };

    const updatedClients = [...(agentData.mcp?.clients || []), newClient];
    updateMCP({ clients: updatedClients });
  };

  const updateMCPClient = (clientId, updates) => {
    const updatedClients = (agentData.mcp?.clients || []).map(client => 
      client.id === clientId ? { ...client, ...updates } : client
    );
    updateMCP({ clients: updatedClients });
  };

  const removeMCPClient = (clientId) => {
    const updatedClients = (agentData.mcp?.clients || []).filter(client => client.id !== clientId);
    updateMCP({ clients: updatedClients });
  };

  const mcpTransportTypes = [
    { 
      value: 'stdio', 
      label: 'STDIO Transport', 
      description: 'Connect to MCP servers using standard input/output',
      fields: ['command', 'args']
    },
    { 
      value: 'streamable_http', 
      label: 'Streamable HTTP Transport', 
      description: 'Connect to MCP servers using HTTP with streamable events',
      fields: ['url']
    }
  ];

  const predefinedMCPServers = [
    {
      name: 'AWS Documentation MCP',
      description: 'Access AWS documentation and guides',
      command: 'uvx',
      args: ['awslabs.aws-documentation-mcp-server@latest'],
      transport: 'stdio'
    },
    {
      name: 'AWS Diagram MCP',
      description: 'Generate AWS architecture diagrams',
      command: 'uvx',
      args: ['awslabs.aws-diagram-mcp-server@latest'],
      transport: 'stdio'
    }
  ];

  const renderMCPClient = (client) => (
    <Card key={client.id} padding="large" style={{ marginBottom: 24, border: '2px solid #2E3440' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <h4 style={{ color: '#ECEFF4', fontSize: 18, margin: 0, marginBottom: 4 }}>
            {client.name}
          </h4>
          <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
            MCP Client Configuration
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <Button
            variant={client.enabled ? 'primary' : 'outline'}
            onClick={() => updateMCPClient(client.id, { enabled: !client.enabled })}
          >
            {client.enabled ? 'Enabled' : 'Enable'}
          </Button>
          <Button
            variant="outline"
            onClick={() => removeMCPClient(client.id)}
            style={{ color: '#BF616A', borderColor: '#BF616A' }}
          >
            Remove
          </Button>
        </div>
      </div>

      {client.enabled && (
        <div>
          {/* Client Name */}
          <div style={{ marginBottom: 24 }}>
            <Input
              label="Client Name"
              placeholder="e.g., AWS Docs MCP"
              value={client.name}
              onChange={(e) => updateMCPClient(client.id, { name: e.target.value })}
              hint="Give your MCP client a descriptive name"
            />
          </div>

          {/* Transport Type Selection */}
          <div style={{ marginBottom: 24 }}>
            <Select
              label="Transport Type"
              value={client.transportType || 'stdio'}
              onChange={(e) => updateMCPClient(client.id, { transportType: e.target.value })}
              options={mcpTransportTypes}
              hint="Choose the transport protocol for MCP communication"
            />
          </div>

          {/* STDIO Configuration */}
          {client.transportType === 'stdio' && (
            <div>
              <div style={{ marginBottom: 24 }}>
                <Input
                  label="Command"
                  placeholder="e.g., uvx"
                  value={client.command || ''}
                  onChange={(e) => updateMCPClient(client.id, { command: e.target.value })}
                  hint="The command to execute for the MCP server"
                />
              </div>

              <div style={{ marginBottom: 24 }}>
                <Input
                  label="Arguments"
                  placeholder="e.g., awslabs.aws-documentation-mcp-server@latest"
                  value={client.args || ''}
                  onChange={(e) => updateMCPClient(client.id, { args: e.target.value })}
                  hint="Space-separated arguments for the command"
                />
              </div>
              
              {/* Placeholder Configuration for STDIO */}
              <div style={{ marginBottom: 24, padding: 16, backgroundColor: '#2E3440', borderRadius: 8, border: '1px solid #3B4252' }}>
                <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
                  🔒 Marketplace Export Security
                </h5>
                <div style={{ display: 'grid', gap: 12 }}>
                  <div>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                      <input
                        type="checkbox"
                        checked={mcpPlaceholderConfig[client.id]?.command || false}
                        onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'command', e.target.checked)}
                        style={{ margin: 0, borderRadius: 4 }}
                      />
                      <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                        Replace command with placeholder when publishing to marketplace
                      </span>
                    </label>
                    <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Protects sensitive command paths or executable names
                    </p>
                  </div>
                  
                  <div>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                      <input
                        type="checkbox"
                        checked={mcpPlaceholderConfig[client.id]?.args || false}
                        onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'args', e.target.checked)}
                        style={{ margin: 0, borderRadius: 4 }}
                      />
                      <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                        Replace arguments with placeholder when publishing to marketplace
                      </span>
                    </label>
                    <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                      Protects sensitive arguments like API keys or server URLs
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* HTTP Endpoint */}
          {client.transportType === 'streamable_http' && (
            <div style={{ marginBottom: 24 }}>
              <Input
                label="Server URL"
                placeholder="https://your-mcp-server"
                value={client.url || ''}
                onChange={(e) => updateMCPClient(client.id, { url: e.target.value })}
                hint="Provide the MCP server URL"
              />
            </div>
          )}

          {/* Authentication Configuration (HTTP only) */}
          {client.transportType === 'streamable_http' && (
          <div style={{ marginBottom: 24 }}>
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
            
            {/* Auth Type Selection */}
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', color: '#A3BE8C', fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                Authentication Type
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
                value={client.authType || 'none'}
                onChange={(e) => updateMCPClient(client.id, { authType: e.target.value })}
              >
                <option value="none">None</option>
                <option value="basic">Basic Authentication</option>
                <option value="bearer">Bearer Token</option>
                <option value="api_key">API Key</option>
              </select>
            </div>

            {/* Basic Auth Fields */}
            {client.authType === 'basic' && (
              <div style={{ display: 'flex', gap: 12, marginBottom: 16 }}>
                <div style={{ flex: 1 }}>
                  <Input
                    label="Username"
                    placeholder="username"
                    value={client.authUsername || ''}
                    onChange={(e) => updateMCPClient(client.id, { authUsername: e.target.value })}
                    hint="Username for basic authentication"
                  />
                </div>
                <div style={{ flex: 1 }}>
                  <Input
                    label="Password"
                    type="password"
                    placeholder="password"
                    value={client.authPassword || ''}
                    onChange={(e) => updateMCPClient(client.id, { authPassword: e.target.value })}
                    hint="Password for basic authentication"
                  />
                </div>
              </div>
            )}

            {/* Bearer token is resolved in generated code (no UI input). */}

            {/* API Key Fields */}
            {client.authType === 'api_key' && (
              <div style={{ display: 'flex', gap: 12, marginBottom: 16 }}>
                <div style={{ flex: 1 }}>
                  <Input
                    label="API Key"
                    type="password"
                    placeholder="your_api_key_here"
                    value={client.authToken || ''}
                    onChange={(e) => updateMCPClient(client.id, { authToken: e.target.value })}
                    hint="API key for authentication"
                  />
                </div>
                <div style={{ flex: 1 }}>
                  <Input
                    label="Header Name"
                    placeholder="X-API-Key"
                    value={client.authHeaderName || 'Authorization'}
                    onChange={(e) => updateMCPClient(client.id, { authHeaderName: e.target.value })}
                    hint="Header name for API key (default: Authorization)"
                  />
                </div>
              </div>
            )}

            {/* Auth Placeholder Configuration */}
            {(client.authType === 'basic' || client.authType === 'bearer' || client.authType === 'api_key') && (
              <div style={{ marginBottom: 16, padding: 12, backgroundColor: '#2E3440', borderRadius: 6, border: '1px solid #3B4252' }}>
                <h6 style={{ color: '#A3BE8C', fontSize: 12, margin: '0 0 8px', fontWeight: 600 }}>
                  🔒 Authentication Security
                </h6>
                <div style={{ display: 'grid', gap: 8 }}>
                  {client.authType === 'basic' && (
                    <>
                      <div>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="checkbox"
                            checked={mcpPlaceholderConfig[client.id]?.authUsername || false}
                            onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'authUsername', e.target.checked)}
                            style={{ margin: 0, borderRadius: 4 }}
                          />
                          <span style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 500 }}>
                            Replace username with placeholder
                          </span>
                        </label>
                      </div>
                      <div>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                          <input
                            type="checkbox"
                            checked={mcpPlaceholderConfig[client.id]?.authPassword || false}
                            onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'authPassword', e.target.checked)}
                            style={{ margin: 0, borderRadius: 4 }}
                          />
                          <span style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 500 }}>
                            Replace password with placeholder
                          </span>
                        </label>
                      </div>
                    </>
                  )}
                  {client.authType === 'api_key' && (
                    <div>
                      <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={mcpPlaceholderConfig[client.id]?.authToken || false}
                          onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'authToken', e.target.checked)}
                          style={{ margin: 0, borderRadius: 4 }}
                        />
                        <span style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 500 }}>
                          Replace API key with placeholder
                        </span>
                      </label>
                    </div>
                  )}
                  {client.authType === 'api_key' && (
                    <div>
                      <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={mcpPlaceholderConfig[client.id]?.authHeaderName || false}
                          onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'authHeaderName', e.target.checked)}
                          style={{ margin: 0, borderRadius: 4 }}
                        />
                        <span style={{ color: '#D8DEE9', fontSize: 12, fontWeight: 500 }}>
                          Replace header name with placeholder
                        </span>
                      </label>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
          )}
          
          {/* Placeholder Configuration for HTTP/SSE */}
          <div style={{ marginBottom: 24, padding: 16, backgroundColor: '#2E3440', borderRadius: 8, border: '1px solid #3B4252' }}>
            <h5 style={{ color: '#A3BE8C', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>
              🔒 Marketplace Export Security
            </h5>
            <div>
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={mcpPlaceholderConfig[client.id]?.url || false}
                  onChange={(e) => handleMcpPlaceholderConfigChange(client.id, 'url', e.target.checked)}
                  style={{ margin: 0, borderRadius: 4 }}
                />
                <span style={{ color: '#D8DEE9', fontSize: 13, fontWeight: 500 }}>
                  Replace server URL with placeholder when publishing to marketplace
                </span>
              </label>
              <p style={{ color: '#81A1C1', fontSize: 11, margin: '4px 0 0', fontStyle: 'italic' }}>
                Protects sensitive server URLs, authentication tokens, or internal endpoints
              </p>
            </div>
          </div>

          {/* Predefined MCP Servers */}
          <div style={{ marginBottom: 24 }}>
            <h4 style={{ color: '#ECEFF4', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>
              Quick Setup - Predefined MCP Servers
            </h4>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 12 }}>
              {predefinedMCPServers.map(server => (
                <Card key={server.name} padding="medium" style={{ 
                  border: client.selectedServer === server.name ? '2px solid #A3BE8C' : '2px solid transparent',
                  cursor: 'pointer'
                }}>
                  <div onClick={() => {
                    updateMCPClient(client.id, {
                      selectedServer: server.name,
                      transportType: server.transport,
                      command: server.command,
                      args: server.args.join(' ')
                    });
                  }}>
                    <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                      {server.name}
                    </h5>
                    <p style={{ color: '#D8DEE9', fontSize: 12, margin: '0 0 8px', opacity: 0.8 }}>
                      {server.description}
                    </p>
                    <div style={{ fontSize: 11, color: '#81A1C1', fontFamily: 'monospace' }}>
                      {server.command} {server.args.join(' ')}
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        </div>
      )}
    </Card>
  );

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          MCP Configuration (Step 5)
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Configure multiple MCP clients to connect to external tools and services
        </p>
      </div>

      {/* Error Display */}
      {errors.components && (
        <div style={{
          padding: 12,
          backgroundColor: '#BF616A20',
          border: '1px solid #BF616A',
          borderRadius: 6,
          marginBottom: 16,
          color: '#BF616A'
        }}>
          <strong>⚠️ {errors.components}</strong>
        </div>
      )}

      {/* Tab Navigation */}
      <div style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', borderBottom: '2px solid #2E3440' }}>
          <button
              style={{
              padding: '12px 24px',
              background: '#2E3440',
              color: '#61dafb',
              border: 'none',
              cursor: 'default',
              fontSize: 14,
              fontWeight: 600,
              borderBottom: '2px solid #61dafb'
            }}
          >
            🔌 MCP Configuration
          </button>
          {/* Removed AgentCore Components (Coming Soon) tab per request */}
        </div>
      </div>

      {/* MCP Configuration Content */}
          <div>
        <div style={{ marginBottom: 24 }}>
          <h3 style={{ color: '#A3BE8C', fontSize: 20, margin: 0, marginBottom: 8 }}>
            🔌 MCP (Model Context Protocol) Configuration
            </h3>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
            Configure multiple MCP clients to connect to external tools and services
            </p>
          </div>

        {/* Add MCP Client Button */}
        <Card padding="large" style={{ marginBottom: 24, background: '#2E3440' }}>
          <div style={{ textAlign: 'center' }}>
          <Button
              variant="primary"
              onClick={addMCPClient}
              style={{ 
                fontSize: 16, 
                padding: '12px 24px',
                background: 'linear-gradient(135deg, #61dafb 0%, #A3BE8C 100%)',
                border: 'none',
                color: '#1A1D23',
                fontWeight: 600
              }}
            >
              ➕ Add MCP Client
          </Button>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: '12px 0 0', opacity: 0.8 }}>
              Add as many MCP clients as you need. Each client can connect to different MCP servers.
            </p>
          </div>
      </Card>



        {/* MCP Clients List */}
        {(agentData.mcp?.clients || []).length === 0 ? (
          <Card padding="large" style={{ textAlign: 'center', opacity: 0.7 }}>
            <div style={{ fontSize: 48, marginBottom: 16 }}>🔌</div>
            <h4 style={{ color: '#ECEFF4', fontSize: 18, margin: '0 0 8px', fontWeight: 600 }}>
              No MCP Clients Configured
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
              Click "Add MCP Client" above to get started
            </p>
          </Card>
        ) : (
          <div>
            {(agentData.mcp?.clients || []).map(client => renderMCPClient(client))}
          </div>
        )}

        {/* Summary */}
        {(agentData.mcp?.clients || []).length > 0 && (
          <Card padding="medium" style={{ marginTop: 24, background: '#23272E' }}>
            <h4 style={{ color: '#61dafb', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>
              📊 MCP Configuration Summary
            </h4>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16 }}>
              <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Total Clients
                </h5>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {(agentData.mcp?.clients || []).length}
            </p>
          </div>
          <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Enabled Clients
                </h5>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {(agentData.mcp?.clients || []).filter(c => c.enabled).length}
            </p>
          </div>
          <div>
                <h5 style={{ color: '#ECEFF4', fontSize: 14, margin: '0 0 4px', fontWeight: 600 }}>
                  Transport Types
                </h5>
            <p style={{ color: '#D8DEE9', fontSize: 13, margin: 0, opacity: 0.8 }}>
                  {[...new Set((agentData.mcp?.clients || []).map(c => c.transportType))].join(', ')}
            </p>
          </div>
        </div>
      </Card>
        )}
      </div>
    </div>
  );
};

export default RuntimeStep; 
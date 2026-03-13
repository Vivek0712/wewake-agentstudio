import React from 'react';
import { Card, Button, Select, Input } from '../../ui';

const ComponentsStep = ({ agentData, updateAgentData, errors = {} }) => {
  // Only MCP tab is accessible, AgentCore is disabled
  console.log('🔧 ComponentsStep rendered with updated MCP configuration');

  const updateMCP = (updates) => {
    updateAgentData({
      mcp: { ...agentData.mcp, ...updates }
    });
  };

  // Future AgentCore update functions (currently disabled)
  // const updateAgentCore = (updates) => {
  //   updateAgentData({
  //     agentCore: { ...agentData.agentCore, ...updates }
  //   });
  // };

  // const updateSessionManager = (updates) => {
  //   updateAgentData({
  //     sessionManager: { ...agentData.sessionManager, ...updates }
  //   });
  // };

  // const updateStateManager = (updates) => {
  //   updateAgentData({
  //     stateManager: { ...agentData.stateManager, ...updates }
  //   });
  // };

  // const updateHooks = (updates) => {
  //   updateAgentData({
  //     hooks: { ...agentData.hooks, ...updates }
  //   });
  // };

  // const updateConversationManager = (updates) => {
  //   updateAgentData({
  //     conversationManager: { ...agentData.conversationManager, ...updates }
  //   });
  // };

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
    },
    { 
      value: 'sse', 
      label: 'Server-Sent Events (SSE)', 
      description: 'Connect to MCP servers using Server-Sent Events',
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

  // Future AgentCore configuration types (currently disabled)
  // const sessionManagerTypes = [
  //   { value: 'default', label: 'Default Session Manager', description: 'Standard session management with conversation history' },
  //   { value: 'custom', label: 'Custom Session Manager', description: 'Custom session management with specific configuration' },
  //   { value: 'none', label: 'No Session Management', description: 'No session management - stateless agent' }
  // ];

  // const stateManagerTypes = [
  //   { value: 'default', label: 'Default State Manager', description: 'Standard state management with AgentState' },
  //   { value: 'custom', label: 'Custom State Manager', description: 'Custom state management with specific configuration' },
  //   { value: 'none', label: 'No State Management', description: 'No state management - stateless agent' }
  // ];

  // const hookTypes = [
  //   { value: 'pre_execution', label: 'Pre-Execution Hook', description: 'Hook that runs before agent execution' },
  //   { value: 'post_execution', label: 'Post-Execution Hook', description: 'Hook that runs after agent execution' },
  //   { value: 'error_handling', label: 'Error Handling Hook', description: 'Hook that runs when errors occur' },
  //   { value: 'tool_selection', label: 'Tool Selection Hook', description: 'Hook that runs during tool selection' }
  // ];

  const renderMCPTab = () => (
    <div>
      <div style={{ marginBottom: 24 }}>
        <h3 style={{ color: '#A3BE8C', fontSize: 20, margin: 0, marginBottom: 8 }}>
          🔌 MCP (Model Context Protocol) Configuration
        </h3>
        <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
          Configure MCP clients to connect to external tools and services
        </p>
      </div>

      {/* Enable MCP */}
      <Card padding="large" style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
          <div>
            <h4 style={{ color: '#ECEFF4', fontSize: 18, margin: 0, marginBottom: 4 }}>
              MCP Client
            </h4>
            <p style={{ color: '#D8DEE9', fontSize: 14, margin: 0, opacity: 0.8 }}>
              Enable MCP client to connect to external tools
            </p>
          </div>
          <Button
            variant={agentData.mcp?.enabled ? 'primary' : 'outline'}
            onClick={() => updateMCP({ enabled: !agentData.mcp?.enabled })}
          >
            {agentData.mcp?.enabled ? 'Enabled' : 'Enable MCP'}
          </Button>
        </div>

        {agentData.mcp?.enabled && (
          <div>
            {/* Transport Type Selection */}
            <div style={{ marginBottom: 24 }}>
              <Select
                label="Transport Type"
                value={agentData.mcp?.transportType || 'stdio'}
                onChange={(e) => updateMCP({ transportType: e.target.value })}
                options={mcpTransportTypes}
                hint="Choose the transport protocol for MCP communication"
              />
            </div>

            {/* STDIO Configuration */}
            {agentData.mcp?.transportType === 'stdio' && (
              <div>
                <div style={{ marginBottom: 24 }}>
                  <Input
                    label="Command"
                    placeholder="e.g., uvx"
                    value={agentData.mcp?.command || ''}
                    onChange={(e) => updateMCP({ command: e.target.value })}
                    hint="The command to execute for the MCP server"
                  />
                </div>

                <div style={{ marginBottom: 24 }}>
                  <Input
                    label="Arguments"
                    placeholder="e.g., awslabs.aws-documentation-mcp-server@latest"
                    value={agentData.mcp?.args || ''}
                    onChange={(e) => updateMCP({ args: e.target.value })}
                    hint="Space-separated arguments for the command"
                  />
                </div>
              </div>
            )}

            {/* HTTP Configuration */}
            {(agentData.mcp?.transportType === 'streamable_http' || agentData.mcp?.transportType === 'sse') && (
              <div style={{ marginBottom: 24 }}>
                <Input
                  label="Server URL"
                  placeholder="e.g., http://localhost:8000/mcp"
                  value={agentData.mcp?.url || ''}
                  onChange={(e) => updateMCP({ url: e.target.value })}
                  hint={`URL for the ${agentData.mcp?.transportType === 'streamable_http' ? 'Streamable HTTP' : 'SSE'} MCP server`}
                />
              </div>
            )}

            {/* Predefined MCP Servers */}
            <div style={{ marginBottom: 24 }}>
              <h4 style={{ color: '#ECEFF4', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>
                Quick Setup - Predefined MCP Servers
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 12 }}>
                {predefinedMCPServers.map(server => (
                  <Card key={server.name} padding="medium" style={{ 
                    border: agentData.mcp?.selectedServer === server.name ? '2px solid #A3BE8C' : '2px solid transparent',
                    cursor: 'pointer'
                  }}>
                    <div onClick={() => {
                      updateMCP({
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

            {/* MCP Configuration Preview */}
            <div style={{ marginBottom: 24 }}>
              <h4 style={{ color: '#ECEFF4', fontSize: 16, margin: '0 0 12px', fontWeight: 600 }}>
                Generated MCP Code Preview
              </h4>
              <div style={{ 
                background: '#1A1D23', 
                border: '1px solid #2E3440', 
                borderRadius: 8, 
                padding: 16,
                fontFamily: 'monospace',
                fontSize: 12,
                color: '#D8DEE9',
                overflow: 'auto'
              }}>
                {agentData.mcp?.transportType === 'stdio' && agentData.mcp?.command && agentData.mcp?.args && (
                  <pre>{`from strands.tools.mcp import MCPClient
from mcp import StdioServerParameters, stdio_client

# Set up MCP client
mcp_client = MCPClient(lambda: stdio_client(
    StdioServerParameters(
        command="${agentData.mcp.command}", 
        args="${agentData.mcp.args.split(' ')}"
    )
))

# Create an agent with MCP tools
with mcp_client:
    # Get the tools from the MCP server
    tools = mcp_client.list_tools_sync()
    
    # Create an agent with these tools
    agent = Agent(tools=tools)
    agent("Your question here")`}</pre>
                )}
                
                {agentData.mcp?.transportType === 'streamable_http' && agentData.mcp?.url && (
                  <pre>{`from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.tools.mcp.mcp_client import MCPClient

streamable_http_mcp_client = MCPClient(lambda: streamablehttp_client("${agentData.mcp.url}"))

# Create an agent with MCP tools
with streamable_http_mcp_client:
    # Get the tools from the MCP server
    tools = streamable_http_mcp_client.list_tools_sync()
    
    # Create an agent with these tools
    agent = Agent(tools=tools)`}</pre>
                )}
                
                {agentData.mcp?.transportType === 'sse' && agentData.mcp?.url && (
                  <pre>{`from mcp.client.sse import sse_client
from strands import Agent
from strands.tools.mcp import MCPClient

# Connect to an MCP server using SSE transport
sse_mcp_client = MCPClient(lambda: sse_client("${agentData.mcp.url}"))

# Create an agent with MCP tools
with sse_mcp_client:
    # Get the tools from the MCP server
    tools = sse_mcp_client.list_tools_sync()
    
    # Create an agent with these tools
    agent = Agent(tools=tools)`}</pre>
                )}
                
                {(!agentData.mcp?.command || !agentData.mcp?.args) && agentData.mcp?.transportType === 'stdio' && (
                  <div style={{ color: '#BF616A' }}>Please configure command and arguments for STDIO transport</div>
                )}
                
                {!agentData.mcp?.url && (agentData.mcp?.transportType === 'streamable_http' || agentData.mcp?.transportType === 'sse') && (
                  <div style={{ color: '#BF616A' }}>Please configure URL for {agentData.mcp?.transportType} transport</div>
                )}
              </div>
            </div>
          </div>
        )}
      </Card>
    </div>
  );

  // AgentCore tab is disabled for future implementation
  // const renderAgentCoreTab = () => ( ... );

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h2 style={{ color: '#61dafb', fontSize: 28, margin: 0, marginBottom: 8 }}>
          Agent Components (Updated MCP Configuration)
        </h2>
        <p style={{ color: '#D8DEE9', fontSize: 16, margin: 0, opacity: 0.8 }}>
          Configure MCP clients and advanced agent components.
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
          <button
            disabled
                        style={{
              padding: '12px 24px',
              background: 'transparent',
              color: '#4C566A',
              border: 'none',
              cursor: 'not-allowed',
              fontSize: 14,
              fontWeight: 600,
              borderBottom: '2px solid transparent',
              opacity: 0.5
            }}
            title="AgentCore Components are disabled - Coming Soon"
          >
            🚀 AgentCore Components (DISABLED - Coming Soon)
          </button>
        </div>
      </div>

      {/* Tab Content - Only MCP is accessible */}
      {renderMCPTab()}
    </div>
  );
};

export default ComponentsStep; 
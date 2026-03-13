# MCP Code Generation Consistency Issue

## Problem Statement

The MCP client setup code is present in the **Debug View** but missing from the **Downloaded Code**.

### Debug View (Correct):
```python
# tools/tools.py
from strands import tool

# MCP Client Setup
from mcp import StdioServerParameters, stdio_client
from strands.tools.mcp import MCPClient
from utils.mcp_utils import get_all_mcp_tools_from_mcp_client, tool_search
from utils.auth_utils import get_gateway_bearer_token

mcp_client_1 = MCPClient(lambda: stdio_client(
    StdioServerParameters(
        command="uvx", 
        args=["awslabs.aws-documentation-mcp-server@latest"]
    )
))

# MCP Tools Setup
mcp_clients = [mcp_client_1]
mcp_client_meta = [{"transport": "stdio"}]

def get_mcp_tools():
    all_mcp_tools = []
    for client in mcp_clients:
        try:
            with client as stdio_mcp_client:
                tools = stdio_mcp_client.list_tools_sync()
                all_mcp_tools.extend(tools)
        except Exception as e:
            print(f"Warning: Could not connect to MCP client: {e}")
    return all_mcp_tools

mcp_tools = get_mcp_tools()

# Custom Tools
@tool
def my_tool(param1: str, param2: int) -> str:
    ...
```

### Downloaded Code (Missing MCP):
```python
# tools/tools.py
from strands import tool

# Custom Tools  # ❌ MCP setup missing!
@tool
def my_tool(param1: str, param2: int) -> str:
    ...
```

## Root Cause Analysis

### Code Generation Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Debug View)                     │
│  Uses: frontend/src/utils/projectGenerator.js               │
│  ✅ Correctly includes MCP setup                            │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  Backend (Download Code)                     │
│  Uses: backend/src/codegen/templates/tools_template.py      │
│  ✅ Template has MCP setup code                             │
│  ❌ But MCP config not reaching the template                │
└─────────────────────────────────────────────────────────────┘
```

### Issue Location

The problem is in how the workflow data flows to the backend code generator:

1. **Frontend saves workflow** → Includes `agent_builder_state` with MCP config
2. **Backend retrieves workflow** → Gets `agent_builder_state` from DynamoDB/S3
3. **Backend normalizes workflow** → `_normalize_workflow_for_generation()` in `agent_service.py`
4. **Backend generates code** → `AgentConfig.from_dict()` parses the configuration
5. **Template generates files** → `generate_tools_file()` checks `config.mcp.enabled`

**The MCP configuration is likely being lost or not properly nested during one of these steps.**

## Verification Steps

### 1. Check if MCP config is in agent_builder_state

```python
# In backend/src/services/agent_service.py
def download_workflow_code(self, user_id: str, workflow_id: str):
    workflow = self.dynamodb.get_workflow(user_id, workflow_id)
    builder_state = workflow.get('agent_builder_state', {})
    
    # Add debug logging
    print(f"🔍 Builder state MCP config: {builder_state.get('mcp')}")
    
    # Check if MCP is present
    if 'mcp' in builder_state:
        print(f"✅ MCP config found: enabled={builder_state['mcp'].get('enabled')}")
        print(f"   Clients: {len(builder_state['mcp'].get('clients', []))}")
    else:
        print(f"❌ MCP config NOT found in builder_state")
```

### 2. Check if AgentConfig.from_dict() parses MCP correctly

```python
# In backend/src/codegen/config/schema.py
@classmethod
def from_dict(cls, data: Dict[str, Any]) -> 'AgentConfig':
    # ...
    mcp_data = data.get('mcp', {})
    print(f"🔍 Parsing MCP data: {mcp_data}")
    
    mcp = MCPConfig(
        enabled=mcp_data.get('enabled', False),
        clients=mcp_clients
    )
    print(f"✅ MCP Config created: enabled={mcp.enabled}, clients={len(mcp.clients)}")
    # ...
```

### 3. Check if template receives MCP config

```python
# In backend/src/codegen/templates/tools_template.py
def _generate_mcp_setup(config: AgentConfig) -> tuple:
    print(f"🔍 Generating MCP setup: enabled={config.mcp.enabled}")
    print(f"   Clients: {len(config.mcp.clients)}")
    
    if not config.mcp.enabled or not config.mcp.clients:
        print(f"❌ MCP not enabled or no clients")
        return "", ""
    
    enabled_clients = [c for c in config.mcp.clients if c.enabled]
    print(f"✅ Enabled MCP clients: {len(enabled_clients)}")
    # ...
```

## Solution

### Option 1: Ensure MCP Config is Saved Properly (Frontend)

Update `AgentBuilder.js` to ensure MCP configuration is included in `agent_builder_state`:

```javascript
// frontend/src/components/AgentBuilder/AgentBuilder.js
const saveWorkflow = async () => {
  const agentBuilderState = {
    ...agentData,
    // Ensure MCP config is explicitly included
    mcp: agentData.mcp || { enabled: false, clients: [] }
  };
  
  const workflowUpdate = {
    configuration: updatedConfig,
    agent_builder_state: agentBuilderState  // ✅ Include full state
  };
  
  await workflowService.updateWorkflow(workflowId, workflowUpdate);
};
```

### Option 2: Ensure Backend Normalizes MCP Config Properly

Update `_normalize_workflow_for_generation` to preserve MCP configuration:

```python
# backend/src/services/agent_service.py
def _normalize_workflow_for_generation(self, workflow_record: Dict[str, Any]) -> Dict[str, Any]:
    builder_state = workflow_record.get('agent_builder_state')
    
    if builder_state and isinstance(builder_state, dict):
        # Ensure MCP config is preserved
        if 'mcp' not in builder_state:
            # Try to get from configuration
            config = workflow_record.get('configuration', {})
            if 'mcp' in config:
                builder_state['mcp'] = config['mcp']
        
        normalized = {
            'id': workflow_record.get('workflow_id'),
            'name': workflow_record.get('name'),
            'description': workflow_record.get('description'),
            'configuration': {
                'flowType': 'single-agent',
                'agents': [{
                    'id': agent_id,
                    'name': agent_name,
                    'description': agent_description,
                    'configuration': builder_state  # ✅ Includes MCP
                }]
            }
        }
        return normalized
```

### Option 3: Debug and Fix AgentConfig.from_dict()

Ensure `AgentConfig.from_dict()` correctly handles nested MCP configuration:

```python
# backend/src/codegen/config/schema.py
@classmethod
def from_dict(cls, data: Dict[str, Any]) -> 'AgentConfig':
    # Handle nested configuration (from workflows)
    if 'configuration' in data and isinstance(data['configuration'], dict):
        # MCP might be in nested configuration
        if 'mcp' not in data and 'mcp' in data['configuration']:
            data['mcp'] = data['configuration']['mcp']
    
    # Parse MCP configuration
    mcp_data = data.get('mcp', {})
    if not isinstance(mcp_data, dict):
        mcp_data = {}
    
    mcp_clients = []
    for client in mcp_data.get('clients', []):
        if isinstance(client, dict) and client.get('enabled', False):
            mcp_clients.append(MCPClient(
                name=client.get('name', ''),
                transport_type=client.get('transportType', 'stdio'),
                # ... other fields
            ))
    
    mcp = MCPConfig(
        enabled=mcp_data.get('enabled', False),
        clients=mcp_clients
    )
    
    return cls(
        # ... other fields
        mcp=mcp
    )
```

## Testing

### Test Case 1: Create Agent with MCP

1. Open Agent Builder
2. Configure MCP client (e.g., AWS Documentation MCP)
3. Save the agent
4. Click "Download Code"
5. **Expected**: `tools/tools.py` should contain MCP client setup
6. **Expected**: `main.py` should import MCP clients and initialize them

### Test Case 2: Debug View vs Downloaded Code

1. Create agent with MCP enabled
2. View code in Debug tab
3. Download the code
4. **Expected**: Both should have identical MCP setup in `tools/tools.py` and `main.py`

### Test Case 3: Multiple MCP Clients

1. Configure 2 MCP clients
2. Download code
3. **Expected**: Both clients should be in `tools/tools.py`
4. **Expected**: `main.py` should initialize both clients

## Files to Check/Modify

### Frontend
- ✅ `frontend/src/utils/projectGenerator.js` - Generates debug code (works correctly)
- ⚠️ `frontend/src/components/AgentBuilder/AgentBuilder.js` - Saves agent_builder_state

### Backend
- ✅ `backend/src/codegen/templates/tools_template.py` - Template has MCP code
- ✅ `backend/src/codegen/utils/file_generators.py` - Generates main.py with MCP
- ⚠️ `backend/src/services/agent_service.py` - Normalizes workflow for generation
- ⚠️ `backend/src/codegen/config/schema.py` - Parses MCP configuration

## Recommended Fix

**Add comprehensive logging first to identify where MCP config is lost:**

```python
# backend/src/services/agent_service.py
def download_workflow_code(self, user_id: str, workflow_id: str):
    print(f"\n{'='*60}")
    print(f"🔍 DOWNLOAD CODE DEBUG - Workflow ID: {workflow_id}")
    print(f"{'='*60}")
    
    # 1. Get workflow from DB
    workflow = self.dynamodb.get_workflow(user_id, workflow_id)
    print(f"\n1️⃣ Workflow from DB:")
    print(f"   - Has agent_builder_state: {'agent_builder_state' in workflow}")
    print(f"   - Has configuration: {'configuration' in workflow}")
    
    # 2. Check agent_builder_state
    builder_state = workflow.get('agent_builder_state', {})
    print(f"\n2️⃣ Agent Builder State:")
    print(f"   - Has MCP: {'mcp' in builder_state}")
    if 'mcp' in builder_state:
        mcp = builder_state['mcp']
        print(f"   - MCP enabled: {mcp.get('enabled')}")
        print(f"   - MCP clients: {len(mcp.get('clients', []))}")
        for i, client in enumerate(mcp.get('clients', [])):
            print(f"     Client {i}: {client.get('name')} (enabled={client.get('enabled')})")
    
    # 3. Normalize workflow
    normalized = self._normalize_workflow_for_generation(workflow)
    print(f"\n3️⃣ Normalized Workflow:")
    print(f"   - Has configuration: {'configuration' in normalized}")
    if 'configuration' in normalized:
        config = normalized['configuration']
        print(f"   - Has agents: {'agents' in config}")
        if 'agents' in config and len(config['agents']) > 0:
            agent = config['agents'][0]
            print(f"   - Agent has configuration: {'configuration' in agent}")
            if 'configuration' in agent:
                agent_config = agent['configuration']
                print(f"   - Agent config has MCP: {'mcp' in agent_config}")
                if 'mcp' in agent_config:
                    mcp = agent_config['mcp']
                    print(f"     MCP enabled: {mcp.get('enabled')}")
                    print(f"     MCP clients: {len(mcp.get('clients', []))}")
    
    # 4. Generate code
    result = self.code_generator.generate_workflow_code(normalized)
    print(f"\n4️⃣ Generated Code:")
    if 'tools/tools.py' in result['files']:
        tools_content = result['files']['tools/tools.py']
        has_mcp_setup = 'MCP Client Setup' in tools_content
        print(f"   - tools.py has MCP setup: {has_mcp_setup}")
        if has_mcp_setup:
            print(f"   ✅ MCP setup present in generated code")
        else:
            print(f"   ❌ MCP setup MISSING from generated code")
    
    print(f"\n{'='*60}\n")
    
    return result
```

Once you identify where the MCP config is lost, apply the appropriate fix from Options 1-3 above.

## Summary

The MCP code generation templates are correct in both frontend and backend. The issue is likely in the **data flow** between the frontend save and backend generation. The MCP configuration needs to be:

1. ✅ Saved in `agent_builder_state` (frontend)
2. ✅ Retrieved from DynamoDB/S3 (backend)
3. ⚠️ Preserved during normalization (backend)
4. ✅ Parsed correctly by `AgentConfig.from_dict()` (backend)
5. ✅ Used by templates to generate code (backend)

**Action Item**: Add the debug logging above to identify exactly where the MCP configuration is being lost, then apply the appropriate fix.


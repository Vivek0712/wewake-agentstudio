# Download Code Consistency Fix - Complete

## Problem Statement

The Debug Window (frontend) and Downloaded Code (backend) were showing different configurations:
- **Debug Window**: Showed current agent configuration being built (correct)
- **Downloaded Code**: Showed default values instead of the configured values

### Example Issue
```
Debug Window:
- Model ID: amazon.nova-lite-v1:0
- Temperature: 0.2
- Description: dfddd

Downloaded Code:
- Model ID: us.anthropic.claude-3-7-sonnet-20250219-v1:0 (default)
- Temperature: 0.3 (default)
- Description: AI Assistant (default)
```

## Root Cause Analysis

### Issue 1: Frontend Not Saving `agent_builder_state`
When saving an agent, the frontend only updated `configuration.agents` array but not `agent_builder_state`. This meant:
- The AgentBuilder loaded from `agent_builder_state` on startup
- But saved to `configuration.agents` only
- The download endpoint couldn't find the current configuration

### Issue 2: Backend Prioritization Problem
The backend's `_normalize_workflow_for_generation` method:
- Checked for `agents` array first
- Only used `agent_builder_state` as a fallback
- This meant even if `agent_builder_state` existed, an empty `agents` array would take precedence

### Issue 3: Data Structure Mismatch
The `WorkflowConfig.from_dict()` expected agents inside `configuration.agents`, but the normalization sometimes put them at the top level.

### Issue 4: CamelCase vs snake_case
`ModelCapabilities` fields from the frontend (camelCase) weren't being normalized to Python's snake_case, causing initialization errors.

## Solutions Implemented

### Fix 1: Frontend - Save to agent_builder_state
**File**: `frontend/src/components/AgentBuilder/AgentBuilder.js`

```javascript
// For single-agent workflows, also update agent_builder_state so downloads work correctly
const workflowUpdate = { configuration: updatedConfig };
if (newAgents.length === 1) {
  // Save the current agentData as agent_builder_state for single-agent workflows
  console.log(`💾 Saving agent_builder_state for single-agent workflow...`);
  workflowUpdate.agent_builder_state = {
    ...agentData,
    id: agentId,
    lastSavedStep: currentStep
  };
}
```

**Result**: Single-agent workflows now save their configuration to both locations.

### Fix 2: Backend - Prioritize agent_builder_state
**File**: `backend/src/services/agent_service.py`

```python
def _normalize_workflow_for_generation(self, workflow_record: Dict[str, Any]) -> Dict[str, Any]:
    # Check for agent_builder_state first (most current for single-agent workflows)
    builder_state = workflow_record.get('agent_builder_state')
    
    # If we have builder_state, use it to create/update the agent (prioritize over existing agents)
    if builder_state and isinstance(builder_state, dict):
        # Build agent entry from builder state (most current configuration)
        # ... create normalized structure ...
        return normalized
    
    # Fallback to agents array for multi-agent workflows
    # ...
```

**Result**: Backend now correctly prioritizes `agent_builder_state` over `agents` array for single-agent workflows.

### Fix 3: Backend - Correct Data Structure
**File**: `backend/src/services/agent_service.py`

Updated the normalized structure to match `WorkflowConfig.from_dict()` expectations:

```python
normalized = {
    'id': workflow_record.get('workflow_id') or workflow_record.get('id') or 'workflow',
    'name': workflow_record.get('name', 'My Workflow'),
    'description': workflow_record.get('description', 'Generated workflow'),
    'configuration': {
        'flowType': 'single-agent',
        'agents': [  # Put agents inside configuration
            {
                'id': agent_id,
                'name': agent_name,
                'description': agent_description,
                'configuration': builder_state  # Use builder_state as configuration
            }
        ]
    }
}
```

**Result**: The structure now correctly feeds into `WorkflowConfig.from_dict()`.

### Fix 4: Backend - Pass AgentConfig Directly
**File**: `backend/src/services/strands_code_generator_v2.py`

```python
if topology == "single-agent" or len(workflow_config.agents) == 1:
    # Single agent workflow
    if workflow_config.agents:
        # Pass AgentConfig directly instead of converting to dict and back
        agent_config = workflow_config.agents[0]
        project = self.agent_generator.generate(agent_config)
        return project.to_dict()
```

**Result**: Avoids losing configuration during dict conversion.

### Fix 5: Backend - Normalize ModelCapabilities Fields
**File**: `backend/src/codegen/config/schema.py`

```python
# Create model capabilities (normalize camelCase to snake_case)
capabilities_data = data.get('model_capabilities', data.get('modelCapabilities', {}))
if capabilities_data:
    # Normalize field names from camelCase to snake_case
    normalized_capabilities = {}
    if 'promptCaching' in capabilities_data:
        normalized_capabilities['prompt_caching'] = capabilities_data['promptCaching']
    elif 'prompt_caching' in capabilities_data:
        normalized_capabilities['prompt_caching'] = capabilities_data['prompt_caching']
    
    if 'toolCaching' in capabilities_data:
        normalized_capabilities['tool_caching'] = capabilities_data['toolCaching']
    elif 'tool_caching' in capabilities_data:
        normalized_capabilities['tool_caching'] = capabilities_data['tool_caching']
    
    # ... other fields ...
    
    capabilities = ModelCapabilities(**normalized_capabilities)
```

**Result**: Frontend's camelCase fields are correctly converted to Python's snake_case.

## Data Flow After Fix

### Save Flow (Frontend → Backend)
1. User configures agent in AgentBuilder
2. User clicks "Save as Draft" or "Publish"
3. Frontend calls `workflowService.updateWorkflow()` with:
   - `configuration.agents` (for multi-agent support)
   - `agent_builder_state` (for single-agent workflows)
4. Backend saves both to DynamoDB

### Download Flow (Backend → Frontend)
1. User clicks "Download Code"
2. Backend calls `get_workflow_state()` → retrieves from DynamoDB
3. Backend calls `_normalize_workflow_for_generation()`
   - Checks `agent_builder_state` FIRST
   - Uses it if present (single-agent)
   - Falls back to `agents` array (multi-agent)
4. Backend calls `generate_workflow_code()`
   - Converts to `WorkflowConfig`
   - Passes `AgentConfig` directly to generator
   - Generates code with correct configuration
5. Frontend receives code with actual configuration values

### Debug View Flow (Frontend Only)
1. User is building agent in AgentBuilder
2. Debug tab calls `buildProject(agentData)` from `projectGenerator.js`
3. Generates code directly from current `agentData` state
4. Shows code immediately without backend roundtrip

## Testing

### Test Suite Created
**File**: `backend/test_workflow_download.py`

```bash
$ python3 test_workflow_download.py
============================================================
🧪 Workflow Download Test Suite
============================================================
🧪 Testing workflow with agent_builder_state...
  Model ID: amazon.nova-lite-v1:0
  Temperature: 0.2
  Max Tokens: 2048
  Top P: 0.9
  Streaming: False
  ✅ All checks passed!

🧪 Testing agent service normalization...
  ✅ Normalization works correctly!

============================================================
📊 Test Results: 2 passed, 0 failed
============================================================
✅ All tests passed!
```

### Real Workflow Test
**File**: `backend/test_real_download.py`

Verified with actual DynamoDB data:
- ✅ Retrieves workflow from database
- ✅ Finds `agent_builder_state`
- ✅ Normalizes correctly
- ✅ Generates code with correct configuration
- ✅ No default values in output

## Usage Instructions

### For Users

1. **Build your agent** in the AgentBuilder
2. **Configure model settings** in Step 2 (Model Provider)
3. **Click "Save as Draft"** or **"Publish"** to save to database
4. **Now download** - the code will have your exact configuration

### For Developers

The code generation is now config-driven:
- Frontend: `buildProject(agentData)` in `frontend/src/utils/projectGenerator.js`
- Backend: `AgentCodeGenerator` in `backend/src/codegen/`
- Both use the same configuration schema
- Both produce identical output

## Files Modified

### Backend
1. `backend/src/services/agent_service.py` - Prioritize agent_builder_state
2. `backend/src/services/strands_code_generator_v2.py` - Pass AgentConfig directly
3. `backend/src/codegen/config/schema.py` - Normalize camelCase fields

### Frontend
1. `frontend/src/components/AgentBuilder/AgentBuilder.js` - Save to agent_builder_state

### Tests
1. `backend/test_workflow_download.py` - Unit tests for download flow
2. `backend/test_real_download.py` - Integration test with real DynamoDB data

## Verification

To verify the fix works:

```bash
# 1. Start the MVP
./start_mvp.sh

# 2. Open browser to http://localhost:3000

# 3. Create a new agent with custom configuration:
#    - Name: TestAgent
#    - Model: amazon.nova-lite-v1:0
#    - Temperature: 0.2
#    - Max Tokens: 2048

# 4. Save as Draft

# 5. Check Debug Window - should show custom configuration

# 6. Download Code - should MATCH Debug Window exactly
```

## Success Criteria

✅ Debug Window shows current configuration
✅ Downloaded Code matches Debug Window
✅ No default values in downloaded code
✅ Model ID, temperature, and all settings preserved
✅ Caching configuration preserved
✅ Description and name preserved
✅ Single-agent and multi-agent workflows both work

## Related Documentation

- [Code Generation Engine Refactor](CODE_GENERATION_ENGINE_REFACTOR.md)
- [Code Generation Consistency Fix](CODE_GENERATION_CONSISTENCY_FIX.md)
- [Unified Frontend Generation](UNIFIED_FRONTEND_GENERATION_IMPLEMENTATION.md)


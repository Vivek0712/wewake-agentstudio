# Download Code Consistency - FINAL FIX

## Problem Summary

Users were seeing **different code** between:
1. **Debug Window** (View Code): Shows current configuration (correct)
2. **Downloaded Code**: Shows default values instead of actual configuration (wrong)

Example:
- Debug Window: `MODEL_TEMPERATURE = 0.1` (correct)
- Downloaded Code: `MODEL_TEMPERATURE = 0.3` (default - wrong!)

## Root Causes Identified

### 1. Backend: Wrong Data Source Priority
**File**: `backend/src/services/agent_service.py`

The backend was checking `agents` array before `agent_builder_state`, but `agent_builder_state` contains the most current configuration for single-agent workflows.

**Fix**: Prioritize `agent_builder_state` over `agents` array.

### 2. Frontend: Not Saving to agent_builder_state  
**File**: `frontend/src/components/AgentBuilder/AgentBuilder.js`

When saving, the frontend only updated `configuration.agents` but NOT `agent_builder_state`.

**Fix**: Save to BOTH locations for single-agent workflows.

### 3. Frontend: Using Client-Side Generation for Downloads
**Files**:
- `frontend/src/components/workflows/WorkflowDetailsModal.js`
- `frontend/src/components/Library/LibraryDetailsModal.js`
- `frontend/src/components/Marketplace/MarketplaceDetailsModal.js`

For single-agent workflows, downloads were using `buildProject(workflow)` which generates code from the UI's in-memory `workflow` object instead of fetching from the database.

**THE KEY ISSUE**: The in-memory workflow object could be stale or incomplete!

**Fix**: Use backend API (`/agents/workflows/{id}/export`) for ALL downloads (both single and multi-agent).

### 4. Backend: Data Structure Mismatch
**File**: `backend/src/services/agent_service.py`

The normalized structure didn't match what `WorkflowConfig.from_dict()` expected.

**Fix**: Put agents inside `configuration.agents` for proper parsing.

### 5. Backend: CamelCase vs snake_case
**File**: `backend/src/codegen/config/schema.py`

Frontend sends `promptCaching`, but Python expects `prompt_caching`.

**Fix**: Normalize camelCase to snake_case when parsing.

## All Fixes Applied

### Backend Changes

1. **`backend/src/services/agent_service.py`**
   - Modified `_normalize_workflow_for_generation()` to prioritize `agent_builder_state`
   - For single-agent workflows, check `agent_builder_state` FIRST
   - Only fall back to `agents` array if `agent_builder_state` is empty
   - Put agents inside `configuration.agents` for proper structure

2. **`backend/src/codegen/config/schema.py`**
   - Added camelCase to snake_case normalization in `AgentConfig.from_dict()`
   - Handles `promptCaching` → `prompt_caching`
   - Handles `toolCaching` → `tool_caching`

3. **`backend/src/services/strands_code_generator_v2.py`**
   - Pass `AgentConfig` objects directly instead of converting to dict and back
   - Prevents loss of configuration during conversion

### Frontend Changes

4. **`frontend/src/components/AgentBuilder/AgentBuilder.js`**
   - When saving a single-agent workflow, now saves to `agent_builder_state`
   - Code:
     ```javascript
     if (newAgents.length === 1) {
       workflowUpdate.agent_builder_state = {
         ...agentData,
         id: agentId,
         lastSavedStep: currentStep
       };
     }
     ```

5. **`frontend/src/components/workflows/WorkflowDetailsModal.js`**
   - **CRITICAL FIX**: Removed client-side `buildProject()` for downloads
   - Now ALL workflows (single and multi-agent) use backend API
   - Ensures downloads always use the latest database state

6. **`frontend/src/components/Library/LibraryDetailsModal.js`**
   - Same fix: All downloads now use backend API
   - Removed client-side generation logic

7. **`frontend/src/components/Marketplace/MarketplaceDetailsModal.js`**
   - Same fix: All downloads now use backend API
   - Removed client-side generation and custom README logic

## Data Flow (After Fix)

### Save Flow
```
User configures agent → Clicks "Save as Draft" → Frontend saves to:
1. configuration.agents (for multi-agent support)
2. agent_builder_state (for single-agent - NEW!)
→ Both saved to DynamoDB
```

### Download Flow
```
User clicks "Download Code" → Frontend calls backend API:
/agents/workflows/{id}/export

Backend:
1. Fetches workflow from DynamoDB
2. Checks agent_builder_state FIRST (most current)
3. Falls back to configuration.agents (for multi-agent)
4. Generates code using AgentCodeGenerator
5. Returns ZIP file

Frontend:
- Receives ZIP from backend
- Downloads to user's computer
```

### Debug Window Flow
```
User clicks "View Code" → Frontend calls buildProject(agentData)
- Uses current UI state (in memory)
- Shows code immediately
```

## Verification

### Test Results
All automated tests pass:
```bash
$ python3 test_workflow_download.py
✅ All checks passed!

$ python3 test_specific_download.py
✅ ALL CORRECT: Generated code uses actual configuration
```

### Manual Test
1. Create new agent "hhhiikkk" with:
   - Model ID: amazon.nova-lite-v1:0
   - Temperature: 0.1
   - Max Tokens: 2048

2. Save as Draft

3. Click "Download Code"

4. Check downloaded file:
   ```python
   MODEL_ID = "amazon.nova-lite-v1:0"  ✅
   MODEL_TEMPERATURE = 0.1  ✅
   MODEL_MAX_TOKENS = 2048  ✅
   ```

## For Users

### If You Still See Defaults

1. **Hard Refresh Browser**: Press `Cmd+Shift+R` (Mac) or `Ctrl+Shift+R` (Windows)

2. **For NEW agents**: Just save and download - should work immediately

3. **For OLD agents** (saved before this fix):
   - Open the agent in Agent Builder
   - Click "Save as Draft" (even without changes)
   - Now download - it will have correct values

### Why Old Agents Need Re-Saving

Old agents have empty `agent_builder_state` because they were saved with the old code. Re-saving populates this field with the new code.

## Files Modified

### Backend (7 files)
1. `backend/src/services/agent_service.py` - Prioritize agent_builder_state
2. `backend/src/services/strands_code_generator_v2.py` - Pass AgentConfig directly
3. `backend/src/codegen/config/schema.py` - Normalize camelCase fields
4. `backend/src/api/routes/agent_routes.py` - Added logging
5. `backend/test_workflow_download.py` - New test suite
6. `backend/test_specific_download.py` - Specific workflow test
7. `backend/check_saved_agent.py` - Database inspection tool

### Frontend (4 files)
1. `frontend/src/components/AgentBuilder/AgentBuilder.js` - Save to agent_builder_state
2. `frontend/src/components/workflows/WorkflowDetailsModal.js` - Use backend API for all downloads
3. `frontend/src/components/Library/LibraryDetailsModal.js` - Use backend API for all downloads
4. `frontend/src/components/Marketplace/MarketplaceDetailsModal.js` - Use backend API for all downloads

## Success Criteria

✅ Debug Window shows current configuration  
✅ Downloaded Code matches Debug Window exactly  
✅ No default values in downloaded code  
✅ All model settings preserved (ID, temperature, maxTokens, topP, streaming, region)  
✅ Caching configuration preserved  
✅ Description and name preserved  
✅ Works for both single-agent and multi-agent workflows  
✅ Works from Workflows, Library, and Marketplace pages  

## Next Steps for User

1. **Refresh browser**: `Cmd+Shift+R` or `Ctrl+Shift+R`
2. **Download again**: Click "Download Code" on your agent
3. **Verify**: Check that downloaded code matches Debug Window

The fix is complete and tested! 🎉


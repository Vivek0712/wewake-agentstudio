# Workflow Fetch Debugging Guide

## Problem
Workflows are being created successfully (201 response) but "No workflows found" message is displayed in the dashboard.

## Debug Logging Added

### 1. WorkflowService Logging
**File**: `frontend/src/services/workflowService.js`

Added console logs to track:
- Parameters being sent to API
- Response received from API
- Errors during fetch

```javascript
console.log('[WorkflowService] Fetching workflows with params:', params);
console.log('[WorkflowService] Workflows response:', response);
console.error('[WorkflowService] Error fetching workflows:', error);
```

### 2. WorkflowAPI Logging
**File**: `frontend/src/services/api/workflowApi.js`

Added console logs to track:
- Constructed URL with user_id
- Success responses from backend
- Error responses from backend

```javascript
console.log('[WorkflowAPI] GET request URL:', url);
console.log('[WorkflowAPI] Success response:', data);
console.error('[WorkflowAPI] Error response:', response.status, errorMessage);
```

## Testing Steps

### Step 1: Open Browser DevTools
1. Open your browser
2. Press F12 to open DevTools
3. Go to the **Console** tab
4. Clear the console (click the 🚫 icon)

### Step 2: Navigate to Workflows Page
1. Click on "Workflows" in the navigation
2. Watch the console for these log messages:

**Expected logs**:
```
[WorkflowService] Fetching workflows with params: 
[WorkflowAPI] GET request URL: http://localhost:5001/api/workflows?user_id=<your-user-id>
[WorkflowAPI] Success response: { success: true, workflows: [...], count: X }
[WorkflowService] Workflows response: { success: true, workflows: [...], count: X }
```

**If you see errors**:
```
No user_id found in localStorage
// OR
[WorkflowAPI] Error response: 404 Not Found
// OR
[WorkflowService] Error fetching workflows: <error message>
```

### Step 3: Check Network Tab
1. Go to the **Network** tab in DevTools
2. Filter by "workflows"
3. Look for the GET request to `/api/workflows`
4. Click on it to see:
   - **Request URL**: Should include `?user_id=...`
   - **Status**: Should be 200 OK
   - **Response**: Should show your workflows

### Step 4: Test Backend Directly
Run this in your terminal to test the backend API:

```bash
# First, get your user_id from the browser console
# Run this in browser console:
# console.log(JSON.parse(localStorage.getItem('wewake_user_info')).user_id)

# Then test the API (replace USER_ID with your actual user_id)
USER_ID="your-user-id-here"
curl "http://localhost:5001/api/workflows?user_id=$USER_ID"
```

**Expected response**:
```json
{
  "success": true,
  "workflows": [
    {
      "workflow_id": "...",
      "user_id": "...",
      "name": "My Workflow",
      "type": "multi_agent",
      "status": "private",
      "configuration": { ... }
    }
  ],
  "count": 1
}
```

## Common Issues & Fixes

### Issue 1: "No user_id found in localStorage"
**Cause**: User info not stored
**Fix**:
```javascript
// Run in browser console
localStorage.clear();
location.reload();
// Then complete the user info modal again
```

### Issue 2: Empty workflows array
**Possible causes**:
1. **Wrong user_id**: Workflows were created with a different user_id
2. **Workflows not saved**: Backend didn't save the workflows
3. **Database issue**: DynamoDB table is empty

**Debug**:
```javascript
// Check user_id in localStorage
const userInfo = JSON.parse(localStorage.getItem('wewake_user_info'));
console.log('Current user_id:', userInfo.user_id);

// Check if workflows were created
// Look in browser console for workflow creation logs
```

### Issue 3: 404 Not Found
**Cause**: API endpoint not found or CORS blocking request
**Fix**:
1. Verify backend is running on port 5001
2. Check that `REACT_APP_API_URL=http://localhost:5001` in `frontend/.env`
3. Ensure no double `/api/api/` in URLs

### Issue 4: CORS Error
**Cause**: Preflight OPTIONS request failing
**Fix**: Already implemented in `backend/app.py` with global OPTIONS handler

### Issue 5: Workflows showing 0 count
**Cause**: Type or status filter is hiding workflows
**Fix**:
1. Check that type filter is set to "All"
2. Check that status filter is set to "All"
3. Verify workflow.type matches filter

## Debugging Workflow Data Structure

### Check Workflow Object in Console
```javascript
// Run this in browser console after workflows load
// (assuming you're on the workflows page)
console.log('All workflows:', workflows);

// Check first workflow structure
console.log('First workflow:', workflows[0]);

// Check agents in first workflow
console.log('Agents:', workflows[0]?.configuration?.agents);
```

### Expected Workflow Structure
```javascript
{
  workflow_id: "uuid-here",
  user_id: "uuid-here",
  name: "My Workflow",
  description: "Description",
  type: "multi_agent", // or "single_agent"
  status: "private", // or "published", "archived"
  configuration: {
    flowType: "agent-as-tools",
    topology: "agent-as-tools",
    agents: [
      {
        name: "Agent 1",
        description: "Agent description",
        role: "orchestrator",
        model: "anthropic.claude-3-5-sonnet-20241022-v2:0",
        instructions: "...",
        tools: []
      }
    ],
    connections: [],
    settings: {}
  },
  created_at: "2025-10-25T...",
  updated_at: "2025-10-25T..."
}
```

## Backend Verification

### Check Backend Logs
```bash
tail -50 /Users/vivekrajaps/wewake-agentstudio/wewake-agentstudio/backend.log | grep -A 5 "GET /api/workflows"
```

**Expected logs**:
```
127.0.0.1 - - [...] "GET /api/workflows?user_id=... HTTP/1.1" 200 -
```

### Check DynamoDB Tables
If you have AWS CLI configured:
```bash
# List all workflows
aws dynamodb scan --table-name AgentStudio-Workflows --region us-east-1

# Count workflows
aws dynamodb scan --table-name AgentStudio-Workflows --select COUNT --region us-east-1
```

## Next Steps

1. **Restart frontend** (already done)
2. **Open browser** and go to http://localhost:3000
3. **Open DevTools Console** (F12 → Console tab)
4. **Navigate to Workflows page**
5. **Check console logs** for the debug messages
6. **Report findings**:
   - What URL is being called?
   - What response is received?
   - Are there any errors?
   - What does the Network tab show?

## Quick Test Checklist

- [ ] Frontend running on port 3000
- [ ] Backend running on port 5001
- [ ] User info modal completed
- [ ] user_id in localStorage
- [ ] Console shows workflow fetch logs
- [ ] Network tab shows 200 OK response
- [ ] Response contains workflows array
- [ ] Type filter set to "All"
- [ ] Status filter set to "All"
- [ ] Workflows array displayed in UI

---

**Status**: Debug logging added, frontend restarted
**Next**: Check browser console for debug output
**Date**: October 25, 2025


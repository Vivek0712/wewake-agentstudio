# MVP Complete Debugging Guide

## Current Status

### ✅ What's Working
1. Frontend running on http://localhost:3000
2. Backend running on http://localhost:5001
3. Workflow creation API returns success (201 Created)
4. User identification via localStorage (`user_id`)
5. Agent cards display in workflow dashboard (when agents exist)
6. CORS properly configured
7. Multi-agent workflows now supported (removed MVP restriction)

### ❌ Current Issue
**Workflows are created but not displaying in the dashboard**

- API returns: `{success: true, workflow_id: '...', message: 'Workflow created successfully'}`
- GET request returns: `{success: true, workflows: [], count: 0}`
- Database verification shows: 0 workflows in DynamoDB

## Root Cause Investigation

### Discovery Timeline

1. **Initial Problem**: Multi-agent workflows rejected
   - **Fix**: Removed `single_agent` only restriction in `backend/app.py`
   - Lines 234-238 changed to accept both `single_agent` and `multi_agent`

2. **Second Problem**: Workflows not being saved
   - Found that requests go to `/api/workflows` which routes to `agent_bp` blueprint
   - This calls `agent_service.save_workflow_state()` not `app.py` create_workflow()

3. **Third Problem**: Status mismatch
   - Agent service hardcoded `status: 'draft'`
   - **Fix**: Changed to use provided status or default to `'private'`

4. **Current Investigation**: Data not persisting
   - Logs show: `✅ [AGENT_SERVICE] Workflow saved successfully`
   - But DynamoDB scan shows: 0 workflows
   - **Hypothesis**: `put_item` call is failing silently or writing to wrong table/region

## Debug Logging Added

### Frontend (`frontend/src/`)
1. **workflowApi.js**: Logs all API calls with URLs and responses
2. **workflowService.js**: Logs workflow fetch operations  
3. **WorkflowsDashboard.js**: Logs filter counts and loaded workflows

### Backend (`backend/`)
1. **app.py**: Logs workflow creation/update with details
2. **agent_service.py**: Logs `save_workflow_state` execution
3. **dynamodb_service.py**: Logs `create_workflow` and `list_workflows` operations

## Testing Instructions

### 1. Create a New Workflow
```
1. Open http://localhost:3000
2. Click "Workflows" in navigation
3. Click "Create Workflow"
4. Enter name (e.g., "Test Workflow")
5. Select "Multi-Agent" or "Single-Agent"
6. If multi-agent, select a topology
7. Click "Create"
```

### 2. Check Browser Console
Open DevTools (F12) → Console tab, look for:

```
[WorkflowService] Creating workflow with data: {...}
[WorkflowAPI] POST request URL: http://localhost:5001/api/workflows
[WorkflowAPI] Success response: {workflow_id: '...', success: true}
[WorkflowService] Fetching workflows with params: 
[WorkflowAPI] GET request URL: http://localhost:5001/api/workflows?user_id=...
[WorkflowAPI] Success response: {workflows: [], count: 0}
[WorkflowsDashboard] Loaded workflows: []
```

### 3. Check Backend Logs
```bash
tail -f /Users/vivekrajaps/wewake-agentstudio/wewake-agentstudio/backend.log
```

Look for:
```
[AGENT_SERVICE] save_workflow_state called
   workflow_id: ...
   name: ...
   type: ...
[AGENT_SERVICE] Calling dynamodb.create_workflow...
[DYNAMODB_SERVICE] About to put_item to table: dev-agentic-workflows
   workflow_id: ...
   user_id: ...
✅ [DYNAMODB_SERVICE] put_item completed successfully
✅ [AGENT_SERVICE] Workflow saved successfully
```

Then on GET request:
```
[DYNAMODB_SERVICE] list_workflows called
   user_id: ...
   table: dev-agentic-workflows
   Using primary key query
   Found X workflow(s)
```

### 4. Verify Database Directly
```bash
cd backend
python verify_mvp_data.py
```

Should show:
```
Total workflows: X
User: <user_id>
  Workflows: X
  Workflow 1:
    workflow_id: ...
    name: ...
    type: ...
    status: ...
```

### 5. Check AWS DynamoDB Directly
```bash
# List all items in the table
aws dynamodb scan --table-name dev-agentic-workflows --region us-east-1

# Count items
aws dynamodb scan --table-name dev-agentic-workflows --select COUNT --region us-east-1
```

## Potential Issues & Solutions

### Issue 1: put_item silently failing
**Symptoms**: Logs show "put_item completed" but no data in DB
**Causes**:
- Wrong AWS region
- Wrong table name
- IAM permissions issue
- Boto3 session not configured

**Debug**:
```python
# Add to dynamodb_service.py before put_item:
print(f"Table ARN: {self.table.table_arn}")
print(f"Table status: {self.table.table_status}")
```

### Issue 2: Multiple DynamoDB instances
**Symptoms**: Data goes to different table/region
**Solution**: Check environment variables and boto3 initialization

### Issue 3: Transaction not committed
**Symptoms**: put_item returns but data not persisted
**Solution**: DynamoDB put_item is synchronous and auto-commits

### Issue 4: Table partition key mismatch
**Symptoms**: Query returns empty even though put_item succeeded
**Solution**: Ensure `user_id` in put_item matches query parameter

## Files Modified

### Backend
1. `backend/app.py`
   - Removed single-agent only restriction
   - Added multi-agent support
   - Added comprehensive logging
   - Added status default to 'private'

2. `backend/src/services/agent_service.py`
   - Changed default status from 'draft' to 'private'
   - Added debug logging throughout
   - Use provided status or default to 'private'

3. `backend/src/services/dynamodb_service.py`
   - Added logging to create_workflow
   - Added logging to list_workflows
   - Tracks put_item execution

### Frontend
4. `frontend/src/services/api/workflowApi.js`
   - Added user_id validation
   - Added URL construction logging
   - Added response logging

5. `frontend/src/services/workflowService.js`
   - Added workflow fetch logging

6. `frontend/src/components/workflows/WorkflowsDashboard.js`
   - Added agent count display
   - Added agent name pills (up to 3)
   - Added filter debugging logs
   - Added workflow load logging

7. `frontend/src/components/workflows/WorkflowCreationModal.js`
   - Changed default status to 'private'
   - Open AgentBuilder after topology selection

### New Files
8. `backend/verify_mvp_data.py`
   - Script to verify database contents
   - Shows users, workflows, and data structure

## Database Schema

### Table: `dev-agentic-workflows`
```
Partition Key: user_id (String)
Sort Key: workflow_id (String)

GSI: status-index
  - Partition: user_id
  - Sort: status
```

### Table: `user-leads`
```
Partition Key: user_id (String)

GSI: email-index
  - Partition: email
```

## Next Steps

1. **Create a workflow** and watch both frontend console and backend logs
2. **Copy the exact log output** from backend showing the create and list operations
3. **Run the verify script** to see if data is in DynamoDB
4. **Check AWS Console** DynamoDB → Tables → dev-agentic-workflows → Items

This will tell us exactly where the data is getting lost.

---

**Last Updated**: October 25, 2025
**Status**: Active Debugging
**Services**: Frontend ✅ | Backend ✅ | Database ❓


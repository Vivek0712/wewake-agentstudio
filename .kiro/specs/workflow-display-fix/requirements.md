# Workflow Display Issue - Fix Guide

## Problem
User workflows are created successfully (201 response) but not displayed in the WorkflowsDashboard.

## Root Causes Found

### 1. Type Filtering Issue
**File**: `frontend/src/components/workflows/WorkflowsDashboard.js` (line 448)

The dashboard filters workflows by type:
```javascript
.filter(w => (typeFilter === 'all' || w.type === typeFilter))
```

**Problem**: If `typeFilter` is not 'all', workflows without a matching `type` are hidden.

### 2. User ID Validation
**File**: `frontend/src/services/api/workflowApi.js`

Added validation to ensure user_id exists before making API calls.

## Solutions Applied

### ✅ 1. Added User ID Validation
```javascript
// In workflowApi.js apiCall method
if (!userId) {
  console.error('No user_id found in localStorage');
  throw new Error('User not authenticated. Please refresh the page.');
}
```

### 2. Debugging Steps

**Check Browser Console**:
1. Open DevTools (F12)
2. Go to Console tab
3. Look for errors about user_id or API calls

**Check Network Tab**:
1. Open DevTools (F12)
2. Go to Network tab
3. Filter by "workflows"
4. Check the response - should show your workflows

**Check LocalStorage**:
```javascript
// Run in browser console
const userInfo = JSON.parse(localStorage.getItem('wewake_user_info'));
console.log('User ID:', userInfo?.user_id);
```

**Check Workflow Data**:
```javascript
// Run in browser console after loading workflows page
// This will show what workflows are loaded
console.log('Workflows:', workflows);
```

### 3. Verify Type Filter

**In WorkflowsDashboard**:
- Check if `typeFilter` state is set to 'all' (default)
- If it's set to 'single_agent' or 'multi_agent', only those types will show

## Testing Checklist

- [ ] User info modal completed and user_id stored
- [ ] Workflows API returns data (check Network tab)
- [ ] Type filter is set to "All" or matches workflow type
- [ ] Status filter is set to "All" or matches workflow status
- [ ] No errors in browser console
- [ ] Workflow cards render after creation

## Quick Fix Steps

1. **Clear Everything and Start Fresh**:
   ```javascript
   // Run in browser console
   localStorage.clear();
   location.reload();
   ```

2. **Complete User Info Modal**:
   - Enter name and email
   - Check that user_id is stored

3. **Create a Workflow**:
   - Click "Create Workflow"
   - Fill in details
   - Select type (Single or Multi-Agent)
   - Complete creation

4. **Check Filters**:
   - Ensure "All Types" is selected
   - Ensure "All Status" is selected

5. **Refresh**:
   - Click the refresh button or reload page
   - Workflows should appear

## API Response Format

Workflows should be returned in this format:
```json
{
  "success": true,
  "workflows": [
    {
      "workflow_id": "uuid",
      "user_id": "uuid",
      "name": "My Workflow",
      "description": "Description",
      "type": "single_agent",
      "status": "private",
      "configuration": {
        "flowType": "single-agent",
        "agents": [],
        "connections": [],
        "settings": {}
      },
      "created_at": "2025-10-25T...",
      "updated_at": "2025-10-25T..."
    }
  ],
  "count": 1
}
```

## Common Issues

### Issue 1: "No workflows found"
**Cause**: Workflows exist but are filtered out
**Fix**: Set both filters to "All"

### Issue 2: "User not authenticated"
**Cause**: No user_id in localStorage
**Fix**: Clear localStorage and complete user info modal again

### Issue 3: Workflows created but not showing
**Cause**: Type mismatch or status mismatch
**Fix**: Check that workflow.type matches the filter

### Issue 4: API returns empty array
**Cause**: Wrong user_id or no workflows for that user
**Fix**: Check user_id in localStorage matches the one used to create workflows

## Backend Verification

Test the API directly:
```bash
# Get user_id from localStorage first
USER_ID="your-user-id-here"

# Test workflows endpoint
curl "http://localhost:5001/api/workflows?user_id=$USER_ID"
```

Should return your workflows. If empty, workflows weren't saved or wrong user_id.

## Next Steps

1. Restart frontend to load the updated code
2. Clear browser cache (Ctrl+Shift+R)
3. Complete user info modal
4. Create a test workflow
5. Check that it appears in the dashboard

---

**Status**: Validation added, debugging guide created
**Date**: October 25, 2025


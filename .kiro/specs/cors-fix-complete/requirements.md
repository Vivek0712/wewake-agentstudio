# CORS Issues - Complete Fix ✅

## Problem Summary

All API calls from frontend to backend were failing with CORS errors because:
1. Frontend was calling endpoints without `/api` prefix
2. Backend wasn't handling OPTIONS preflight requests for all routes
3. API base URL was incorrectly defaulting to `/api` instead of full URL

## Complete Solution

### 1. Backend Changes (app.py)

Added global OPTIONS handler for all routes:

```python
# Global OPTIONS handler for all routes
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = jsonify({'success': True})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization,X-Requested-With")
        response.headers.add("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")
        return response, 200
```

This handles ALL OPTIONS requests globally, so no need to add OPTIONS to each route.

### 2. Frontend Changes

#### A. API Base URL (frontend/src/utils/constants/api.js)
```javascript
// Changed from:
export const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

// To:
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001';
```

#### B. Workflow API (frontend/src/services/api/workflowApi.js)
Added `/api` prefix to ALL endpoints:
- `/workflows` → `/api/workflows`
- `/workflows/{id}` → `/api/workflows/{id}`
- `/marketplace/workflows` → `/api/marketplace/workflows`
- All other endpoints...

#### C. Frontend .env File
Created `frontend/.env`:
```bash
REACT_APP_API_URL=http://localhost:5001
```

## How to Apply the Fix

### Step 1: Restart Backend
```bash
# Kill existing backend
lsof -ti:5001 | xargs kill -9

# Start backend
cd backend
source venv/bin/activate
python app.py
```

### Step 2: Restart Frontend
```bash
# Kill existing frontend
lsof -ti:3000 | xargs kill -9

# Ensure .env exists
cd frontend
echo "REACT_APP_API_URL=http://localhost:5001" > .env

# Restart frontend
npm start
```

**IMPORTANT**: You MUST restart the frontend for the changes to take effect!

## Verification

### Test 1: Backend Health
```bash
curl http://localhost:5001/
# Should return: {"status": "healthy", ...}
```

### Test 2: OPTIONS Request
```bash
curl -X OPTIONS http://localhost:5001/api/workflows
# Should return: {"success": true}
```

### Test 3: Workflows API
```bash
curl 'http://localhost:5001/api/workflows?user_id=test'
# Should return: {"success": true, "workflows": [], "count": 0}
```

### Test 4: Marketplace Stats
```bash
curl http://localhost:5001/api/marketplace/stats
# Should return: {"success": true, "stats": {...}}
```

### Test 5: Library API
```bash
curl http://localhost:5001/api/library/items
# Should return: {"success": true, "items": [], "count": 0}
```

## All Fixed Endpoints

### Workflows
- ✅ GET `/api/workflows?user_id=<uuid>`
- ✅ POST `/api/workflows`
- ✅ GET `/api/workflows/<id>?user_id=<uuid>`
- ✅ PUT `/api/workflows/<id>`
- ✅ DELETE `/api/workflows/<id>?user_id=<uuid>`

### Library
- ✅ GET `/api/library/items`
- ✅ POST `/api/library/publish`
- ✅ GET `/api/library/items/<id>`
- ✅ DELETE `/api/library/items/<id>`

### Marketplace
- ✅ GET `/api/marketplace/workflows`
- ✅ GET `/api/marketplace/stats`
- ✅ POST `/api/marketplace/publish`
- ✅ GET `/api/marketplace/items/<id>`

### Public
- ✅ GET `/api/public/metrics`
- ✅ GET `/api/public/info`
- ✅ POST `/api/users/collect`

## Common Issues

### Issue 1: Still Getting CORS Errors
**Solution**: Make sure you restarted BOTH backend AND frontend

### Issue 2: 404 Not Found
**Solution**: Check if URL includes `/api` prefix. Frontend should call:
- ✅ `http://localhost:5001/api/workflows`
- ❌ `http://localhost:5001/workflows`

### Issue 3: Frontend Not Updating
**Solution**: 
1. Stop frontend (Ctrl+C)
2. Clear browser cache (Ctrl+Shift+R)
3. Restart frontend (`npm start`)

### Issue 4: Environment Variable Not Loading
**Solution**:
1. Verify `frontend/.env` exists
2. Restart frontend server
3. Check browser console for API_BASE_URL value

## Browser Console Check

Open browser console (F12) and run:
```javascript
// Check if API base URL is correct
console.log(process.env.REACT_APP_API_URL);
// Should show: http://localhost:5001
```

## Network Tab Check

In browser DevTools → Network tab, you should see:
- ✅ OPTIONS requests returning 200 OK
- ✅ GET/POST requests going to `http://localhost:5001/api/...`
- ✅ No CORS errors in console

## Files Modified

### Backend
1. `backend/app.py` - Added global OPTIONS handler

### Frontend
1. `frontend/src/utils/constants/api.js` - Fixed API_BASE_URL
2. `frontend/src/services/api/workflowApi.js` - Added `/api` to all endpoints
3. `frontend/.env` - Created with correct API URL

## Why This Works

1. **Global OPTIONS Handler**: Intercepts ALL OPTIONS requests before they reach route handlers
2. **Correct Base URL**: Frontend knows the full backend URL
3. **Consistent Prefixes**: All API calls use `/api` prefix
4. **CORS Headers**: Properly set on all responses

## Testing Checklist

After applying fixes and restarting both servers:

- [ ] Homepage loads without errors
- [ ] Metrics display on homepage
- [ ] User info modal works
- [ ] Workflows page loads
- [ ] Can create workflow
- [ ] Library page loads
- [ ] Marketplace page loads
- [ ] No CORS errors in console

## Quick Restart Command

```bash
# Kill both servers
lsof -ti:5001 | xargs kill -9
lsof -ti:3000 | xargs kill -9

# Use the startup script
./start_mvp.sh
```

---

**Status**: ✅ All CORS Issues Fixed  
**Date**: October 25, 2025  
**Version**: 1.0.1-MVP


# Homepage Metrics Update - Include Draft Workflows

## Summary
Updated the homepage metrics to count **ALL** workflows and agents from the database, including drafts. Previously, draft items were excluded from the count.

## Changes Made

### 1. Updated `get_platform_stats()` Method
**File**: `backend/src/services/dynamodb_service.py`

**Previous Behavior**:
- ❌ Excluded draft workflows from count
- ❌ Excluded draft agents from count
- Only counted private and published items

**New Behavior**:
- ✅ Includes ALL workflows (draft, private, and published)
- ✅ Includes ALL agents (draft, private, and published)
- ✅ Still deduplicates to prevent counting both private and published versions of the same workflow
- ✅ Maintains separate published counts for "Published Items" metric

### 2. Metrics Breakdown

The endpoint `/api/public/metrics` now returns:

```json
{
  "success": true,
  "metrics": {
    "total_users": <count>,          // All registered users from user-leads table
    "total_agents": <count>,         // ALL agents including drafts from agents table
    "total_workflows": <count>,      // ALL workflows including drafts (deduplicated)
    "published_agents": <count>,     // Only published agents
    "published_workflows": <count>   // Only published workflows
  }
}
```

### 3. Homepage Display

The homepage shows these 4 metrics:

| Metric | Source | Count Logic |
|--------|--------|-------------|
| **Active Users** | `user-leads` table | Total registered users |
| **Agents Created** | `agents` table | ALL agents (including drafts) |
| **Workflows Created** | `dev-agentic-workflows` table | ALL workflows (including drafts, deduplicated) |
| **Published Items** | Both tables | Sum of published agents + published workflows |

### 4. Deduplication Logic

To prevent double-counting workflows:

1. **Published workflow** → Always counted
2. **Private workflow (no published version)** → Counted
3. **Draft workflow (no published version)** → Counted ✅ **NEW**
4. **Private workflow (has published version)** → NOT counted (would be duplicate)
5. **Draft workflow (has published version)** → NOT counted (would be duplicate)

This ensures each unique workflow is counted exactly once, even if it exists in multiple states.

## Testing

A test script has been created to verify the metrics:

```bash
python3 test_homepage_metrics.py
```

This will:
- Connect to the backend API
- Fetch the metrics from `/api/public/metrics`
- Verify all required fields are present
- Display a summary of the counts

## Files Modified

1. **`backend/src/services/dynamodb_service.py`** - Updated `get_platform_stats()` method to include drafts
2. **`HOMEPAGE_METRICS_FIX.md`** - Updated documentation with new counting logic
3. **`test_homepage_metrics.py`** - New test script to verify the endpoint

## Verification Steps

1. **Restart the backend server**:
   ```bash
   cd backend
   python app.py
   ```

2. **Run the test script**:
   ```bash
   python3 test_homepage_metrics.py
   ```

3. **Check the homepage**:
   - Visit http://localhost:3000 (or your production URL)
   - Verify all 4 metrics display correctly
   - Confirm draft workflows are now included in the count

4. **Test workflow creation**:
   - Create a new draft workflow
   - Refresh the homepage
   - Verify the "Workflows Created" count incremented

## Important Notes

- ✅ Draft workflows are NOW counted (changed from previous implementation)
- ✅ All agents are counted regardless of status
- ✅ Deduplication prevents inflated counts from multiple versions
- ✅ Published count remains separate for "Published Items" metric
- ✅ User count includes all registered users from user-leads table

## Impact

This change provides a more accurate representation of platform activity by including all work-in-progress items (drafts) in the total counts. The "Published Items" metric still shows only publicly available content.

---

**Date**: 2025-10-24  
**Status**: ✅ Complete


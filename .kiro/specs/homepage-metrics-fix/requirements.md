# Homepage Metrics Implementation

## Overview
The homepage displays platform-wide metrics fetched directly from the database, showing the total number of users, agents, workflows, and published items.

## Endpoint
`GET /api/public/metrics` - Public endpoint that returns platform statistics

## Metrics Returned

The `/api/public/metrics` endpoint returns:
```json
{
  "success": true,
  "metrics": {
    "total_users": 0,           // All registered users (from user-leads table)
    "total_agents": 0,           // ALL agents including drafts (from agents table)
    "total_workflows": 0,        // ALL workflows including drafts (deduplicated, from dev-agentic-workflows table)
    "published_agents": 0,       // Only published agents
    "published_workflows": 0     // Only published workflows
  }
}
```

## Data Sources

### 1. Active Users
- **Source**: `user-leads` DynamoDB table
- **Count**: Total registered users using `get_total_users()` method
- **Fetched in**: `backend/app.py` at `/api/public/metrics` endpoint

### 2. Agents Created
- **Source**: `agents` DynamoDB table
- **Count**: ALL agents (including draft, private, and published)
- **Logic**: Simple count of all records in the agents table
- **Fetched in**: `backend/src/services/dynamodb_service.py` in `get_platform_stats()` method

### 3. Workflows Created
- **Source**: `dev-agentic-workflows` DynamoDB table
- **Count**: ALL workflows (including draft, private, and published) with deduplication
- **Deduplication Logic**: 
  - When a workflow has both private and published versions, count only the published version
  - When a workflow is only draft or only private (without published version), count it once
  - Prevents double-counting of the same workflow
- **Fetched in**: `backend/src/services/dynamodb_service.py` in `get_platform_stats()` method

### 4. Published Items
- **Source**: Combined count from `agents` and `dev-agentic-workflows` tables
- **Count**: Sum of published agents + published workflows
- **Logic**: Only counts items where `status == 'published'`
- **Displayed as**: Single metric combining both published agents and workflows

## Frontend Display

The homepage (`frontend/src/pages/HomePage.js`) displays these metrics as:
1. **Active Users**: `total_users`
2. **Agents Created**: `total_agents`
3. **Workflows Created**: `total_workflows`
4. **Published Items**: `published_agents + published_workflows`

## Implementation Details

### Backend Endpoint (`backend/app.py`)
```python
@app.route('/api/public/metrics', methods=['GET'])
def get_public_metrics():
    """Get platform-wide metrics for homepage"""
    stats_result = dynamodb_service.get_platform_stats()
    
    if stats_result['success']:
        platform_stats = stats_result['platform_stats']
        # Override total_users with count from user leads service
        platform_stats['total_users'] = user_leads_service.get_total_users()
        
        return jsonify({
            'success': True,
            'metrics': platform_stats
        })
```

### Database Queries (`backend/src/services/dynamodb_service.py`)

#### Workflows Query
```python
workflows_scan = self.table.scan(
    ProjectionExpression='user_id, workflow_id, #s, is_private_version, published_workflow_id',
    ExpressionAttributeNames={'#s': 'status'}
)
```
- Scans entire workflows table
- Includes draft, private, and published workflows
- Deduplicates to avoid counting both versions of the same workflow

#### Agents Query
```python
agents_scan = self.agents_table.scan(
    ProjectionExpression='user_id, #s', 
    ExpressionAttributeNames={'#s': 'status'}
)
```
- Scans entire agents table
- Includes all agents regardless of status

#### Users Query
```python
response = self.table.scan(Select='COUNT')
return response.get('Count', 0)
```
- Counts all records in user-leads table
- Represents total registered users

## Deduplication Logic

To prevent double-counting workflows:
1. **Published workflows**: Always counted (they're the primary version)
2. **Private workflows without published version**: Counted (they're standalone)
3. **Draft workflows without published version**: Counted (they exist independently)
4. **Private workflows WITH published version**: NOT counted separately (would be duplicate)
5. **Draft workflows WITH published version**: NOT counted separately (would be duplicate)

This ensures each unique workflow is counted exactly once.

## Testing

To verify the metrics:
1. Restart the backend server
2. Visit the homepage
3. Check that all four metrics display correctly
4. Create a new workflow and verify the count increments
5. Publish a workflow and verify it doesn't double-count

## Files Modified

1. `backend/app.py` - `/api/public/metrics` endpoint
2. `backend/src/services/dynamodb_service.py` - `get_platform_stats()` method
3. `backend/src/services/user_leads_service.py` - `get_total_users()` method
4. `frontend/src/pages/HomePage.js` - Metrics display component

## Notes

- Draft workflows ARE counted in the total (changed from previous implementation)
- All agents are counted regardless of status
- Published count is separate and shows only items with `status='published'`
- User count includes all registered users, even those without workflows/agents
- Deduplication prevents inflated counts from multiple versions of the same workflow


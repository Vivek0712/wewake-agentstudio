# Agent-Workflow Relationship Redesign

## Overview
Restructuring the data model to properly represent the relationship between agents and workflows, where agents are independent entities that can be reused across multiple workflows.

## Current State (Problems)

### Issues
1. **Agents are embedded in workflows** - No independent agent entity
2. **No agent reusability** - Same agent config duplicated across workflows
3. **Metrics are workflow-centric** - Don't properly count unique agents
4. **No agent-workflow relationship tracking** - Can't see which workflows use which agents

## New Data Model

### Core Principles
1. **Agents are independent entities** - Exist separately from workflows
2. **Workflows reference agents** - Store agent IDs, not full configurations
3. **Single-agent workflow** - Has exactly 1 agent reference
4. **Multi-agent workflow** - Has 2+ agent references
5. **Agents can exist in multiple workflows** - Many-to-many relationship

### Database Schema

#### Agents Table
**Table Name**: `agents`
**Primary Key**: `id` (HASH), `user_id` (RANGE)

```json
{
  "id": "agent-uuid",
  "user_id": "user-uuid",
  "name": "Customer Support Agent",
  "description": "Handles customer inquiries",
  "status": "draft|private|published",
  "configuration": {
    "modelProvider": "bedrock",
    "modelId": "...",
    "systemPrompt": "...",
    "tools": [...],
    "capabilities": {...}
  },
  "configuration_s3_key": "user-id/agent-id/configuration.json",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "workflow_count": 3,  // Number of workflows using this agent
  "last_used_in_workflow": "workflow-uuid"
}
```

#### Workflows Table
**Table Name**: `dev-agentic-workflows`
**Primary Key**: `user_id` (HASH), `workflow_id` (RANGE)

```json
{
  "user_id": "user-uuid",
  "workflow_id": "workflow-uuid",
  "name": "Customer Service Workflow",
  "description": "Multi-agent customer service",
  "type": "single_agent|multi_agent",
  "status": "draft|private|published",
  "agent_ids": ["agent-uuid-1", "agent-uuid-2"],  // NEW: References to agents
  "configuration": {
    "flowType": "single-agent|multi-agent",
    "topology": "agent-as-tools|sequential|parallel",
    "agents": [
      {
        "id": "agent-uuid-1",
        "role": "primary",
        "order": 1
      },
      {
        "id": "agent-uuid-2",
        "role": "secondary",
        "order": 2
      }
    ]
  },
  "configuration_s3_key": "user-id/workflow-id/configuration.json",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### Agent-Workflow Relationships Table (Optional)
**Table Name**: `agent-workflow-relationships`
**Primary Key**: `agent_id` (HASH), `workflow_id` (RANGE)

```json
{
  "agent_id": "agent-uuid",
  "workflow_id": "workflow-uuid",
  "user_id": "user-uuid",
  "role": "primary|secondary|tool",
  "order": 1,
  "added_at": "2024-01-01T00:00:00Z"
}
```

## Implementation Plan

### Phase 1: Database Schema Updates

1. **Update Agents Table**
   - Add `workflow_count` field
   - Add `last_used_in_workflow` field
   - Add `configuration_s3_key` support (already exists)

2. **Update Workflows Table**
   - Add `agent_ids` array field
   - Update `configuration.agents` to store references, not full configs
   - Maintain backward compatibility during migration

3. **Create Relationship Table (Optional)**
   - For advanced querying and analytics
   - Track agent usage across workflows

### Phase 2: Service Layer Updates

1. **AgentService**
   - `create_agent()` - Create independent agent
   - `update_agent()` - Update agent configuration
   - `delete_agent()` - Check workflow dependencies before deletion
   - `get_agent_workflows()` - Get all workflows using this agent
   - `duplicate_agent()` - Create a copy of an agent

2. **WorkflowService**
   - `create_workflow()` - Accept agent IDs instead of full configs
   - `update_workflow()` - Update agent references
   - `add_agent_to_workflow()` - Add an agent reference
   - `remove_agent_from_workflow()` - Remove agent reference
   - `get_workflow_agents()` - Hydrate full agent configs from IDs

3. **MetricsService**
   - `get_total_agents()` - Count unique agents
   - `get_total_workflows()` - Count workflows
   - `get_single_agent_workflows()` - Count workflows with 1 agent
   - `get_multi_agent_workflows()` - Count workflows with 2+ agents
   - `get_agent_usage_stats()` - Agent reusability metrics

### Phase 3: API Updates

1. **Agent Endpoints**
   ```
   POST   /api/agents                    - Create agent
   GET    /api/agents                    - List user's agents
   GET    /api/agents/:id                - Get agent details
   PUT    /api/agents/:id                - Update agent
   DELETE /api/agents/:id                - Delete agent (check dependencies)
   GET    /api/agents/:id/workflows      - Get workflows using this agent
   POST   /api/agents/:id/duplicate      - Duplicate agent
   ```

2. **Workflow Endpoints**
   ```
   POST   /api/workflows                 - Create workflow with agent IDs
   PUT    /api/workflows/:id/agents      - Update agent references
   POST   /api/workflows/:id/agents      - Add agent to workflow
   DELETE /api/workflows/:id/agents/:aid - Remove agent from workflow
   ```

3. **Metrics Endpoints**
   ```
   GET    /api/metrics/agents            - Agent statistics
   GET    /api/metrics/workflows         - Workflow statistics
   GET    /api/metrics/usage             - Agent usage across workflows
   ```

### Phase 4: Frontend Updates

1. **Agent Builder**
   - Save agent as independent entity first
   - Return agent ID for workflow creation
   - Show "Save Agent" vs "Save to Workflow" options

2. **Workflow Builder**
   - Select existing agents from library
   - Option to create new agent inline
   - Show agent reusability indicators

3. **Library View**
   - Show agents and workflows separately
   - Display agent usage count
   - Show which workflows use each agent

4. **Metrics Dashboard**
   - Total unique agents
   - Total workflows (single vs multi-agent breakdown)
   - Agent reusability metrics
   - Most used agents

### Phase 5: Migration Strategy

1. **Data Migration Script**
   ```python
   # For each existing workflow:
   # 1. Extract embedded agent configurations
   # 2. Create independent agent records
   # 3. Update workflow to reference agent IDs
   # 4. Maintain backward compatibility
   ```

2. **Backward Compatibility**
   - Support both old (embedded) and new (referenced) formats
   - Gradual migration without breaking existing workflows
   - Deprecation warnings for old format

## Updated Metrics Calculation

### Agent Metrics
```python
def get_agent_metrics(user_id=None):
    """
    Calculate agent metrics
    """
    if user_id:
        # User-specific metrics
        agents = scan_agents_table(user_id=user_id)
    else:
        # Platform-wide metrics
        agents = scan_agents_table()
    
    return {
        'total_agents': len(agents),
        'draft_agents': len([a for a in agents if a['status'] == 'draft']),
        'private_agents': len([a for a in agents if a['status'] == 'private']),
        'published_agents': len([a for a in agents if a['status'] == 'published']),
        'reused_agents': len([a for a in agents if a.get('workflow_count', 0) > 1]),
        'unused_agents': len([a for a in agents if a.get('workflow_count', 0) == 0])
    }
```

### Workflow Metrics
```python
def get_workflow_metrics(user_id=None):
    """
    Calculate workflow metrics
    """
    if user_id:
        workflows = scan_workflows_table(user_id=user_id)
    else:
        workflows = scan_workflows_table()
    
    return {
        'total_workflows': len(workflows),
        'single_agent_workflows': len([w for w in workflows if w['type'] == 'single_agent']),
        'multi_agent_workflows': len([w for w in workflows if w['type'] == 'multi_agent']),
        'draft_workflows': len([w for w in workflows if w['status'] == 'draft']),
        'published_workflows': len([w for w in workflows if w['status'] == 'published'])
    }
```

### Combined Metrics
```python
def get_platform_metrics():
    """
    Calculate platform-wide metrics
    """
    agent_metrics = get_agent_metrics()
    workflow_metrics = get_workflow_metrics()
    
    return {
        'total_users': get_total_users(),
        'total_agents': agent_metrics['total_agents'],
        'total_workflows': workflow_metrics['total_workflows'],
        'single_agent_workflows': workflow_metrics['single_agent_workflows'],
        'multi_agent_workflows': workflow_metrics['multi_agent_workflows'],
        'published_items': agent_metrics['published_agents'] + workflow_metrics['published_workflows'],
        'agent_reusability_rate': calculate_reusability_rate(agent_metrics)
    }
```

## Benefits

1. **Agent Reusability** - Create once, use in multiple workflows
2. **Cleaner Data Model** - Clear separation of concerns
3. **Better Metrics** - Accurate counting of unique agents
4. **Easier Maintenance** - Update agent once, affects all workflows
5. **Improved Performance** - Smaller workflow records (just references)
6. **Better UX** - Users can manage agents independently

## Migration Timeline

1. **Week 1**: Database schema updates + backward compatibility
2. **Week 2**: Service layer implementation
3. **Week 3**: API updates + testing
4. **Week 4**: Frontend updates
5. **Week 5**: Data migration + validation
6. **Week 6**: Deprecate old format

## Files to Modify

### Backend
- `backend/src/services/dynamodb_service.py` - Schema updates
- `backend/src/services/agent_service.py` - Agent CRUD operations
- `backend/src/services/workflow_service.py` - Workflow operations (NEW)
- `backend/src/services/metrics_service.py` - Metrics calculation (NEW)
- `backend/src/api/routes/agent_routes.py` - API endpoints
- `backend/src/api/routes/workflow_routes.py` - Workflow endpoints (NEW)
- `backend/migrate_agent_workflow_data.py` - Migration script (NEW)

### Frontend
- `frontend/src/components/AgentBuilder/AgentBuilder.js` - Save logic
- `frontend/src/components/WorkflowBuilder/` - New component (if needed)
- `frontend/src/components/Library/` - Display agents separately
- `frontend/src/services/api/agentApi.js` - API calls
- `frontend/src/services/api/workflowApi.js` - Workflow API calls
- `frontend/src/pages/Dashboard.js` - Metrics display

## Next Steps

1. Review and approve this design
2. Create detailed implementation tasks
3. Set up feature branch
4. Implement Phase 1 (Database schema)
5. Add comprehensive tests
6. Proceed with subsequent phases


# Agents and Workflows Storage Guide

## Overview

Agents and workflows in WeWake Agent Studio are stored in **AWS DynamoDB** tables. The system uses multiple DynamoDB tables to organize different types of data.

---

## Storage Location: AWS DynamoDB

### Region
- **Default Region**: `us-east-1` (configurable via `region_name` parameter)
- **Configuration**: Set in `backend/src/services/dynamodb_service.py`

### Tables Used

#### 1. **Workflows Table** (`dev-agentic-workflows`)
- **Primary Purpose**: Stores all workflows (single-agent and multi-agent)
- **Table Name**: `dev-agentic-workflows` (default, configurable)
- **Partition Key**: `user_id` (String)
- **Sort Key**: `workflow_id` (String)
- **Global Secondary Index**: `status-index` (for filtering by status)

**Schema:**
```json
{
  "user_id": "string (AWS Cognito User ID or 'anonymous' in MVP)",
  "workflow_id": "string (UUID)",
  "name": "string",
  "description": "string",
  "status": "draft|private|published",
  "type": "single_agent|multi_agent",
  "version": "string (e.g., '1.0.0')",
  "configuration": {
    "flowType": "single-agent|multi-agent",
    "topology": "agent-as-tools (for multi-agent)",
    "agents": [/* array of agent configurations */],
    "connections": [/* array of connections */],
    "settings": {/* workflow settings */}
  },
  "agents": [/* backward compatibility - same as configuration.agents */],
  "agent_builder_state": {/* builder state for editing */},
  "marketplace_config": {/* sanitized config for marketplace */},
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp",
  "published_at": "ISO timestamp (if published)",
  "last_modified_by": "user_id"
}
```

#### 2. **Agents Table** (`agents`)
- **Primary Purpose**: Stores reusable agent configurations (Library)
- **Table Name**: `agents` (default, configurable via `AGENTS_TABLE` env var)
- **Partition Key**: `id` (String)
- **Sort Key**: `user_id` (String)
- **Global Secondary Index**: `user_id-index` (for querying by user)

**Schema:**
```json
{
  "id": "string (UUID)",
  "user_id": "string",
  "name": "string",
  "description": "string",
  "status": "draft|private|published",
  "last_saved_step": "number (0-8)",
  "configuration": {
    /* Complete agent configuration from Agent Builder */
  },
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp",
  "version": "number"
}
```

#### 3. **Tools Table** (`tools`)
- **Primary Purpose**: Stores reusable tool configurations (Library)
- **Table Name**: `tools` (default, configurable via `TOOLS_TABLE` env var)
- **Partition Key**: `id` (String)
- **Sort Key**: `user_id` (String)
- **Global Secondary Index**: `user_id-index` (for querying by user)

**Schema:**
```json
{
  "id": "string (UUID)",
  "user_id": "string",
  "name": "string",
  "description": "string",
  "status": "private|published",
  "configuration": {
    /* Tool configuration (code, env vars, etc.) */
  },
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp",
  "version": "number"
}
```

#### 4. **User Dashboard Stats Table** (`user-dashboard-stats`)
- **Primary Purpose**: Stores user statistics and metrics
- **Table Name**: `user-dashboard-stats`
- **Partition Key**: `user_id` (String)

#### 5. **User Leads Table** (`user-leads`)
- **Primary Purpose**: Stores user name/email information (MVP mode)
- **Table Name**: `user-leads`
- **Partition Key**: `user_id` (String)

#### 6. **Library Table** (`library`)
- **Primary Purpose**: Stores published library items
- **Table Name**: `library`
- **Partition Key**: `id` (String)

#### 7. **Marketplace Table** (`marketplace`)
- **Primary Purpose**: Stores public marketplace items
- **Table Name**: `marketplace`
- **Partition Key**: `id` (String)

---

## Creation Flow

### Workflows

#### 1. **Frontend Creation**
- **Location**: `frontend/src/services/workflowService.js`
- **API Endpoint**: `POST /api/workflows`
- **Route Handler**: `backend/src/api/routes/agent_routes.py::create_workflow()`

#### 2. **Backend Processing**
- **Service**: `backend/src/services/agent_service.py::save_workflow_state()`
- **Storage Service**: `backend/src/services/dynamodb_service.py::create_workflow()`
- **Storage Method**: `table.put_item(Item=workflow_record)`

#### 3. **Storage Location**
- **Table**: `dev-agentic-workflows`
- **Key**: `user_id` + `workflow_id`

**Example API Call:**
```javascript
POST /api/workflows
{
  "user_id": "anonymous",
  "name": "My Workflow",
  "description": "Workflow description",
  "type": "single_agent",
  "agents": [/* agent configurations */],
  "status": "private"
}
```

### Agents

#### 1. **Frontend Creation**
- **Location**: Agent Builder UI (`frontend/src/components/AgentBuilder/`)
- **API Endpoint**: `POST /api/agents`
- **Route Handler**: `backend/src/api/routes/agent_routes.py::create_agent()`

#### 2. **Backend Processing**
- **Service**: `backend/src/services/agent_service.py::create_agent()`
- **Storage Method**: `dynamodb.put_item('agents', agent_record)`

#### 3. **Storage Location**
- **Table**: `agents`
- **Key**: `id` + `user_id`

**Example API Call:**
```javascript
POST /api/agents
{
  "name": "My Agent",
  "description": "Agent description",
  "configuration": {/* full agent config */},
  "status": "draft"
}
```

---

## Data Flow

### Workflow Creation Flow

```
1. User creates workflow in UI
   ↓
2. Frontend calls POST /api/workflows
   ↓
3. agent_routes.py::create_workflow() receives request
   ↓
4. agent_service.py::save_workflow_state() processes data
   ↓
5. dynamodb_service.py::create_workflow() stores in DynamoDB
   ↓
6. Data stored in 'dev-agentic-workflows' table
```

### Agent Creation Flow

```
1. User builds agent in Agent Builder UI
   ↓
2. Frontend calls POST /api/agents (when saving to library)
   ↓
3. agent_routes.py::create_agent() receives request
   ↓
4. agent_service.py::create_agent() processes data
   ↓
5. dynamodb_service.put_item('agents', agent_record) stores in DynamoDB
   ↓
6. Data stored in 'agents' table
```

### Agent in Workflow Flow

```
1. User creates agent in Agent Builder
   ↓
2. Agent configuration saved to workflow's configuration.agents array
   ↓
3. Workflow saved to 'dev-agentic-workflows' table
   ↓
4. Agent configuration embedded in workflow record
   (NOT stored separately in 'agents' table unless published to library)
```

---

## Key Files

### Backend Services

1. **DynamoDB Service**
   - **File**: `backend/src/services/dynamodb_service.py`
   - **Purpose**: Handles all DynamoDB operations
   - **Key Methods**:
     - `create_workflow()` - Creates workflow in DynamoDB
     - `get_workflow()` - Retrieves workflow
     - `update_workflow()` - Updates workflow
     - `put_item()` - Generic item storage
     - `query()` - Query operations

2. **Agent Service**
   - **File**: `backend/src/services/agent_service.py`
   - **Purpose**: Business logic for agents
   - **Key Methods**:
     - `create_agent()` - Creates agent in 'agents' table
     - `update_agent()` - Updates agent
     - `save_workflow_state()` - Saves workflow with agents

3. **API Routes**
   - **File**: `backend/src/api/routes/agent_routes.py`
   - **Endpoints**:
     - `POST /api/workflows` - Create workflow
     - `GET /api/workflows/<id>` - Get workflow
     - `PUT /api/workflows/<id>` - Update workflow
     - `POST /api/agents` - Create agent (library)
     - `PUT /api/agents/<id>` - Update agent

### Frontend Services

1. **Workflow Service**
   - **File**: `frontend/src/services/workflowService.js`
   - **Methods**: `createWorkflow()`, `getWorkflow()`, `updateWorkflow()`

2. **Agent API**
   - **File**: `frontend/src/services/api/agentApi.js`
   - **Methods**: `createAgent()`, `updateAgent()`, `getBuilderState()`

---

## Table Creation

### Automatic Creation
Tables are automatically created when the `DynamoDBService` is initialized if they don't exist:

```python
# In dynamodb_service.py __init__
self._ensure_table_exists()           # Creates 'dev-agentic-workflows'
self._ensure_stats_table_exists()    # Creates 'user-dashboard-stats'
self._ensure_agents_table_exists()    # Creates 'agents'
self._ensure_tools_table_exists()     # Creates 'tools'
```

### Manual Creation
You can also create tables manually using:

```bash
cd backend
python deploy_tables.py
```

---

## Data Access

### Querying Workflows

```python
# Get all workflows for a user
response = dynamodb_service.query(
    'dev-agentic-workflows',
    {
        'KeyConditionExpression': 'user_id = :uid',
        'ExpressionAttributeValues': {':uid': user_id}
    }
)

# Get workflow by ID
response = dynamodb_service.get_workflow(user_id, workflow_id)

# Query by status (using GSI)
response = dynamodb_service.query(
    'dev-agentic-workflows',
    {
        'IndexName': 'status-index',
        'KeyConditionExpression': 'user_id = :uid AND status = :status',
        'ExpressionAttributeValues': {
            ':uid': user_id,
            ':status': 'published'
        }
    }
)
```

### Querying Agents

```python
# Get all agents for a user (using GSI)
response = dynamodb_service.query(
    'agents',
    {
        'IndexName': 'user_id-index',
        'KeyConditionExpression': 'user_id = :uid',
        'ExpressionAttributeValues': {':uid': user_id}
    }
)

# Get agent by ID
response = dynamodb_service.get_item(
    'agents',
    {'id': agent_id, 'user_id': user_id}
)
```

---

## Configuration Storage

### Workflow Configuration Structure

```json
{
  "configuration": {
    "flowType": "single-agent" | "multi-agent",
    "topology": "agent-as-tools" (for multi-agent),
    "agents": [
      {
        "id": "agent-uuid",
        "name": "Agent Name",
        "description": "Agent Description",
        "configuration": {
          /* Full agent configuration from Agent Builder */
          "modelProvider": "bedrock",
          "modelId": "...",
          "modelCapabilities": {...},
          "selectedTools": [...],
          "customTools": [...],
          "mcp": {...},
          "memory": {...},
          "systemPrompt": "...",
          /* ... all other agent fields ... */
        }
      }
    ],
    "connections": [/* for multi-agent workflows */],
    "settings": {/* workflow settings */}
  }
}
```

### Agent Configuration Structure

The agent configuration stored in workflows includes all fields from the Agent Builder:

- **Identity**: name, description, purpose, hints, avatar, useCase
- **Model**: modelProvider, modelId, region, temperature, maxTokens, topP, streaming
- **Capabilities**: modelCapabilities (guardrails, caching, reasoning)
- **Tools**: selectedTools, customTools, marketplaceTools, toolConfigurations
- **MCP**: mcp configuration with clients
- **Memory**: memory configuration (AgentCore or Mem0)
- **System Prompt**: systemPrompt text
- **Metadata**: sourceAgentId, sourceVersion, restoredFromLibrary, etc.

---

## Environment Variables

### Table Names (Optional)
- `AGENTS_TABLE` - Override default 'agents' table name
- `TOOLS_TABLE` - Override default 'tools' table name

### AWS Configuration
- `AWS_ACCESS_KEY_ID` - AWS access key
- `AWS_SECRET_ACCESS_KEY` - AWS secret key
- `AWS_DEFAULT_REGION` - AWS region (default: us-east-1)
- `AWS_SESSION_TOKEN` - For temporary credentials

---

## Important Notes

1. **User ID in MVP Mode**: 
   - Uses `'anonymous'` as default user_id
   - Can be overridden via query parameter or request body

2. **Workflow Status**:
   - `draft` - Work in progress
   - `private` - Saved but not published (default in MVP)
   - `published` - Published to marketplace

3. **Agent Storage**:
   - Agents are **embedded** in workflow records (in `configuration.agents`)
   - Agents are **separately stored** in 'agents' table only when published to Library
   - This allows agents to be reusable across workflows

4. **Data Sanitization**:
   - When publishing to marketplace, configurations are sanitized
   - Environment variables, API keys, and sensitive data are replaced with placeholders
   - Uses `_sanitize_config_for_publishing()` method

5. **Billing Mode**:
   - All tables use `PAY_PER_REQUEST` billing mode
   - No provisioned capacity needed

---

## Summary

- **Workflows**: Stored in `dev-agentic-workflows` DynamoDB table
- **Agents (Library)**: Stored in `agents` DynamoDB table
- **Tools (Library)**: Stored in `tools` DynamoDB table
- **Location**: AWS DynamoDB in `us-east-1` region (default)
- **Access**: Via AWS credentials configured in `backend/.env`
- **Creation**: Automatic table creation on first use
- **Key Structure**: Composite keys (user_id + workflow_id/agent_id)

All data is stored in AWS DynamoDB and accessed through the backend API services.


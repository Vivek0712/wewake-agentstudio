# Agent Configuration S3 Storage Management

## Overview

Agent configurations are **ALWAYS stored in S3** to avoid DynamoDB's 400KB item size limit. Agent configurations can be very large due to:
- Custom tools with code
- Marketplace tools with code
- MCP client configurations
- Model capabilities and settings
- System prompts
- Memory configurations

## Storage Strategy

### ✅ ALWAYS Use S3 When Configured

When `WORKFLOW_STORAGE_BUCKET` is set:
1. **Store**: Agent `configuration` is stored in S3
2. **Reference**: Only S3 key (`configuration_s3_key`) is stored in DynamoDB
3. **DynamoDB Item**: `configuration` field contains empty dict `{}`
4. **Retrieval**: Configuration is automatically hydrated from S3 when needed

### ❌ Fail Early When S3 Not Configured

When S3 is **NOT** configured:
1. **Small Configs (< 50KB)**: Stored inline in DynamoDB with warning
2. **Large Configs (> 50KB)**: **Fails early** with clear error message:
   ```
   Agent configuration is too large (X bytes) to store in DynamoDB. 
   S3 storage is REQUIRED for agent configurations. 
   Set WORKFLOW_STORAGE_BUCKET environment variable.
   ```

## Implementation

### File: `backend/src/services/dynamodb_service.py`

#### 1. `create_agent()` - Lines ~1576-1614

```python
# Store configuration in S3 (ALWAYS required for agent configurations)
configuration = agent_data.get('configuration', {})

if configuration:
    config_size = len(json.dumps(configuration, default=str))
    
    if self.storage:
        # Always store in S3 when configured
        configuration_s3_key = self._store_blob(user_id, agent_id, 'agent-configuration', configuration)
        if configuration_s3_key:
            configuration = {}  # Store empty dict in DynamoDB
        else:
            # Fail if S3 storage fails
            return {'success': False, 'error': 'Failed to store in S3'}
    else:
        # S3 not configured - fail if too large
        if config_size > 50000:  # 50KB threshold
            return {
                'success': False,
                'error': 'S3 storage REQUIRED for agent configurations...'
            }
        # Only allow inline for very small configs
```

**Key Points**:
- ✅ Always attempts S3 storage when configured
- ✅ Stores empty dict `{}` in DynamoDB when S3 succeeds
- ✅ Fails early if S3 not configured and config > 50KB
- ✅ Only allows inline storage for very small configs (< 50KB)

#### 2. `update_agent()` - Lines ~1677-1713

Same logic as `create_agent()`:
- Always stores in S3 when configured
- Fails early if S3 not configured and config > 50KB
- Updates `configuration_s3_key` when stored in S3

#### 3. `get_agent_by_id()` - Lines ~1499-1534

```python
def get_agent_by_id(self, agent_id: str, user_id: Optional[str] = None, hydrate: bool = True):
    # ... get from DynamoDB ...
    
    # Hydrate configuration from S3 if needed
    if agent and hydrate:
        self._hydrate_agent_configuration(agent)
    
    return agent
```

**Hydration** (`_hydrate_agent_configuration()`):
- Checks for `configuration_s3_key` in agent item
- Loads configuration from S3 using the key
- Replaces empty `configuration` dict with actual data
- Logs success/failure

#### 4. `list_agents()` - Lines ~1536-1564

```python
def list_agents(self, user_id: str, hydrate: bool = False):
    # ... query DynamoDB ...
    
    # Optionally hydrate configurations from S3
    if hydrate:
        for agent in agents:
            self._hydrate_agent_configuration(agent)
    
    return agents
```

**Note**: `hydrate=False` by default for performance (can be slow for many agents)

## S3 Key Format

```
{user_id}/{agent_id}/agent-configuration.json
```

Example:
```
user123/agent-456/agent-configuration.json
```

## Configuration

### Required Environment Variable

```bash
export WORKFLOW_STORAGE_BUCKET=your-s3-bucket-name
```

Or in `.env`:
```
WORKFLOW_STORAGE_BUCKET=your-s3-bucket-name
```

### AWS Credentials

Ensure AWS credentials are configured for S3 access:
- IAM role (EC2/ECS/Lambda)
- AWS credentials file (`~/.aws/credentials`)
- Environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)

## Data Flow

### Creating an Agent

```
1. Frontend sends agent_data with configuration
2. Backend receives create_agent request
3. Calculate configuration size
4. If S3 configured:
   - Store configuration in S3 → get S3 key
   - Set configuration = {} in DynamoDB
   - Set configuration_s3_key = "user_id/agent_id/agent-configuration.json"
5. If S3 not configured:
   - Check size
   - If > 50KB: Return error
   - If < 50KB: Store inline in DynamoDB (with warning)
6. Save agent item to DynamoDB
```

### Retrieving an Agent

```
1. Get agent from DynamoDB
2. Check if configuration_s3_key exists
3. If key exists:
   - Load configuration from S3
   - Replace configuration = {} with actual data
4. Return agent with hydrated configuration
```

## Error Handling

### S3 Not Configured + Large Config

**Error**:
```json
{
  "success": false,
  "error": "Agent configuration is too large (123456 bytes) to store in DynamoDB. S3 storage is REQUIRED for agent configurations. Set WORKFLOW_STORAGE_BUCKET environment variable."
}
```

**Solution**: Set `WORKFLOW_STORAGE_BUCKET` environment variable

### S3 Storage Failed

**Error**:
```json
{
  "success": false,
  "error": "Failed to store agent configuration in S3 for agent agent-123"
}
```

**Possible Causes**:
- S3 bucket doesn't exist
- IAM permissions insufficient
- S3 bucket region mismatch
- Network issues

## Benefits

1. **No Size Limits**: S3 can store arbitrarily large configurations
2. **DynamoDB Efficiency**: Only stores lightweight metadata and S3 keys
3. **Cost Effective**: S3 storage is cheaper than DynamoDB for large blobs
4. **Consistency**: Same pattern used for workflows (`configuration`, `agent_builder_state`)
5. **Automatic Hydration**: Configurations automatically loaded from S3 when retrieved

## Migration Notes

### Existing Agents

- Agents created before S3 storage will have configurations stored inline
- When updating these agents, configurations will be moved to S3 automatically
- No manual migration needed

### Backward Compatibility

- Small configurations (< 50KB) can still be stored inline if S3 not configured
- This allows development/testing without S3
- Production should always use S3

## Testing

### Test Cases

1. **Create agent with S3 configured**: Configuration stored in S3, empty dict in DynamoDB
2. **Create agent without S3, small config**: Stored inline with warning
3. **Create agent without S3, large config**: Fails with clear error
4. **Get agent**: Configuration hydrated from S3 automatically
5. **Update agent**: Configuration moved to S3 if not already there
6. **List agents**: Configurations hydrated only if `hydrate=True`

### Verification

```python
# Check DynamoDB item
item = dynamodb_service.agents_table.get_item(Key={'id': agent_id, 'user_id': user_id})
assert item['Item']['configuration'] == {}  # Empty dict
assert 'configuration_s3_key' in item['Item']  # S3 key present

# Check S3
config = dynamodb_service.storage.load_json(item['Item']['configuration_s3_key'])
assert config is not None  # Configuration exists in S3

# Check hydrated agent
agent = dynamodb_service.get_agent_by_id(agent_id, user_id, hydrate=True)
assert agent['configuration'] != {}  # Configuration hydrated
```


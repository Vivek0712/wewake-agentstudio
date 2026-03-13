# S3 Storage Implementation for Agents and Workflows

## Overview
Agent configurations and workflow configurations are stored in Amazon S3 to overcome DynamoDB's 400KB item size limit and maintain data consistency. DynamoDB stores only metadata and S3 references.

## Architecture

### Storage Strategy
```
┌─────────────────────────────────────────────────────────────┐
│                        Application                           │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   DynamoDB Service                           │
│  - Stores metadata (name, status, timestamps)                │
│  - Stores S3 keys (configuration_s3_key)                     │
│  - Automatically hydrates from S3 on read                    │
└─────────────────────────────────────────────────────────────┘
           │                                    │
           ▼                                    ▼
┌──────────────────────┐           ┌──────────────────────┐
│     DynamoDB         │           │      Amazon S3       │
│  - Metadata only     │           │  - Full configs      │
│  - S3 references     │           │  - Large data        │
│  - Fast queries      │           │  - Scalable          │
└──────────────────────┘           └──────────────────────┘
```

## Implementation Details

### 1. Agent Configuration Storage

#### Create Agent
```python
def create_agent(self, user_id: str, agent_data: Dict) -> Dict:
    """
    Agent configurations are ALWAYS stored in S3 to maintain consistency.
    """
    configuration = agent_data.get('configuration', {})
    
    if self.storage and configuration:
        # Store in S3
        configuration_s3_key = self._store_blob(
            user_id, 
            agent_id, 
            'agent-configuration', 
            configuration
        )
        # Store empty dict in DynamoDB
        configuration = {}
    
    # DynamoDB item
    item = {
        'id': agent_id,
        'user_id': user_id,
        'name': agent_data.get('name'),
        'configuration': {},  # Empty - actual data in S3
        'configuration_s3_key': configuration_s3_key,  # S3 reference
        'workflow_count': 0,
        # ... other metadata
    }
```

#### S3 Key Structure for Agents
```
{user_id}/{agent_id}/agent-configuration.json
```

**Example**:
```
anonymous/a1b2c3d4-5678-90ab-cdef-1234567890ab/agent-configuration.json
```

#### Retrieve Agent (with Hydration)
```python
def get_agent_by_id(self, agent_id: str, user_id: str, hydrate: bool = True):
    """
    Get agent and automatically load configuration from S3.
    """
    # Get from DynamoDB
    agent = self.agents_table.get_item(Key={'id': agent_id, 'user_id': user_id})
    
    # Hydrate from S3 if needed
    if agent and hydrate:
        self._hydrate_agent_configuration(agent)
    
    return agent

def _hydrate_agent_configuration(self, agent: Dict):
    """Load configuration from S3 and merge into agent dict."""
    config_key = agent.get('configuration_s3_key')
    if config_key:
        configuration = self._load_blob(config_key)
        if configuration:
            agent['configuration'] = configuration
```

### 2. Workflow Configuration Storage

#### Create Workflow
```python
def create_workflow(self, user_id: str, workflow_data: Dict) -> Dict:
    """
    Workflow configurations are stored in S3.
    """
    normalized_config = self._normalize_configuration(workflow_data)
    
    # Store configuration in S3
    configuration_s3_key = self._store_blob(
        user_id, 
        workflow_id, 
        'configuration', 
        normalized_config
    )
    
    # Store builder state in S3
    builder_state = workflow_data.get('agent_builder_state', {})
    builder_state_s3_key = self._store_blob(
        user_id, 
        workflow_id, 
        'builder-state', 
        builder_state
    ) if builder_state else None
    
    # DynamoDB item
    item = {
        'user_id': user_id,
        'workflow_id': workflow_id,
        'name': workflow_data.get('name'),
        'type': 'single_agent' or 'multi_agent',
        'agent_ids': ['agent-1', 'agent-2'],  # References
        'configuration': {},  # Empty - actual data in S3
        'configuration_s3_key': configuration_s3_key,
        'agent_builder_state': {},  # Empty - actual data in S3
        'agent_builder_state_s3_key': builder_state_s3_key,
        # ... other metadata
    }
```

#### S3 Key Structure for Workflows
```
{user_id}/{workflow_id}/configuration.json
{user_id}/{workflow_id}/builder-state.json
```

**Example**:
```
anonymous/w9x8y7z6-5432-10ab-cdef-0987654321ba/configuration.json
anonymous/w9x8y7z6-5432-10ab-cdef-0987654321ba/builder-state.json
```

### 3. Storage Service Helper

#### File: `backend/src/services/storage_service.py`

```python
class StorageService:
    def __init__(self, bucket_name: str, region_name='us-east-1'):
        self.bucket_name = bucket_name
        self.s3_client = boto3.client('s3', region_name=region_name)
    
    def save_json(self, key: str, data: Dict):
        """Save JSON data to S3."""
        self.s3_client.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=json.dumps(data, default=str),
            ContentType='application/json'
        )
    
    def load_json(self, key: str) -> Optional[Dict]:
        """Load JSON data from S3."""
        response = self.s3_client.get_object(
            Bucket=self.bucket_name,
            Key=key
        )
        return json.loads(response['Body'].read().decode('utf-8'))
    
    def delete_object(self, key: str):
        """Delete object from S3."""
        self.s3_client.delete_object(
            Bucket=self.bucket_name,
            Key=key
        )
```

## Database Schema

### Agents Table
```json
{
  "id": "agent-uuid",
  "user_id": "user-uuid",
  "name": "Customer Support Agent",
  "description": "Handles customer inquiries",
  "status": "draft|private|published",
  "configuration": {},  // Empty - stored in S3
  "configuration_s3_key": "user-id/agent-id/agent-configuration.json",
  "workflow_count": 3,
  "last_used_in_workflow": "workflow-uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "version": "1.0.0"
}
```

### Workflows Table
```json
{
  "user_id": "user-uuid",
  "workflow_id": "workflow-uuid",
  "name": "Customer Service Workflow",
  "description": "Multi-agent customer service",
  "type": "single_agent|multi_agent",
  "status": "draft|private|published",
  "agent_ids": ["agent-uuid-1", "agent-uuid-2"],
  "agents": [],  // Legacy field for backward compatibility
  "configuration": {},  // Empty - stored in S3
  "configuration_s3_key": "user-id/workflow-id/configuration.json",
  "agent_builder_state": {},  // Empty - stored in S3
  "agent_builder_state_s3_key": "user-id/workflow-id/builder-state.json",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

## Configuration

### Environment Variables
```bash
# Required for S3 storage
WORKFLOW_STORAGE_BUCKET=your-bucket-name

# AWS credentials (if not using IAM roles)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
```

### S3 Bucket Setup
```bash
# Create S3 bucket
aws s3 mb s3://your-bucket-name --region us-east-1

# Set bucket policy (optional - for production)
aws s3api put-bucket-policy --bucket your-bucket-name --policy file://bucket-policy.json
```

**Example Bucket Policy** (`bucket-policy.json`):
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowAgentStudioAccess",
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::ACCOUNT-ID:role/AgentStudioRole"
      },
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::your-bucket-name/*"
    }
  ]
}
```

## API Usage

### Creating an Agent
```python
from backend.src.services.dynamodb_service import DynamoDBService

dynamodb = DynamoDBService()

# Create agent with configuration
result = dynamodb.create_agent(
    user_id='user-123',
    agent_data={
        'name': 'My Agent',
        'description': 'Agent description',
        'status': 'draft',
        'configuration': {
            'modelProvider': 'bedrock',
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'systemPrompt': 'You are a helpful assistant',
            'tools': [...],
            'capabilities': {...}
        }
    }
)

# Configuration automatically stored in S3
# DynamoDB stores only metadata and S3 reference
```

### Retrieving an Agent
```python
# Get agent with configuration hydrated from S3
agent = dynamodb.get_agent_by_id(
    agent_id='agent-123',
    user_id='user-123',
    hydrate=True  # Automatically loads from S3
)

# agent['configuration'] now contains full config from S3
print(agent['configuration']['modelId'])
```

### Listing Agents
```python
# List all agents for a user
agents = dynamodb.list_agents(
    user_id='user-123',
    hydrate=False  # Don't load configs (faster for lists)
)

# Get full config for specific agent when needed
for agent in agents:
    if agent['name'] == 'My Agent':
        full_agent = dynamodb.get_agent_by_id(
            agent['id'],
            user_id='user-123',
            hydrate=True
        )
```

## Benefits

### 1. Overcome DynamoDB Limits
- **DynamoDB Item Limit**: 400KB per item
- **S3 Object Limit**: 5TB per object
- **Solution**: Store large configs in S3, metadata in DynamoDB

### 2. Cost Optimization
- **DynamoDB**: Charged per read/write capacity and storage
- **S3**: Much cheaper storage ($0.023/GB vs $0.25/GB)
- **Savings**: Significant for large configurations

### 3. Performance
- **Fast Queries**: DynamoDB queries on metadata are fast
- **Lazy Loading**: Load full configs only when needed
- **Caching**: Can cache S3 objects for frequently accessed configs

### 4. Scalability
- **No Size Limits**: Configurations can be any size
- **Future-Proof**: Can store additional data without schema changes
- **Versioning**: S3 versioning can track config history

## Error Handling

### S3 Not Configured
```python
if not self.storage:
    # Fallback to inline storage in DynamoDB
    print("⚠️ S3 not configured, storing inline")
    item['configuration'] = configuration
```

### S3 Load Failure
```python
def _hydrate_agent_configuration(self, agent: Dict):
    config_key = agent.get('configuration_s3_key')
    if config_key:
        configuration = self._load_blob(config_key)
        if configuration is None:
            print(f"⚠️ Failed to load from S3: {config_key}")
            # Agent still has metadata, just missing full config
```

### Delete with Cleanup
```python
def delete_agent(self, agent_id: str, user_id: str):
    # Get agent to find S3 key
    agent = self.get_agent_by_id(agent_id, user_id, hydrate=False)
    
    # Delete S3 object first
    if agent and agent.get('configuration_s3_key'):
        self._delete_blob(agent['configuration_s3_key'])
    
    # Then delete DynamoDB item
    self.agents_table.delete_item(Key={'id': agent_id, 'user_id': user_id})
```

## Monitoring

### CloudWatch Metrics
```python
# Log S3 operations for monitoring
print(f"📦 Stored agent configuration in S3: {configuration_s3_key}")
print(f"✅ Hydrated agent configuration from S3: {config_key}")
print(f"⚠️ Failed to load agent configuration from S3: {config_key}")
```

### S3 Bucket Metrics
- **Storage Size**: Monitor bucket size growth
- **Request Metrics**: Track GET/PUT operations
- **Error Rate**: Monitor failed operations

## Testing

### Unit Tests
```python
def test_agent_s3_storage():
    # Create agent
    result = dynamodb.create_agent(user_id='test', agent_data={
        'name': 'Test Agent',
        'configuration': {'key': 'value'}
    })
    
    assert result['success']
    agent_id = result['agent_id']
    
    # Verify S3 storage
    agent = dynamodb.get_agent_by_id(agent_id, 'test', hydrate=True)
    assert agent['configuration'] == {'key': 'value'}
    assert agent['configuration_s3_key'] is not None
    
    # Verify DynamoDB doesn't have full config
    agent_no_hydrate = dynamodb.get_agent_by_id(agent_id, 'test', hydrate=False)
    assert agent_no_hydrate['configuration'] == {}
```

## Migration

### Existing Data
For agents/workflows with inline configurations:
1. Read existing item from DynamoDB
2. Extract configuration
3. Store configuration in S3
4. Update DynamoDB item with S3 key and empty configuration
5. Verify hydration works

### Migration Script
See `backend/migrate_agent_workflow_data.py` (to be created)

## Best Practices

1. **Always Hydrate for Operations**: When performing operations on agents, always hydrate the configuration
2. **List Without Hydration**: For listing/browsing, don't hydrate to improve performance
3. **Clean Up S3**: Always delete S3 objects when deleting agents/workflows
4. **Monitor Costs**: Track S3 storage and request costs
5. **Use IAM Roles**: Prefer IAM roles over access keys for security
6. **Enable Versioning**: Consider S3 versioning for config history
7. **Set Lifecycle Policies**: Archive old versions to Glacier for cost savings

## Troubleshooting

### Issue: Configuration not loading
**Solution**: Check S3 bucket permissions and key existence

### Issue: "Bucket not found"
**Solution**: Verify `WORKFLOW_STORAGE_BUCKET` environment variable is set

### Issue: "Access Denied"
**Solution**: Check IAM permissions for S3 operations

### Issue: Large S3 costs
**Solution**: Implement lifecycle policies to archive old data

## Files Modified

- ✅ `backend/src/services/dynamodb_service.py` - S3 integration
- ✅ `backend/src/services/storage_service.py` - S3 helper class
- ⏳ `backend/migrate_agent_workflow_data.py` - Migration script (pending)

## Summary

Agent and workflow configurations are now:
- ✅ Stored in S3 for scalability
- ✅ Referenced in DynamoDB for fast queries
- ✅ Automatically hydrated on retrieval
- ✅ Cleaned up on deletion
- ✅ Backward compatible with inline storage
- ✅ Cost-optimized
- ✅ No size limits


---
inclusion: always
---

# AWS Integration Guide for WeWake AgentStudio

## AWS Services Used

### Amazon Bedrock
- **Purpose**: LLM model hosting and inference
- **Models**: Claude 3 Sonnet, Claude 3.5 Sonnet, Claude 3 Haiku
- **Features**: Guardrails, prompt caching, streaming responses
- **Region**: us-east-1 (primary)

### Amazon Bedrock AgentCore
- **Purpose**: Agent runtime, memory, and tools
- **Components**:
  - Runtime: Serverless agent execution
  - Memory: Persistent conversation context
  - Code Interpreter: Secure code execution sandbox
  - Browser Tool: Web automation
  - Gateway: API to MCP tool conversion

### AWS Lambda
- **Purpose**: Serverless agent deployment
- **Runtime**: Python 3.11
- **Timeout**: 300 seconds (5 minutes)
- **Memory**: 512MB - 3GB depending on agent complexity

### Amazon DynamoDB
- **Purpose**: Store workflows, agents, user data, marketplace items
- **Tables**:
  - `dev-agentic-workflows`: User workflows
  - `user-leads`: User information
  - `marketplace-items`: Published agents/tools
  - `user_library`: Private agent library
- **Billing**: On-demand capacity mode

### Amazon S3
- **Purpose**: Store generated code, assets, and exports
- **Buckets**:
  - `wewake-agent-code`: Generated Strands code
  - `wewake-agent-assets`: Screenshots, documentation
- **Access**: Private with signed URLs

### Amazon API Gateway
- **Purpose**: RESTful API for frontend-backend communication
- **Type**: HTTP API (not REST API)
- **CORS**: Enabled for localhost:3000 and production domain
- **Authentication**: Session-based (MVP), JWT (future)

### Amazon CloudWatch
- **Purpose**: Logging and monitoring
- **Log Groups**:
  - `/aws/lambda/agent-functions`
  - `/wewake/backend`
  - `/wewake/frontend`
- **Metrics**: Custom metrics for agent execution

### AWS IAM
- **Purpose**: Access control and permissions
- **Roles**:
  - `WewakeBackendRole`: Backend service permissions
  - `WewakeAgentExecutionRole`: Agent runtime permissions
  - `WewakeUserDeploymentRole`: User-owned deployment role

## Authentication and Credentials

### Development Environment

Store credentials in backend/.env:
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
```

### Production Environment

Use IAM roles, not access keys:
- EC2 instance profile for backend
- Lambda execution role for agents
- Cross-account roles for user deployments

## DynamoDB Best Practices

### Table Design

- Use composite keys (partition + sort) for efficient queries
- Create GSIs for alternate access patterns
- Use consistent naming: lowercase with hyphens

### Query Patterns

```python
# Get user's workflows
response = table.query(
    KeyConditionExpression=Key('user_id').eq(user_id)
)

# Get published items
response = table.query(
    IndexName='status-index',
    KeyConditionExpression=Key('status').eq('published')
)
```

### Error Handling

```python
try:
    table.put_item(Item=item)
except ClientError as e:
    if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
        # Handle duplicate
        pass
    else:
        logger.error(f"DynamoDB error: {e}")
        raise
```

## S3 Best Practices

### Upload Files

```python
s3_client.put_object(
    Bucket='wewake-agent-code',
    Key=f'users/{user_id}/agents/{agent_id}/code.zip',
    Body=zip_data,
    ContentType='application/zip'
)
```

### Generate Signed URLs

```python
url = s3_client.generate_presigned_url(
    'get_object',
    Params={'Bucket': bucket, 'Key': key},
    ExpiresIn=3600  # 1 hour
)
```

## Bedrock Integration

### Invoke Model

```python
import boto3
import json

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

response = bedrock.invoke_model(
    modelId='us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    body=json.dumps({
        'anthropic_version': 'bedrock-2023-05-31',
        'max_tokens': 4096,
        'messages': [
            {'role': 'user', 'content': 'Hello!'}
        ]
    })
)

result = json.loads(response['body'].read())
```

### Streaming Responses

```python
response = bedrock.invoke_model_with_response_stream(
    modelId=model_id,
    body=json.dumps(request_body)
)

for event in response['body']:
    chunk = json.loads(event['chunk']['bytes'])
    if chunk['type'] == 'content_block_delta':
        yield chunk['delta']['text']
```

### Guardrails

```python
response = bedrock.invoke_model(
    modelId=model_id,
    guardrailIdentifier='your-guardrail-id',
    guardrailVersion='1',
    body=request_body
)
```

## Lambda Deployment

### Package Structure

```
lambda_package/
├── agents/
│   └── my_agent.py
├── tools/
│   └── tools.py
├── utils/
│   ├── mcp_utils.py
│   └── memory_utils.py
├── main.py
└── requirements.txt
```

### Deployment Script

```bash
# Install dependencies
pip install -r requirements.txt -t package/

# Copy code
cp -r agents tools utils main.py package/

# Create ZIP
cd package && zip -r ../lambda.zip . && cd ..

# Deploy
aws lambda update-function-code \
    --function-name my-agent \
    --zip-file fileb://lambda.zip
```

### Environment Variables

```python
import os

AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
MEMORY_ID = os.environ.get('MEMORY_ID')
GUARDRAIL_ID = os.environ.get('GUARDRAIL_ID')
```

## Cost Optimization

### Bedrock
- Use prompt caching for repeated prompts
- Choose appropriate model size (Haiku < Sonnet < Opus)
- Implement request batching
- Monitor token usage

### Lambda
- Right-size memory allocation
- Use provisioned concurrency sparingly
- Implement connection pooling
- Reuse execution contexts

### DynamoDB
- Use on-demand for variable workloads
- Implement pagination for large queries
- Use batch operations
- Archive old data to S3

### S3
- Use lifecycle policies for old objects
- Compress files before upload
- Use S3 Intelligent-Tiering
- Delete temporary files

## Security Best Practices

### IAM Policies

Follow least privilege principle:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/*"
    }
  ]
}
```

### Secrets Management

- Never commit credentials to git
- Use AWS Secrets Manager for production
- Rotate credentials regularly
- Use IAM roles instead of access keys

### Network Security

- Use VPC for Lambda functions
- Implement security groups
- Enable VPC endpoints for AWS services
- Use private subnets for sensitive resources

## Monitoring and Debugging

### CloudWatch Logs

```python
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    logger.info(f"Processing request: {event}")
    try:
        result = process(event)
        logger.info(f"Success: {result}")
        return result
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        raise
```

### Custom Metrics

```python
import boto3

cloudwatch = boto3.client('cloudwatch')

cloudwatch.put_metric_data(
    Namespace='WeWake/Agents',
    MetricData=[
        {
            'MetricName': 'AgentExecutionTime',
            'Value': execution_time,
            'Unit': 'Seconds'
        }
    ]
)
```

### X-Ray Tracing

```python
from aws_xray_sdk.core import xray_recorder

@xray_recorder.capture('process_agent')
def process_agent(agent_id):
    # Function logic
    pass
```

## Error Handling

### Retry Logic

```python
from botocore.exceptions import ClientError
import time

def invoke_with_retry(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ThrottlingException':
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            raise
```

### Graceful Degradation

```python
def get_agent_with_fallback(agent_id):
    try:
        return dynamodb.get_item(Key={'agent_id': agent_id})
    except ClientError as e:
        logger.error(f"DynamoDB error: {e}")
        # Return cached version or default
        return get_cached_agent(agent_id)
```

## Testing with AWS Services

### Local DynamoDB

```bash
# Run local DynamoDB
docker run -p 8000:8000 amazon/dynamodb-local

# Configure boto3
dynamodb = boto3.resource('dynamodb', endpoint_url='http://localhost:8000')
```

### Mocking AWS Services

```python
from moto import mock_dynamodb, mock_s3

@mock_dynamodb
def test_create_workflow():
    # Test code with mocked DynamoDB
    pass
```

## Deployment Checklist

- [ ] Environment variables configured
- [ ] IAM roles and policies created
- [ ] DynamoDB tables created with correct schema
- [ ] S3 buckets created with proper permissions
- [ ] Lambda functions deployed with correct runtime
- [ ] API Gateway configured with CORS
- [ ] CloudWatch log groups created
- [ ] Monitoring and alarms set up
- [ ] Cost budgets configured
- [ ] Security audit completed

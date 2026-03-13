# Bedrock Configuration Guide

This guide documents the comprehensive Bedrock model configuration implemented in WeWake Agent Studio.

## Overview

WeWake Agent Studio now supports complete AWS Bedrock integration with all advanced features including:

- **IAM Policy Management**: Automatic generation of required AWS permissions
- **Environment Variables**: Comprehensive configuration for all Bedrock parameters
- **Advanced Model Capabilities**: Guardrails, caching, reasoning, and more
- **Code Generation**: Complete Strands Agents integration with Bedrock

## Step 1: IAM Policy Configuration

### Generated IAM Policy

The system automatically generates an `iam_policy.json` file with the following permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModelWithResponseStream",
                "bedrock:InvokeModel"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:GetFoundationModel",
                "bedrock:ListFoundationModels"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:GetGuardrail",
                "bedrock:ListGuardrails"
            ],
            "Resource": "*"
        }
    ]
}
```

### Setup Instructions

1. **Create IAM User/Role**:
   ```bash
   # Create IAM user
   aws iam create-user --user-name bedrock-agent-user
   
   # Attach the generated policy
   aws iam put-user-policy --user-name bedrock-agent-user --policy-name BedrockAgentPolicy --policy-document file://iam_policy.json
   ```

2. **Generate Access Keys**:
   ```bash
   aws iam create-access-key --user-name bedrock-agent-user
   ```

## Step 2: Environment Variables Configuration

### Required AWS Configuration

```bash
# AWS Credentials
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_SESSION_TOKEN=your_session_token  # If using temporary credentials
export AWS_REGION=us-west-2
```

### Bedrock Model Configuration

```bash
# Basic Bedrock Configuration
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-20250514-v1:0
BEDROCK_REGION=us-west-2

# Model Parameters
BEDROCK_TEMPERATURE=0.7
BEDROCK_TOP_P=0.8
BEDROCK_MAX_TOKENS=4096
BEDROCK_STREAMING=true
```

### Advanced Configuration Options

#### Guardrails Configuration

```bash
# Guardrails Configuration
BEDROCK_GUARDRAIL_ID=your_guardrail_id_here
BEDROCK_GUARDRAIL_VERSION=DRAFT
BEDROCK_GUARDRAIL_TRACE=enabled
BEDROCK_GUARDRAIL_STREAM_PROCESSING_MODE=sync
BEDROCK_GUARDRAIL_REDACT_INPUT=true
BEDROCK_GUARDRAIL_REDACT_INPUT_MESSAGE=[User input redacted.]
BEDROCK_GUARDRAIL_REDACT_OUTPUT=false
BEDROCK_GUARDRAIL_REDACT_OUTPUT_MESSAGE=[Assistant output redacted.]
```

#### Caching Configuration

```bash
# Caching Configuration
BEDROCK_CACHE_PROMPT=default
BEDROCK_CACHE_TOOLS=default
```

#### Reasoning Configuration

```bash
# Reasoning Configuration
BEDROCK_REASONING_ENABLED=false
BEDROCK_REASONING_BUDGET_TOKENS=4096
```

## Step 3: BedrockModel Configuration Parameters

### Basic Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `model_id` | Bedrock model identifier | `anthropic.claude-sonnet-4-20250514-v1:0` | Any valid Bedrock model ID |
| `region_name` | AWS region for Bedrock service | `us-west-2` | `us-west-2`, `us-east-1`, `eu-west-1`, `ap-southeast-1` |
| `temperature` | Controls randomness (higher = more random) | `0.7` | `0.0` to `1.0` |
| `max_tokens` | Maximum number of tokens to generate | `4096` | Model-specific limits |
| `top_p` | Controls diversity via nucleus sampling | `0.8` | `0.0` to `1.0` |
| `streaming` | Enable/disable streaming mode | `True` | `True`/`False` |

### Advanced Parameters

#### Guardrails Configuration

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `guardrail_id` | ID of the guardrail to apply | `None` | Valid guardrail ID |
| `guardrail_version` | Version of the guardrail | `DRAFT` | `DRAFT`, `PUBLISHED` |
| `guardrail_trace` | Guardrail trace mode | `enabled` | `enabled`, `disabled`, `enabled_full` |
| `guardrail_stream_processing_mode` | Processing mode | `sync` | `sync`, `async` |
| `guardrail_redact_input` | Redact input if guardrail triggers | `True` | `True`/`False` |
| `guardrail_redact_input_message` | Input redaction message | `[User input redacted.]` | Custom message |
| `guardrail_redact_output` | Redact output if guardrail triggers | `False` | `True`/`False` |
| `guardrail_redact_output_message` | Output redaction message | `[Assistant output redacted.]` | Custom message |

#### Caching Configuration

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `cache_prompt` | Cache point type for system prompt | `default` | `default`, `system_only`, `tools_only`, `disabled` |
| `cache_tools` | Cache point type for tools | `default` | `default`, `system_only`, `tools_only`, `disabled` |

#### Reasoning Configuration

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `additional_request_fields` | Reasoning configuration | `{"thinking": {"type": "enabled", "budget_tokens": 4096}}` | Custom reasoning config |

#### Additional Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `stop_sequences` | List of sequences that stop generation | `[]` | Array of strings |
| `additional_request_fields` | Additional inference parameters | `{}` | Model-specific parameters |
| `additional_response_field_paths` | Additional response field paths | `[]` | Array of field paths |
| `structured_output` | Enable structured output | `False` | `True`/`False` |
| `conversation_management` | Enable conversation management | `False` | `True`/`False` |

## Step 4: Generated Code Examples

### Basic BedrockModel Configuration

```python
from strands.models import BedrockModel

bedrock_model = BedrockModel(
    model_id="anthropic.claude-sonnet-4-20250514-v1:0",
    region_name="us-west-2",
    temperature=0.7,
    top_p=0.8,
    max_tokens=4096,
    streaming=True
)
```

### Advanced BedrockModel Configuration

```python
from strands.models import BedrockModel

bedrock_model = BedrockModel(
    model_id="anthropic.claude-sonnet-4-20250514-v1:0",
    region_name="us-west-2",
    temperature=0.7,
    top_p=0.8,
    max_tokens=4096,
    streaming=True,
    guardrail_id="your-guardrail-id",
    guardrail_version="DRAFT",
    guardrail_trace="enabled",
    guardrail_stream_processing_mode="sync",
    guardrail_redact_input=True,
    guardrail_redact_input_message="[Input blocked by guardrail]",
    guardrail_redact_output=False,
    guardrail_redact_output_message="[Output blocked by guardrail]",
    cache_prompt="default",
    cache_tools="default",
    additional_request_fields={"thinking": {"type": "enabled", "budget_tokens": 4096}},
    structured_output=True,
    conversation_management=True,
    stop_sequences=['END', 'STOP', '###']
)
```

## Step 5: Frontend Configuration

### Model Provider Step

The frontend includes comprehensive configuration options:

- **Model Selection**: Choose from available Bedrock models
- **AWS Region**: Select the appropriate AWS region
- **Model Parameters**: Configure temperature, top_p, max_tokens
- **Stop Sequences**: Define custom stop sequences
- **Streaming Toggle**: Enable/disable real-time streaming

### Model Capabilities Step

Advanced capabilities configuration:

- **Guardrails**: Content safety and compliance controls
- **Caching**: Performance optimization for prompts and tools
- **Reasoning**: Structured reasoning for complex problems
- **Structured Output**: Pydantic-based response validation
- **Conversation Management**: Context and history management

## Step 6: Deployment Configuration

### Local Deployment

```bash
# Set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-west-2

# Run the agent
python main.py
```

### AWS Lambda Deployment

```bash
# Deploy to AWS Lambda
python deploy/lambda.py
```

### AgentCore Deployment

```bash
# Deploy to AgentCore
python deploy/agentcore.py
```

## Troubleshooting

### Common Issues

1. **AWS Credentials Error**:
   ```bash
   # Verify credentials
   aws sts get-caller-identity
   ```

2. **Bedrock Access Denied**:
   - Check if you have access to the requested models
   - Verify your IAM policy includes Bedrock permissions
   - Ensure you're in the correct AWS region

3. **Model Not Found**:
   ```bash
   # List available models
   aws bedrock list-foundation-models --region us-west-2
   ```

4. **Environment Variables**:
   - Ensure all required environment variables are set
   - Check for typos in variable names
   - Verify values are properly quoted

### Verification Commands

```bash
# Test AWS credentials
aws sts get-caller-identity

# List available Bedrock models
aws bedrock list-foundation-models --region us-west-2

# Test Bedrock access
aws bedrock invoke-model --model-id anthropic.claude-sonnet-4-20250514-v1:0 --body '{"prompt": "Hello"}' --region us-west-2
```

## Best Practices

1. **Security**: Always use IAM roles instead of access keys in production
2. **Cost Optimization**: Monitor usage and set appropriate token limits
3. **Performance**: Use caching for frequently used prompts and tools
4. **Safety**: Enable guardrails for all production deployments
5. **Monitoring**: Set up CloudWatch alarms for Bedrock usage

## Support

For additional support:

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Strands Documentation](https://docs.strands.ai)
- [WeWake Agent Studio](https://wewake.ai)

---

*This guide covers the complete Bedrock configuration implementation in WeWake Agent Studio. All parameters are automatically generated based on user selections in the frontend interface.* 
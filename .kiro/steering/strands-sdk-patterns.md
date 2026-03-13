---
inclusion: always
---

# Strands SDK Patterns and Best Practices

## Agent Creation Patterns

### Basic Agent

```python
from strands import Agent

agent = Agent(
    system_prompt="You are a helpful AI assistant.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

response = agent("Hello, how are you?")
print(response)
```

### Agent with Tools

```python
from strands import Agent, tool

@tool
def get_weather(location: str) -> str:
    """Get current weather for a location."""
    # Implementation
    return f"Weather in {location}: Sunny, 72°F"

@tool
def search_web(query: str) -> str:
    """Search the web for information."""
    # Implementation
    return f"Search results for: {query}"

agent = Agent(
    system_prompt="You are a helpful assistant with access to weather and web search.",
    tools=[get_weather, search_web],
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)
```

### Agent with Memory

```python
from strands import Agent
from strands_tools import mem0_memory

agent = Agent(
    system_prompt="You are a personalized assistant that remembers user preferences.",
    tools=[mem0_memory],
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

# Store memory
agent.tool.mem0_memory(
    action="store",
    content="User prefers morning meetings",
    user_id="user123"
)

# Retrieve memory
memories = agent.tool.mem0_memory(
    action="retrieve",
    user_id="user123"
)
```

## Multi-Agent Patterns

### Agent-as-Tools (Hierarchical)

```python
from strands import Agent, tool

# Specialist agents
@tool
def data_analyst(query: str) -> str:
    """Analyze data and provide insights."""
    analyst = Agent(
        system_prompt="You are a data analysis expert.",
        model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
    )
    return analyst(query)

@tool
def code_reviewer(code: str) -> str:
    """Review code and provide feedback."""
    reviewer = Agent(
        system_prompt="You are a code review expert.",
        model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
    )
    return reviewer(f"Review this code: {code}")

# Orchestrator agent
orchestrator = Agent(
    system_prompt="You are a project manager who delegates tasks to specialists.",
    tools=[data_analyst, code_reviewer],
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

response = orchestrator("Analyze our sales data and review the dashboard code")
```

### Swarm Pattern

```python
from strands import Agent
from strands.patterns import Swarm

# Create specialist agents
researcher = Agent(
    system_prompt="You research topics thoroughly.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

writer = Agent(
    system_prompt="You write clear, engaging content.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

editor = Agent(
    system_prompt="You edit and improve content.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

# Create swarm
swarm = Swarm(
    agents=[researcher, writer, editor],
    shared_memory=True
)

result = swarm.execute("Write an article about AI agents")
```

## Model Configuration

### Bedrock Models

```python
from strands.models import BedrockModel

# Claude 3.5 Sonnet (most capable)
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    region="us-east-1",
    temperature=0.7,
    max_tokens=4096,
    top_p=0.9
)

# Claude 3 Haiku (fastest, most cost-effective)
model = BedrockModel(
    model_id="us.anthropic.claude-3-haiku-20240307-v1:0",
    region="us-east-1",
    temperature=0.5,
    max_tokens=2048
)
```

### Model Capabilities

```python
# Prompt Caching (reduce costs for repeated prompts)
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    prompt_caching=True
)

# Extended Reasoning (for complex tasks)
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    extended_thinking=True,
    thinking_budget_tokens=4096
)

# Guardrails (safety and compliance)
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    guardrail_id="your-guardrail-id",
    guardrail_version="1"
)
```

## Tool Patterns

### Simple Tool

```python
from strands import tool

@tool
def calculate(expression: str) -> float:
    """Evaluate a mathematical expression.
    
    Args:
        expression: Math expression like "2 + 2" or "10 * 5"
        
    Returns:
        Result of the calculation
    """
    return eval(expression)
```

### Tool with Error Handling

```python
from strands import tool
import logging

logger = logging.getLogger(__name__)

@tool
def fetch_data(url: str) -> dict:
    """Fetch data from an API endpoint.
    
    Args:
        url: API endpoint URL
        
    Returns:
        JSON response data
        
    Raises:
        ValueError: If URL is invalid
        ConnectionError: If request fails
    """
    try:
        import requests
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to fetch data from {url}: {e}")
        raise ConnectionError(f"Could not fetch data: {e}")
```

### Tool with Environment Variables

```python
from strands import tool
import os

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email using configured SMTP server.
    
    Requires environment variables:
    - SMTP_HOST
    - SMTP_PORT
    - SMTP_USER
    - SMTP_PASSWORD
    """
    smtp_host = os.environ.get('SMTP_HOST')
    smtp_port = os.environ.get('SMTP_PORT')
    
    if not smtp_host or not smtp_port:
        raise ValueError("SMTP configuration missing")
    
    # Send email logic
    return f"Email sent to {to}"
```

## MCP Integration

### Configure MCP Client

```python
from strands import Agent
from strands.mcp import MCPClient

# Create MCP client
mcp_client = MCPClient(
    name="AWS Docs",
    transport="stdio",
    command="uvx",
    args=["awslabs.aws-documentation-mcp-server@latest"]
)

# Discover tools from MCP server
tools = mcp_client.discover_tools()

# Create agent with MCP tools
agent = Agent(
    system_prompt="You are an AWS expert with access to documentation.",
    tools=tools,
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)
```

## Memory Patterns

### AgentCore Memory

```python
from strands import Agent
from strands.memory import AgentCoreMemory

memory = AgentCoreMemory(
    memory_id="my-agent-memory",
    actor_id="user123",
    session_id="session456"
)

agent = Agent(
    system_prompt="You remember our conversations.",
    memory=memory,
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)
```

### Conversation Manager

```python
from strands import Agent
from strands.conversation import ConversationManager

conversation = ConversationManager(
    window_size=10  # Keep last 10 messages
)

agent = Agent(
    system_prompt="You maintain context across conversations.",
    conversation_manager=conversation,
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)
```

## Streaming Responses

```python
from strands import Agent

agent = Agent(
    system_prompt="You are a helpful assistant.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    streaming=True
)

# Stream response
for chunk in agent.stream("Tell me a story"):
    print(chunk, end='', flush=True)
```

## Error Handling

```python
from strands import Agent
from strands.exceptions import ModelError, ToolError

agent = Agent(
    system_prompt="You are a helpful assistant.",
    model="bedrock:us.anthropic.claude-3-7-sonnet-20250219-v1:0"
)

try:
    response = agent("Hello")
except ModelError as e:
    print(f"Model error: {e}")
    # Handle model-specific errors
except ToolError as e:
    print(f"Tool error: {e}")
    # Handle tool execution errors
except Exception as e:
    print(f"Unexpected error: {e}")
    # Handle other errors
```

## Testing Patterns

### Unit Testing Agents

```python
import pytest
from strands import Agent, tool

@tool
def mock_tool(input: str) -> str:
    return f"Processed: {input}"

def test_agent_with_tool():
    agent = Agent(
        system_prompt="You are a test agent.",
        tools=[mock_tool],
        model="bedrock:us.anthropic.claude-3-haiku-20240307-v1:0"
    )
    
    response = agent("Test input")
    assert response is not None
    assert len(response) > 0

def test_tool_execution():
    result = mock_tool("test")
    assert result == "Processed: test"
```

### Integration Testing

```python
import pytest
from strands import Agent

@pytest.mark.integration
def test_agent_with_real_model():
    agent = Agent(
        system_prompt="You are a helpful assistant.",
        model="bedrock:us.anthropic.claude-3-haiku-20240307-v1:0"
    )
    
    response = agent("What is 2+2?")
    assert "4" in response.lower()
```

## Best Practices

### System Prompts

- Be specific about agent's role and capabilities
- Include examples of desired behavior
- Specify output format if needed
- Include safety guidelines

### Tool Design

- One tool = one responsibility
- Clear, descriptive names
- Comprehensive docstrings
- Proper error handling
- Type hints for all parameters

### Model Selection

- Haiku: Simple tasks, high volume, cost-sensitive
- Sonnet: Complex reasoning, balanced performance
- Opus: Most complex tasks, highest quality

### Performance

- Use prompt caching for repeated prompts
- Implement tool result caching
- Use streaming for long responses
- Batch similar requests

### Security

- Validate all tool inputs
- Sanitize user inputs
- Use guardrails for production
- Never expose credentials in prompts
- Implement rate limiting

### Monitoring

- Log all agent interactions
- Track token usage
- Monitor tool execution times
- Set up alerts for errors
- Use observability tools (Langfuse, CloudWatch)

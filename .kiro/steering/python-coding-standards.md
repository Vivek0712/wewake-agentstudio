---
inclusion: fileMatch
fileMatchPattern: "**/*.py"
---

# Python Coding Standards for WeWake AgentStudio

## Code Style

- Follow PEP 8 style guidelines
- Use 4 spaces for indentation (never tabs)
- Maximum line length: 100 characters
- Use snake_case for functions and variables
- Use PascalCase for classes
- Use UPPER_CASE for constants

## Type Hints

- Always use type hints for function parameters and return values
- Use Optional[Type] for nullable values
- Use Union[Type1, Type2] for multiple possible types
- Import types from typing module

Example:
```python
from typing import Optional, List, Dict, Any

def process_agent(agent_id: str, config: Dict[str, Any]) -> Optional[Agent]:
    """Process agent configuration and return agent instance."""
    pass
```

## Docstrings

- Use Google-style docstrings for all public functions and classes
- Include Args, Returns, and Raises sections
- Provide examples for complex functions

Example:
```python
def create_agent(config: AgentConfig) -> Agent:
    """Create a new agent from configuration.
    
    Args:
        config: Agent configuration object containing model, tools, and settings
        
    Returns:
        Configured Agent instance ready for execution
        
    Raises:
        ValueError: If configuration is invalid
        ConfigurationError: If required fields are missing
        
    Example:
        >>> config = AgentConfig(name="MyAgent", model_id="claude-3")
        >>> agent = create_agent(config)
    """
    pass
```

## Error Handling

- Use specific exception types, not bare except
- Always log errors with context
- Provide meaningful error messages
- Clean up resources in finally blocks

Example:
```python
try:
    result = process_data(data)
except ValueError as e:
    logger.error(f"Invalid data format: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error processing data: {e}")
    raise ProcessingError(f"Failed to process data: {e}") from e
finally:
    cleanup_resources()
```

## Imports

- Group imports in this order:
  1. Standard library imports
  2. Third-party imports
  3. Local application imports
- Use absolute imports, not relative
- One import per line

Example:
```python
import os
import sys
from typing import Dict, List

import boto3
from flask import Flask, request

from src.services.agent_service import AgentService
from src.config.settings import Settings
```

## Testing

- Write tests for all new functions
- Use pytest for testing
- Name test files with test_ prefix
- Use descriptive test function names
- Follow Arrange-Act-Assert pattern

Example:
```python
def test_create_agent_with_valid_config():
    # Arrange
    config = AgentConfig(name="TestAgent", model_id="claude-3")
    
    # Act
    agent = create_agent(config)
    
    # Assert
    assert agent is not None
    assert agent.name == "TestAgent"
```

## Logging

- Use Python logging module, not print statements
- Log at appropriate levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Include context in log messages
- Use structured logging for production

Example:
```python
import logging

logger = logging.getLogger(__name__)

def process_workflow(workflow_id: str):
    logger.info(f"Processing workflow: {workflow_id}")
    try:
        result = execute_workflow(workflow_id)
        logger.info(f"Workflow {workflow_id} completed successfully")
        return result
    except Exception as e:
        logger.error(f"Workflow {workflow_id} failed: {e}", exc_info=True)
        raise
```

## Security

- Never hardcode credentials or secrets
- Use environment variables for sensitive data
- Sanitize all user inputs
- Validate data before processing
- Use parameterized queries for database operations

## Performance

- Use list comprehensions for simple transformations
- Use generators for large datasets
- Cache expensive computations
- Profile code before optimizing
- Document performance considerations

## Project-Specific Guidelines

### Agent Configuration

- Always validate AgentConfig before code generation
- Use dataclasses for configuration models
- Provide sensible defaults for optional fields

### Code Generation

- Escape all user-provided strings
- Validate generated code syntax
- Use templates for consistent code structure
- Include error handling in generated code

### API Routes

- Use Flask blueprints for route organization
- Validate request data with schemas
- Return consistent JSON responses
- Include proper HTTP status codes
- Add CORS support for all endpoints

### DynamoDB Operations

- Use batch operations for multiple items
- Implement pagination for large queries
- Handle conditional check failures
- Use consistent key naming conventions
- Add proper error handling for AWS operations

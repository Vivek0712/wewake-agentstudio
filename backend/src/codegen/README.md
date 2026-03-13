# Strands Code Generation Engine

A config-driven, modular code generation engine for Strands agents and workflows.

## Architecture

```
backend/src/codegen/
├── config/              # Configuration schemas and data models
│   ├── schema.py       # AgentConfig, WorkflowConfig, etc.
│   └── __init__.py
├── templates/           # Code generation templates
│   ├── agent_template.py    # Agent file generation
│   ├── tools_template.py    # Tools file generation
│   └── __init__.py
├── generators/          # Main code generators
│   ├── agent_generator.py   # AgentCodeGenerator
│   └── __init__.py
├── utils/               # Utility functions
│   ├── file_generators.py   # Supporting file generators
│   ├── helpers.py           # Helper utilities
│   └── __init__.py
└── __init__.py
```

## Key Components

### 1. Configuration Schema (`config/schema.py`)

Defines strongly-typed configuration models:

- **AgentConfig**: Complete agent configuration
  - Model settings (provider, ID, temperature, etc.)
  - Model capabilities (caching, reasoning, guardrails)
  - Tools (selected, custom, marketplace)
  - MCP configuration
  - Memory configuration
  - Conversation manager settings

- **WorkflowConfig**: Multi-agent workflow configuration
  - Topology (single-agent, agent-as-tools, swarm)
  - List of agents
  - Connections and settings

- **ProjectStructure**: Generated project files

### 2. Templates (`templates/`)

Template functions that generate Python code from configuration:

- `agent_template.py`: Generates the main agent.py file
- `tools_template.py`: Generates tools/tools.py with custom/marketplace/MCP tools

### 3. Generators (`generators/`)

Main code generation engines:

- **AgentCodeGenerator**: Generates complete single-agent projects
  - Takes AgentConfig as input
  - Returns ProjectStructure with all files

### 4. Utilities (`utils/`)

Supporting file generators and helpers:

- `file_generators.py`: Generates main.py, requirements.txt, .env, README, etc.
- `helpers.py`: Utility functions (sanitize names, format lists, etc.)

## Usage

### Basic Usage

```python
from codegen import AgentCodeGenerator, AgentConfig

# Create configuration
config = AgentConfig(
    name="MyAgent",
    description="AI Assistant",
    model=ModelConfig(
        model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        region="us-east-1",
        temperature=0.3
    ),
    selected_tools=["web_search", "calculator"]
)

# Generate code
generator = AgentCodeGenerator()
project = generator.generate(config)

# Access generated files
for file_path, content in project.to_dict().items():
    print(f"{file_path}:\n{content}\n")
```

### From Dictionary

```python
# Load from API/database
agent_data = {
    "name": "MyAgent",
    "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    "region": "us-east-1",
    "temperature": 0.3,
    "selectedTools": ["web_search"]
}

# Generate
project = generator.generate_from_dict(agent_data)
```

## Configuration Format

### Agent Configuration

```python
{
    # Basic Info
    "name": "MyAgent",
    "description": "AI Assistant",
    "purpose": "Help users with tasks",
    "system_prompt": "You are a helpful AI assistant",
    
    # Model Configuration
    "modelProvider": "bedrock",
    "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    "region": "us-east-1",
    "temperature": 0.3,
    "maxTokens": 4096,
    "topP": 0.8,
    "streaming": True,
    "stopSequences": [],
    
    # Model Capabilities
    "modelCapabilities": {
        "promptCaching": {"enabled": False, "mode": "default"},
        "toolCaching": {"enabled": False, "mode": "default"},
        "reasoning": {"enabled": False, "budgetTokens": 4096},
        "guardrails": {"enabled": False}
    },
    
    # Tools
    "selectedTools": ["web_search", "calculator"],
    "toolConfigurations": {
        "web_search": {
            "configFields": {},
            "envVars": {"SEARCH_API_KEY": "xxx"}
        }
    },
    "customTools": [
        {
            "name": "my_tool",
            "description": "Custom tool",
            "code": "@tool\ndef my_tool():\n    return 'result'",
            "environmentVariables": {}
        }
    ],
    
    # MCP
    "mcp": {
        "enabled": True,
        "clients": [
            {
                "name": "AWS Docs",
                "enabled": True,
                "transportType": "stdio",
                "command": "uvx",
                "args": "awslabs.aws-documentation-mcp-server@latest"
            }
        ]
    },
    
    # Memory
    "memory": {
        "enabled": True,
        "provider": "agentcore",
        "memoryId": "my-memory",
        "actorIdConfig": {"mode": "runtime_dynamic", "value": ""},
        "sessionIdConfig": {"mode": "runtime_dynamic", "value": ""}
    },
    
    # Conversation Manager
    "conversationManager": {
        "enabled": True,
        "windowSize": 10
    }
}
```

## Generated Project Structure

```
project/
├── agents/
│   └── my_agent.py          # Main agent definition
├── tools/
│   ├── __init__.py
│   └── tools.py             # Custom/marketplace/MCP tools
├── utils/
│   ├── __init__.py
│   ├── mcp_utils.py         # MCP utilities
│   ├── memory_utils.py      # Memory utilities
│   ├── iam.py               # IAM utilities
│   └── auth_utils.py        # Auth utilities
├── main.py                  # Entry point
├── requirements.txt         # Dependencies
├── .env                     # Environment variables
└── README.md                # Documentation
```

## Benefits

### 1. **Separation of Concerns**
- Configuration is separate from code generation logic
- Templates are modular and maintainable
- Easy to add new file types or modify existing ones

### 2. **Type Safety**
- Strongly-typed configuration models using dataclasses
- Validation at configuration level
- Clear API contracts

### 3. **Testability**
- Each component can be tested independently
- Configuration can be validated before generation
- Templates can be tested with mock configurations

### 4. **Maintainability**
- Single source of truth for configuration schema
- Template changes don't affect configuration parsing
- Easy to version and migrate configurations

### 5. **Extensibility**
- Easy to add new model providers
- Simple to add new tool types
- Straightforward to support new workflow topologies

## Migration from Old Generator

The new engine is used via `StrandsCodeGeneratorV2` which provides backward compatibility:

```python
# Old way (still works)
from services.strands_code_generator import StrandsCodeGenerator
generator = StrandsCodeGenerator()

# New way (recommended)
from services.strands_code_generator_v2 import StrandsCodeGeneratorV2
generator = StrandsCodeGeneratorV2()

# Same API
code_files = generator.generate_single_agent_code(agent_data)
```

## Future Enhancements

1. **Validation Layer**: Add comprehensive configuration validation
2. **Template Customization**: Allow users to provide custom templates
3. **Multi-language Support**: Generate code in languages other than Python
4. **Workflow Generators**: Complete implementation for all workflow topologies
5. **Testing Framework**: Automated testing of generated code
6. **CLI Tool**: Command-line interface for code generation

## Examples

See `examples/` directory for complete usage examples (TODO).

## Contributing

When adding new features:

1. Update configuration schema in `config/schema.py`
2. Create or update templates in `templates/`
3. Update generators in `generators/`
4. Add utility functions in `utils/` if needed
5. Update this README with new features

## License

Part of WeWake Agent Studio


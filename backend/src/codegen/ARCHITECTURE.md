# Code Generation Engine Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer                                │
│  (agent_service.py, agent_routes.py)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              StrandsCodeGeneratorV2 (Adapter)                    │
│  • generate_single_agent_code(dict) → dict                      │
│  • generate_complete_workflow(dict) → dict                      │
│  • Maintains backward compatibility                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Configuration Layer                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  AgentConfig.from_dict(data) → AgentConfig              │  │
│  │  • Parses and validates configuration                    │  │
│  │  • Handles nested structures                             │  │
│  │  • Type-safe data models                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  AgentCodeGenerator                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  generate(AgentConfig) → ProjectStructure                │  │
│  │  • Orchestrates code generation                          │  │
│  │  • Calls templates and utilities                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────┬──────────────────────────┬──────────────────────┬────────┘
       │                          │                      │
       ▼                          ▼                      ▼
┌──────────────┐        ┌──────────────┐      ┌──────────────┐
│  Templates   │        │  Utilities   │      │   Helpers    │
├──────────────┤        ├──────────────┤      ├──────────────┤
│ agent.py     │        │ main.py      │      │ sanitize     │
│ tools.py     │        │ .env         │      │ format       │
│              │        │ requirements │      │ escape       │
│              │        │ README       │      │ indent       │
└──────────────┘        └──────────────┘      └──────────────┘
       │                          │                      │
       └──────────────────────────┴──────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ProjectStructure                              │
│  {                                                               │
│    "agents/my_agent.py": "...",                                 │
│    "tools/tools.py": "...",                                     │
│    "main.py": "...",                                            │
│    ...                                                           │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Input: Dictionary Configuration

```python
{
    "name": "MyAgent",
    "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    "region": "us-east-1",
    "temperature": 0.3,
    "selectedTools": ["web_search"],
    "mcp": {"enabled": True, "clients": [...]},
    ...
}
```

### 2. Parse & Validate: AgentConfig

```python
config = AgentConfig.from_dict(data)
# ↓
AgentConfig(
    name="MyAgent",
    model=ModelConfig(
        model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        region="us-east-1",
        temperature=0.3
    ),
    selected_tools=["web_search"],
    mcp=MCPConfig(enabled=True, clients=[...])
)
```

### 3. Generate: Templates + Utilities

```python
generator = AgentCodeGenerator()
project = generator.generate(config)

# Internally:
# 1. generate_agent_file(config, agent_file_name)
# 2. generate_tools_file(config)
# 3. generate_main_file(config, agent_file_name)
# 4. generate_requirements_file(config)
# 5. generate_env_file(config)
# 6. generate_utils_files()
```

### 4. Output: ProjectStructure

```python
{
    "agents/my_agent.py": "...",
    "tools/tools.py": "...",
    "main.py": "...",
    "requirements.txt": "...",
    ".env": "...",
    "utils/mcp_utils.py": "...",
    "utils/memory_utils.py": "...",
    "utils/iam.py": "...",
    "utils/auth_utils.py": "...",
    "README.md": "..."
}
```

## Component Responsibilities

### Configuration Layer (`config/`)

**Responsibility**: Define and parse configuration data

- **schema.py**: Data models (AgentConfig, WorkflowConfig, etc.)
- **Validation**: Type checking, required fields
- **Conversion**: `from_dict()` and `to_dict()` methods
- **Normalization**: Handle nested/flat structures

### Template Layer (`templates/`)

**Responsibility**: Generate Python code from configuration

- **agent_template.py**: Generate agent.py with:
  - Imports
  - Model constants
  - Memory setup
  - Conversation manager
  - create_agent() function

- **tools_template.py**: Generate tools.py with:
  - Custom tools
  - Marketplace tools
  - MCP client setup
  - Tool discovery logic

### Generator Layer (`generators/`)

**Responsibility**: Orchestrate code generation

- **AgentCodeGenerator**: Main generator
  - Calls templates
  - Calls utilities
  - Assembles ProjectStructure
  - Manages file paths

### Utility Layer (`utils/`)

**Responsibility**: Supporting functions

- **file_generators.py**: Generate supporting files
  - main.py
  - requirements.txt
  - .env
  - README.md
  - Utility files

- **helpers.py**: Helper functions
  - sanitize_module_name()
  - format_python_list()
  - escape_string()
  - indent_code()

## Extension Points

### Adding a New Model Provider

1. Update `ModelProvider` enum in `schema.py`
2. Update `_get_model_class()` in `agent_template.py`
3. Add provider-specific parameters if needed

### Adding a New Tool Type

1. Add configuration model in `schema.py`
2. Update `AgentConfig` to include new tool type
3. Update `generate_tools_file()` in `tools_template.py`
4. Update `_generate_imports()` in `agent_template.py`

### Adding a New File Type

1. Create generator function in `file_generators.py`
2. Call it from `AgentCodeGenerator.generate()`
3. Add to `ProjectStructure`

### Supporting a New Workflow Topology

1. Add topology type to `TopologyType` enum
2. Implement generator in `StrandsCodeGeneratorV2`
3. Create topology-specific templates if needed

## Design Principles

### 1. Separation of Concerns
- Configuration parsing is separate from code generation
- Templates don't know about configuration parsing
- Generators orchestrate but don't implement details

### 2. Single Responsibility
- Each module has one clear purpose
- Functions are small and focused
- Classes have minimal dependencies

### 3. Type Safety
- Use dataclasses for configuration
- Type hints everywhere
- Validation at configuration level

### 4. Immutability
- Configuration objects are immutable after creation
- Templates are pure functions
- No global state

### 5. Testability
- Each component can be tested independently
- Mock configurations for template testing
- Clear input/output contracts

## Error Handling

```
API Request
    ↓
StrandsCodeGeneratorV2
    ↓ (try/catch)
AgentConfig.from_dict()
    ↓ (validation errors)
    ├─ Missing required fields → Exception
    ├─ Invalid types → Exception
    └─ Nested structure handling
    ↓
AgentCodeGenerator.generate()
    ↓ (try/catch)
Templates
    ↓ (generation errors)
    ├─ Invalid configuration → Exception
    ├─ Template errors → Exception
    └─ File generation errors
    ↓
ProjectStructure
    ↓
Return to API
```

## Performance Considerations

- **Lazy Loading**: Templates are only called when needed
- **No Caching**: Each generation is independent (stateless)
- **Memory Efficient**: Generate files on-demand
- **Fast Parsing**: Dataclasses are efficient

## Security Considerations

- **Input Validation**: All configuration is validated
- **Code Injection**: Templates escape user input
- **File Paths**: Sanitize all file names
- **Environment Variables**: Never hardcode secrets

## Future Architecture

```
Current:
API → StrandsCodeGeneratorV2 → AgentCodeGenerator → Templates

Future (Optional):
API → ValidationLayer → AgentCodeGenerator → TemplateEngine → Plugins
                                              ↓
                                         CustomTemplates
```

Potential enhancements:
- Validation layer with comprehensive checks
- Plugin system for custom templates
- Template inheritance
- Multi-language support
- Code optimization passes


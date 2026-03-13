# Multi-Agent Simplified Implementation

## Overview

This document describes the new simplified multi-agent implementation that supports four patterns with a unified, consistent repository structure.

## Supported Patterns

### 1. Agent as Tools
- **Use Case**: Complex workflows where specialized agents serve as intelligent tools for an orchestrator
- **Structure**: One orchestrator agent + multiple specialized tool agents
- **Implementation**: Each specialized agent is wrapped in a `@tool` function that the orchestrator can call

### 2. Swarm
- **Use Case**: Multiple agents collaborate dynamically without central control
- **Structure**: All agents are peers in a swarm
- **Implementation**: Uses Strands `Swarm` class for coordination with automatic handoffs

### 3. Graph
- **Use Case**: Agents connected in a directed graph with conditional branching
- **Structure**: Agents with defined state transitions
- **Implementation**: Uses Strands `Graph` class with custom transitions

### 4. Workflow
- **Use Case**: Sequential or parallel agent execution pipeline
- **Structure**: Agents execute in defined order
- **Implementation**: Custom workflow orchestration logic

## Repository Structure

All patterns use the same unified structure:

```
project_root/
├── agents/                 # All agent implementations
│   ├── __init__.py
│   ├── orchestrator.py    # For Agent as Tools
│   ├── agent_1.py
│   ├── agent_2.py
│   └── ...
├── tools/                  # Custom tools and agent wrappers
│   ├── __init__.py
│   └── tools.py           # Contains @tool wrappers for Agent as Tools
├── utils/                  # Utility functions
│   ├── __init__.py
│   ├── mcp_utils.py
│   └── memory_utils.py
├── main.py                 # Main entry point with pattern-specific orchestration
├── requirements.txt        # Unified dependencies
├── .env                    # Environment variables
└── README.md              # Project documentation
```

## Agent as Tools Pattern - Detailed Implementation

### Orchestrator Agent (`agents/orchestrator.py`)

The orchestrator is a regular Strands Agent with access to wrapper tools:

```python
from strands import Agent
from strands.models import BedrockModel
from tools.tools import math_assistant, language_assistant, general_assistant

# Orchestrator suppresses intermediate output
orchestrator_agent = Agent(
    system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
    callback_handler=None,  # Suppress intermediate output
    tools=[math_assistant, language_assistant, general_assistant],
    model=model
)
```

### Specialized Agents (`agents/math_agent.py`, etc.)

Each specialized agent is a regular Strands Agent:

```python
from strands import Agent
from strands.models import BedrockModel
from strands_tools import calculator

math_agent = Agent(
    system_prompt=MATH_ASSISTANT_SYSTEM_PROMPT,
    tools=[calculator],
    model=model
)
```

### Wrapper Tools (`tools/tools.py`)

Each specialized agent is wrapped in a `@tool` function:

```python
from strands import tool

@tool
def math_assistant(query: str) -> str:
    """
    Process and respond to math-related queries using a specialized math agent.
    """
    try:
        print("🔀 Routed to Math Assistant")
        # Import the specialized agent
        from agents.math_agent import math_agent
        
        # Call the agent
        response = math_agent(query)
        
        # Extract and return response
        if hasattr(response, 'message'):
            return response.message
        else:
            return str(response)
            
    except Exception as e:
        return f"Error: {str(e)}"
```

### Main Entry Point (`main.py`)

```python
import asyncio
from agents.orchestrator import orchestrator_agent

async def main():
    """Main entry point for Agent as Tools workflow"""
    print("🚀 Starting Agent as Tools Workflow")
    
    while True:
        user_input = input("👤 You: ")
        if user_input.lower() in ['exit', 'quit']:
            break
        
        # Orchestrator processes query (may delegate to tool agents)
        response = orchestrator_agent(user_input)
        print(f"🤖 Orchestrator: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

## Backend Implementation

### Files Created/Modified

1. **`backend/src/codegen/templates/multi_agent_template.py`**
   - New file containing template generators for all four patterns
   - `generate_agent_as_tools_wrapper()` - Creates wrapper @tool functions
   - `generate_agent_as_tools_main()` - Main entry point for Agent as Tools
   - `generate_swarm_main()` - Main entry point for Swarm
   - `generate_graph_main()` - Main entry point for Graph
   - `generate_workflow_main()` - Main entry point for Workflow

2. **`backend/src/services/strands_code_generator_v2.py`**
   - Updated to support all four multi-agent patterns
   - `_generate_agent_as_tools_workflow()` - Generates Agent as Tools structure
   - `_generate_swarm_workflow()` - Generates Swarm structure
   - `_generate_graph_workflow()` - Generates Graph structure
   - `_generate_workflow_pattern()` - Generates Workflow structure
   - Helper methods for tools, requirements, env files, etc.

### Code Generation Flow

1. Frontend creates workflow with topology selection (agent-as-tools, swarm, graph, workflow)
2. User adds agents through Agent Builder
3. User downloads code → Frontend calls backend API `/api/agents/workflows/{id}/export`
4. Backend uses `StrandsCodeGeneratorV2.generate_complete_workflow()`
5. Generator checks topology and calls appropriate `_generate_*_workflow()` method
6. All agents generated in `agents/` directory
7. Pattern-specific orchestration in `main.py`
8. Returns ZIP file with complete project

## Frontend Implementation

### Topology Selection

The frontend already supports topology selection through `WorkflowCreationModal.js`:

```javascript
export const TOPOLOGY_TYPE = {
  AGENT_AS_TOOLS: 'agent-as-tools',
  SWARM: 'swarm',
  GRAPH: 'graph',
  WORKFLOW: 'workflow'
};
```

### Agent Naming Convention

For Agent as Tools, the UI automatically suggests appropriate names:
- First agent: "{Workflow Name} Orchestrator"
- Additional agents: "{Workflow Name} Tool Agent {N}"

### API Integration

Downloads use the backend API:
```javascript
const response = await fetch(
  `/api/agents/workflows/${workflow_id}/export?user_id=${user_id}`,
  { method: 'GET' }
);
```

## Key Benefits

### 1. Consistent Structure
- All patterns use the same directory layout
- Easy to understand and navigate
- Consistent developer experience

### 2. Code Reusability
- Agents can be reused across patterns
- Shared utilities and tools
- Single requirements.txt for entire project

### 3. Simplified Maintenance
- One place for all agent definitions
- Clear separation of concerns
- Pattern logic centralized in main.py

### 4. Flexibility
- Easy to switch between patterns
- Can mix and match agents
- Extensible for new patterns

## Agent as Tools - Best Practices

### 1. Orchestrator Design
- Use `callback_handler=None` to suppress intermediate output
- Clear system prompt explaining role and available tools
- Include context about when to use each tool agent

### 2. Specialized Agents
- Focus on single domain/capability
- Clear, descriptive names (e.g., `math_assistant`, `language_assistant`)
- Include domain-specific tools
- Well-defined system prompts for their specialty

### 3. Wrapper Tools
- Clear docstrings explaining what the agent does
- Proper error handling
- Visual indicators (print statements) for routing
- Extract response cleanly from agent response object

### 4. System Prompts
- **Orchestrator**: Explain coordination role, available tools, when to use them
- **Specialized Agents**: Focus on domain expertise, how to approach problems

## Usage Examples

### Creating an Agent as Tools Workflow

1. **Create Workflow**:
   ```
   - Name: "Teacher Assistant"
   - Topology: "agent-as-tools"
   ```

2. **Add Orchestrator** (Agent 1):
   ```
   - Name: "Teacher Orchestrator"
   - System Prompt: "You coordinate specialized teaching assistants..."
   - Tools: [custom tools if any]
   ```

3. **Add Specialized Agents**:
   - **Math Assistant** (Agent 2):
     - System Prompt: "You specialize in mathematics..."
     - Tools: [calculator]
   
   - **Language Assistant** (Agent 3):
     - System Prompt: "You specialize in language learning..."
     - Tools: [translation, dictionary]

4. **Download Code**: Backend generates complete project with:
   - All agents in `agents/` directory
   - Wrapper tools in `tools/tools.py`
   - Orchestration logic in `main.py`

### Running the Generated Code

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your AWS credentials

# Run the workflow
python main.py

# Or use AgentCore runtime
agentcore launch --local
```

## Future Enhancements

### UI Improvements
1. **Visual Topology Editor**: Drag-and-drop interface for creating agent connections
2. **Agent Role Labels**: Clear badges showing "Orchestrator" vs "Tool Agent"
3. **Topology Preview**: Visual diagram showing agent relationships
4. **Pattern Templates**: Pre-built patterns for common use cases

### Code Generation
1. **Custom Transitions**: For Graph pattern, UI for defining state transitions
2. **Parallel Execution**: For Workflow pattern, specify parallel vs sequential
3. **Agent Templates**: Pre-configured specialized agents (math, coding, research, etc.)

### Testing
1. **Pattern Validation**: Ensure topology makes sense for selected agents
2. **Agent Compatibility**: Check if agents work well together
3. **Integration Tests**: Test generated code automatically

## Migration from Old Implementation

The old implementation had separate directories for each agent. The new implementation:

1. **Consolidates** all agents into single `agents/` directory
2. **Simplifies** by removing nested agent directories
3. **Improves** by using wrapper tools instead of complex imports
4. **Maintains** backward compatibility through the API

### Before (Old):
```
project/
├── orchestrator/
│   ├── agents/
│   ├── tools/
│   ├── main.py
│   └── requirements.txt
├── tool_agent_1/
│   ├── agents/
│   ├── tools/
│   ├── main.py
│   └── requirements.txt
└── tool_agent_2/
    ├── agents/
    ├── tools/
    ├── main.py
    └── requirements.txt
```

### After (New):
```
project/
├── agents/
│   ├── orchestrator.py
│   ├── tool_agent_1.py
│   └── tool_agent_2.py
├── tools/
│   └── tools.py
├── main.py
└── requirements.txt
```

## Testing Checklist

- [ ] Create Agent as Tools workflow with 3 agents
- [ ] Verify orchestrator is properly identified
- [ ] Verify wrapper tools are generated correctly
- [ ] Test generated code locally (`python main.py`)
- [ ] Test with AgentCore runtime (`agentcore launch --local`)
- [ ] Verify agent delegation works (orchestrator → tool agent)
- [ ] Create Swarm workflow and verify coordination
- [ ] Create Graph workflow and verify transitions
- [ ] Create Workflow pattern and verify sequential execution
- [ ] Test download from Library (private mode)
- [ ] Test download from Marketplace (public mode with placeholders)

## Conclusion

The new simplified multi-agent implementation provides:
- **Unified structure** across all patterns
- **Clear separation** between orchestrator and specialized agents
- **Flexible patterns** for different use cases
- **Production-ready** code generation
- **Consistent developer** experience

The Agent as Tools pattern, in particular, provides a powerful way to build complex multi-agent systems where specialized agents serve as intelligent tools for an orchestrator to coordinate.


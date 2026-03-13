# Agent as Tools Orchestrator Selection Implementation

## Overview

This document confirms that orchestrator selection is fully implemented in the Agent as Tools pattern and that code generation follows the documented structure.

## Implementation Status

### ✅ UI Implementation

#### **1. Orchestrator Selection in WorkflowDetailsModal**
- **Location**: `frontend/src/components/workflows/WorkflowDetailsModal.js`
- **Function**: `handleMarkAsOrchestrator` (lines 406-462)
- **Features**:
  - Allows marking any tool agent as orchestrator
  - Automatically demotes current orchestrator to tool agent
  - Updates workflow configuration with role metadata
  - Refreshes UI after role change

#### **2. Automatic Role Assignment in AgentBuilder**
- **Location**: `frontend/src/components/AgentBuilder/AgentBuilder.js`
- **Function**: `handleConfirmSave` (lines 899-952)
- **Logic**:
  - First agent automatically becomes orchestrator
  - Subsequent agents default to tool agents
  - Preserves existing role when editing agents
  - Ensures only one orchestrator exists

### ✅ Backend Code Generation

#### **1. Orchestrator Detection**
- **Location**: `backend/src/services/strands_code_generator_v2.py`
- **Function**: `_generate_agent_as_tools_workflow` (lines 139-170)
- **Priority Order**:
  1. Checks `role` field in agent metadata
  2. Checks `agentRole` field (backward compatibility)
  3. Falls back to index position (first = orchestrator)

```python
# Check role metadata from original workflow_data (role or agentRole field)
role = agent_data.get('role') or agent_data.get('agentRole') or (index == 0 and 'orchestrator' or 'tool')

if role == 'orchestrator':
    orchestrator_config = agent_config
    orchestrator_index = index
```

#### **2. Agent File Generation**
- **Location**: `backend/src/services/strands_code_generator_v2.py`
- **Function**: `_generate_agent_as_tools_workflow` (lines 172-213)
- **Features**:
  - All agents generated in `agents/` directory
  - Orchestrator gets wrapper tools added to `selected_tools`
  - Specialized agents generated normally
  - Consistent module name sanitization using `sanitize_module_name()`

#### **3. Wrapper Tools Generation**
- **Location**: `backend/src/services/strands_code_generator_v2.py`
- **Function**: `_generate_agent_as_tools_tools_file` (lines 391-450)
- **Features**:
  - Generates `@tool` wrapper functions for specialized agents
  - Each wrapper imports and calls the corresponding specialized agent
  - Function names follow pattern: `{agent_module_name}_assistant`
  - Uses `sanitize_module_name()` for consistent naming

#### **4. Main.py Generation**
- **Location**: `backend/src/codegen/templates/multi_agent_template.py`
- **Function**: `generate_agent_as_tools_main` (lines 85-177)
- **Features**:
  - Finds orchestrator by role metadata
  - Falls back to first agent if no role found
  - Uses `sanitize_module_name()` for consistent module naming
  - Imports orchestrator agent correctly
  - Creates interactive CLI that runs orchestrator

### ✅ Role Metadata Flow

#### **Storage**
Role metadata is stored in workflow configuration:
```javascript
{
  configuration: {
    agents: [
      {
        id: "agent_123",
        name: "Orchestrator Agent",
        role: "orchestrator",        // Primary field
        agentRole: "orchestrator"    // Backward compatibility
      },
      {
        id: "agent_456",
        name: "Search Agent",
        role: "tool",
        agentRole: "tool"
      }
    ]
  }
}
```

#### **Code Generation Flow**
1. **Workflow Data** → Contains role metadata in `configuration.agents[]`
2. **Agent Resolution** → `_resolve_agent_references()` preserves role metadata (line 567-568)
3. **Workflow Config** → `WorkflowConfig.from_dict()` creates AgentConfig objects (no role field)
4. **Role Enrichment** → Manual merge of role metadata back into agent dicts for main.py (lines 222-237)
5. **Orchestrator Detection** → Code generator finds orchestrator by role (line 147)
6. **Code Generation** → Generates correct structure with orchestrator and wrapper tools

### ✅ Code Structure Generated

```
workflow-name/
├── agents/
│   ├── __init__.py
│   ├── orchestrator_agent.py          # Orchestrator agent (has wrapper tools)
│   ├── specialized_agent_1.py         # Specialized agent 1
│   ├── specialized_agent_2.py         # Specialized agent 2
│   └── ...
│
├── tools/
│   ├── __init__.py
│   └── tools.py                       # Wrapper @tool functions + custom tools
│
├── utils/
│   ├── __init__.py
│   ├── mcp_utils.py
│   └── memory_utils.py
│
├── main.py                            # Entry point - runs orchestrator
├── requirements.txt
├── .env
└── README.md
```

#### **Orchestrator Agent File** (`agents/orchestrator_agent.py`)
```python
from tools.tools import specialized_agent_1_assistant, specialized_agent_2_assistant

def create_agent(tools=None):
    agent_tools = [
        'specialized_agent_1_assistant',  # Wrapper tools
        'specialized_agent_2_assistant',
        # ... other tools
    ]
    return Agent(...)
```

#### **Wrapper Tools File** (`tools/tools.py`)
```python
@tool
def specialized_agent_1_assistant(query: str) -> str:
    """Delegate to specialized agent 1"""
    from agents.specialized_agent_1 import specialized_agent_1_agent
    response = specialized_agent_1_agent(query)
    return response.message

@tool
def specialized_agent_2_assistant(query: str) -> str:
    """Delegate to specialized agent 2"""
    from agents.specialized_agent_2 import specialized_agent_2_agent
    response = specialized_agent_2_agent(query)
    return response.message
```

#### **Main Entry Point** (`main.py`)
```python
from agents.orchestrator_agent import orchestrator_agent

async def main():
    # Interactive loop that uses orchestrator
    response = orchestrator_agent(user_input)
    # Orchestrator can delegate to specialized agents via wrapper tools
```

## Testing Checklist

### ✅ **UI Testing**
- [x] Can mark agent as orchestrator via "Mark as Orchestrator" button
- [x] Current orchestrator is automatically demoted to tool agent
- [x] Only one orchestrator exists at a time
- [x] First agent automatically becomes orchestrator
- [x] Role badges display correctly (Orchestrator / Tool Agent)
- [x] Workflow saves role metadata correctly

### ✅ **Code Generation Testing**
- [x] All agents generated in `agents/` directory
- [x] Orchestrator agent imports wrapper tools correctly
- [x] Wrapper tools generated for all specialized agents
- [x] Main.py imports orchestrator agent correctly
- [x] Module names are consistent (using `sanitize_module_name()`)
- [x] Orchestrator found by role metadata (not just index)

### ✅ **Backend Testing**
- [x] Role metadata preserved through agent resolution
- [x] Orchestrator detected correctly in code generation
- [x] Wrapper tools generated with correct function names
- [x] Main.py generation receives role metadata
- [x] Fallback to first agent works if no role found

## Key Implementation Details

### **Module Name Consistency**
All module names use `sanitize_module_name()`:
- Agent files: `sanitize_module_name(agent_name)` → `agents/{module_name}.py`
- Wrapper functions: `sanitize_module_name(agent_name)` → `{module_name}_assistant`
- Main.py imports: `sanitize_module_name(orchestrator_name)` → `from agents.{module_name}`

This ensures:
- Consistent naming across all generated files
- No import errors due to mismatched module names
- Proper Python module naming (no special characters, no leading digits)

### **Role Metadata Preservation**
Role metadata flows through multiple layers:
1. **UI** → Sets `role` and `agentRole` in workflow configuration
2. **Database** → Stored in `workflow.configuration.agents[]` (lightweight references)
3. **Agent Resolution** → Preserves role when loading full agent configs
4. **Code Generation** → Manually enriches agents dicts with role for main.py
5. **Orchestrator Detection** → Finds orchestrator by checking `role` or `agentRole`

### **Orchestrator Tool Selection**
The orchestrator agent gets wrapper tools automatically added to `selected_tools`:
```python
# Create modified config with wrapper tools
modified_config = AgentConfig(
    ...
    selected_tools=list(agent_config.selected_tools) + wrapper_tool_names,
    ...
)
```

This ensures the orchestrator's generated code imports and uses the wrapper tools.

## Summary

✅ **Orchestrator selection is fully implemented**:
- UI allows manual selection via "Mark as Orchestrator" button
- Automatic assignment for first agent
- Role metadata stored and preserved through code generation
- Backend correctly detects orchestrator by role
- Code generation follows documented structure

✅ **Code structure matches documentation**:
- All agents in `agents/` directory
- Wrapper tools in `tools/tools.py`
- Main.py runs orchestrator agent
- Consistent module naming throughout
- Orchestrator imports and uses wrapper tools

✅ **All components working together**:
- UI sets role metadata
- Backend preserves role metadata
- Code generator uses role metadata to find orchestrator
- Generated code structure is correct and consistent


# How to Select the Orchestrator in Agent as Tools Pattern

## Overview

In the **Agent as Tools** pattern, one agent serves as the **orchestrator** that coordinates specialized agents (tool agents). This guide explains how the orchestrator is selected and managed.

## Selection Methods

### 1. **Automatic Assignment (Default)**

When creating a new Agent as Tools workflow:

#### **First Agent = Orchestrator**
- The **first agent** you add automatically becomes the orchestrator
- If no role is explicitly set, the first agent (index 0) defaults to orchestrator
- All subsequent agents default to "tool" agents

**Code Location:**
```javascript
// frontend/src/components/AgentBuilder/AgentBuilder.js (lines 904-921)
let agentRole = 'tool'; // Default for multi-agent
if (isAgentAsTools) {
  if (idx === -1) {
    // New agent: check if we already have an orchestrator
    const hasOrchestrator = existingAgents.some(a => {
      const role = a?.role || a?.agentRole;
      return role === 'orchestrator';
    });
    agentRole = hasOrchestrator ? 'tool' : 'orchestrator';  // First = orchestrator
  } else if (idx === 0 && !existingAgents[0]?.role) {
    agentRole = 'orchestrator';  // First agent = orchestrator
  }
}
```

### 2. **Manual Selection via UI**

You can manually change which agent is the orchestrator:

#### **In Workflow Details Modal**

1. **View Workflow**: Open the workflow details modal
2. **Find "Agent as Tools" Section**: Navigate to the "Tool Agents" section
3. **Click "Mark as Orchestrator"**: On any tool agent, click the purple "Mark as Orchestrator" button
4. **Automatic Switch**: The selected agent becomes orchestrator, and the current orchestrator is demoted to a tool agent

**UI Location:**
```
Workflow Details Modal
  └── Pattern: Agent as Tools
      └── Tool Agents Section
          └── [Agent Card]
              └── "Mark as Orchestrator" button (purple)
```

**Code Location:**
```javascript
// frontend/src/components/workflows/WorkflowDetailsModal.js (lines 406-462)
const handleMarkAsOrchestrator = async (agent, agentIndex) => {
  // Update all agents: mark selected agent as orchestrator, all others as tool agents
  const updatedAgents = agents.map((a, idx) => {
    if (idx === agentIndex) {
      updatedAgent.role = 'orchestrator';
      updatedAgent.agentRole = 'orchestrator';
    } else {
      updatedAgent.role = 'tool';
      updatedAgent.agentRole = 'tool';
    }
    return updatedAgent;
  });
  
  // Update workflow configuration
  await workflowService.updateWorkflow(workflow.workflow_id, {
    configuration: { agents: updatedAgents }
  });
};
```

## How Role is Stored

The orchestrator role is stored in **two fields** for backward compatibility:

```javascript
{
  id: "agent_123",
  name: "My Agent",
  description: "Agent description",
  role: "orchestrator",        // Primary field
  agentRole: "orchestrator"    // Backward compatibility field
}
```

**Possible Values:**
- `"orchestrator"` - The agent that coordinates other agents
- `"tool"` - A specialized agent that can be used as a tool by the orchestrator

**Storage Location:**
- Stored in `workflow.configuration.agents[]` array
- Each agent has `role` and `agentRole` fields
- Also stored in agent's lightweight reference in workflow

## Backend Selection Logic

The backend code generator determines the orchestrator using this priority:

1. **Check `role` field** in agent metadata
2. **Check `agentRole` field** (backward compatibility)
3. **Fallback to index position** (first agent = orchestrator)

**Code Location:**
```python
# backend/src/services/strands_code_generator_v2.py (lines 145-167)
for index, (agent_data, agent_config) in enumerate(zip(agents_list, workflow_config.agents)):
    # Check role metadata from original workflow_data (role or agentRole field)
    role = agent_data.get('role') or agent_data.get('agentRole') or (index == 0 and 'orchestrator' or 'tool')
    
    if role == 'orchestrator':
        if orchestrator_config is None:
            orchestrator_config = agent_config
            orchestrator_index = index
```

## Visual Indicator in UI

### **Orchestrator Agent**
- **Badge**: Purple "Orchestrator" badge
- **Section**: Separate "Orchestrator Agent" section (required)
- **Icon**: Purple background with coordinator icon
- **Status**: Shows "1 configured" in header

### **Tool Agents**
- **Badge**: Gray "Tool Agent" badge
- **Section**: "Agent as Tools" section
- **Icon**: Gray background
- **Action Button**: "Mark as Orchestrator" button available

## Step-by-Step: Changing Orchestrator

### Method 1: Via Workflow Details Modal

1. **Open Workflow Details**
   - Click on a workflow in the workflows list
   - Workflow details modal opens

2. **Navigate to Agent as Tools Section**
   - Scroll to "Pattern Information" section
   - Verify pattern is "Agent as Tools"

3. **Find Tool Agents Section**
   - Scroll to "Agent as Tools" section
   - View list of tool agents

4. **Click "Mark as Orchestrator"**
   - On any tool agent card, click the purple "Mark as Orchestrator" button
   - The system automatically:
     - Promotes selected agent to orchestrator
     - Demotes current orchestrator to tool agent
     - Updates workflow configuration
     - Refreshes the UI

### Method 2: Via Agent Builder (During Creation)

When creating/editing an agent:

1. **Create First Agent**
   - First agent automatically becomes orchestrator
   - Role is set automatically: `role: "orchestrator"`

2. **Add Second Agent**
   - Second agent automatically becomes tool agent
   - Role is set automatically: `role: "tool"`

3. **Change During Edit**
   - If you edit the first agent and there are other agents, it keeps its orchestrator role
   - If you want to change orchestrator, use Method 1 above

## Rules and Constraints

### ✅ **Only One Orchestrator**
- Agent as Tools pattern requires **exactly one orchestrator**
- If you mark a new agent as orchestrator, the previous one is automatically demoted

### ✅ **At Least One Tool Agent**
- Agent as Tools pattern requires **at least one tool agent**
- The orchestrator needs tools to delegate to

### ✅ **Role Persistence**
- Once set, roles persist in workflow configuration
- Roles are saved to database when workflow is saved
- Roles are used during code generation

## Code Generation Impact

### **Orchestrator Agent**
```python
# agents/orchestrator_agent.py
from tools.tools import specialized_agent_1_assistant, specialized_agent_2_assistant

def create_agent(tools=None):
    agent_tools = [
        'specialized_agent_1_assistant',  # Wrapper tools imported
        'specialized_agent_2_assistant',
        # ... other tools
    ]
    return Agent(...)
```

### **Tool Agents**
```python
# agents/specialized_agent_1.py
def create_agent(tools=None):
    agent_tools = [
        'web_search',  # Regular tools
        # ... no wrapper tools
    ]
    return Agent(...)
```

### **Wrapper Tools**
```python
# tools/tools.py
@tool
def specialized_agent_1_assistant(query: str) -> str:
    from agents.specialized_agent_1 import specialized_agent_1_agent
    response = specialized_agent_1_agent(query)
    return response.message
```

## Troubleshooting

### ❌ **No Orchestrator Found**
- **Error**: "No orchestrator agent found in workflow"
- **Solution**: Ensure at least one agent has `role: "orchestrator"` or `agentRole: "orchestrator"`

### ❌ **Multiple Orchestrators**
- **Warning**: "Multiple orchestrators found, using first one"
- **Solution**: Ensure only one agent has orchestrator role. Use "Mark as Orchestrator" to switch.

### ❌ **Orchestrator Not Switching**
- **Check**: Verify workflow is saved after clicking "Mark as Orchestrator"
- **Check**: Ensure workflow has Agent as Tools topology selected
- **Check**: Refresh the workflow details modal

## Summary

| Method | When to Use | How It Works |
|--------|-------------|--------------|
| **Automatic** | Creating new workflow | First agent becomes orchestrator automatically |
| **UI Button** | Changing orchestrator | Click "Mark as Orchestrator" on any tool agent |
| **Manual Edit** | Programmatic changes | Set `role: "orchestrator"` in agent metadata |

## Best Practices

1. ✅ **Clear Naming**: Name your orchestrator agent clearly (e.g., "Orchestrator", "Coordinator", "Manager")
2. ✅ **Tool Agent Names**: Name tool agents by their specialty (e.g., "Search Agent", "Writing Agent")
3. ✅ **Set Explicitly**: Use "Mark as Orchestrator" button to make your choice explicit
4. ✅ **Verify Role**: Check the role badge in workflow details to confirm orchestrator selection
5. ✅ **Test After Change**: After changing orchestrator, download code to verify wrapper tools are generated correctly


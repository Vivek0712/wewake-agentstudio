// Workflow Status Types
export const WORKFLOW_STATUS = {
  DRAFT: 'draft',
  PUBLISHED: 'published',
  PRIVATE: 'private'
};

// Flow Types
export const FLOW_TYPE = {
  SINGLE_AGENT: 'single-agent',
  MULTI_AGENT: 'multi-agent'
};

// Multi-Agent Topology Types
export const TOPOLOGY_TYPE = {
  AGENT_AS_TOOLS: 'agent-as-tools',
  SWARM: 'swarm',
  GRAPH: 'graph',
  WORKFLOW: 'workflow'
};

// Workflow Configuration Structure
export const createWorkflowConfig = () => ({
  flowType: null,
  topology: null,
  agents: [],
  connections: [],
  settings: {}
});

// Default Workflow
export const createDefaultWorkflow = (name = 'Untitled Workflow') => ({
  name,
  description: '',
  status: WORKFLOW_STATUS.DRAFT,
  configuration: createWorkflowConfig()
});

// Topology Descriptions
export const TOPOLOGY_DESCRIPTIONS = {
  [TOPOLOGY_TYPE.AGENT_AS_TOOLS]: 'Orchestrator agent coordinates specialized tool agents. Perfect for complex workflows where agents serve as intelligent tools.',
  [TOPOLOGY_TYPE.SWARM]: 'Multiple agents collaborate dynamically without central control',
  [TOPOLOGY_TYPE.GRAPH]: 'Agents connected in a directed graph structure with conditional branching',
  [TOPOLOGY_TYPE.WORKFLOW]: 'Sequential or parallel agent execution pipeline'
}; 
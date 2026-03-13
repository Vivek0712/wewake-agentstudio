import React, { useState } from 'react';
import Button from '../ui/Button';
import Modal from '../ui/Modal';
import { Input } from '../ui/Input';
import { FLOW_TYPE, TOPOLOGY_TYPE, TOPOLOGY_DESCRIPTIONS } from '../../types/workflow';
import AgentBuilder from '../AgentBuilder/AgentBuilder';
import AgentSelectionModal from './AgentSelectionModal';

export default function WorkflowCreationModal({ isOpen, onClose, onCreateWorkflow }) {
  const [step, setStep] = useState(1);
  const [workflowData, setWorkflowData] = useState({
    name: '',
    description: '',
    workflowType: null, // 'single_agent' or 'multi_agent' - explicit user choice
    topology: null, // Pattern/topology for multi-agent workflows
    agentData: null // Store agent data for single agent workflows
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [showAgentBuilder, setShowAgentBuilder] = useState(false);
  // AgentSelectionModal is no longer used for single agent workflows
  // but kept for potential future multi-agent use
  const [showAgentSelection, setShowAgentSelection] = useState(false);
  const [createdWorkflowId, setCreatedWorkflowId] = useState(null);

  const handleNext = () => {
    if (step === 1 && !workflowData.name.trim()) {
      setError('Please enter a workflow name');
      return;
    }
    setError('');
    setStep(step + 1);
  };

  const handleBack = () => {
    setError('');
    setStep(step - 1);
  };

  const handleCreateWorkflow = async (overrides = {}) => {
    setIsLoading(true);
    setError('');

    try {
      // Get the explicit workflow type and topology from user choices
      const workflowType = overrides.workflowType ?? workflowData.workflowType;
      const topology = overrides.topology ?? workflowData.topology;
      const agentData = overrides.agentData ?? workflowData.agentData;
      
      // Determine if this is single-agent or multi-agent based on explicit choice
      const isSingleAgent = workflowType === 'single_agent';
      const isMultiAgent = workflowType === 'multi_agent';
      
      // For single-agent workflows, always include at least one agent (placeholder if no agentData)
      // For multi-agent workflows, start with empty agents array (agents will be added later)
      const agents = isSingleAgent 
        ? (agentData ? [agentData] : [{
            name: 'Untitled Agent',
            description: 'Agent to be configured',
            modelProvider: 'bedrock',
            modelId: 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            systemPrompt: 'You are a helpful AI assistant.',
            selectedTools: [],
            toolConfigurations: {},
            customTools: [],
            mcp: { enabled: false, clients: [] },
            memory: { enabled: false }
          }])
        : [];

      const workflowConfig = {
        name: overrides.name ?? workflowData.name,
        description: overrides.description ?? workflowData.description,
        status: 'private', // New workflows start as private (MVP: no draft status)
        type: workflowType, // Explicitly set the type based on user choice
        configuration: {
          flowType: isSingleAgent ? 'single-agent' : 'multi-agent', // Map to flowType format
          topology: topology, // Set the pattern/topology chosen by user
          agents,
          connections: [],
          settings: {}
        }
      };

      const result = await onCreateWorkflow(workflowConfig);
      
      // Store the created workflow ID
      if (result && result.workflow_id) {
        setCreatedWorkflowId(result.workflow_id);
      }
      
      // Reset form and close all modals
      setWorkflowData({
        name: '',
        description: '',
        workflowType: null,
        topology: null,
        agentData: null
      });
      setStep(1);
      setShowAgentBuilder(false);
      setShowAgentSelection(false);
      setCreatedWorkflowId(null);
      setError('');
      onClose();
    } catch (error) {
      setError(error.message || 'Failed to create workflow');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTopologySelect = async (topology) => {
    // Immediately create workflow when a topology is selected
    if (isLoading) return;
    
    setIsLoading(true);
    setError('');
    
    try {
      // Update the workflow data with the topology
      const updatedWorkflowData = { ...workflowData, topology };
      setWorkflowData(updatedWorkflowData);
      
      // Create workflow with explicit multi_agent type and topology
      const workflowConfig = {
        name: workflowData.name,
        description: workflowData.description,
        status: 'private',
        type: 'multi_agent',
        configuration: {
          flowType: 'multi-agent',
          topology: topology,
          agents: [],
          connections: [],
          settings: {}
        }
      };

      const result = await onCreateWorkflow(workflowConfig);
      
      // Store the created workflow ID and open agent builder
      if (result && result.workflow_id) {
        setCreatedWorkflowId(result.workflow_id);
        // Open agent builder to add first agent
        setShowAgentBuilder(true);
      }
    } catch (error) {
      setError(error.message || 'Failed to create workflow');
    } finally {
      setIsLoading(false);
    }
  };

  const handleClose = () => {
    setStep(1);
    setWorkflowData({
      name: '',
      description: '',
      workflowType: null,
      topology: null,
      agentData: null
    });
    setCreatedWorkflowId(null);
    setError('');
    onClose();
  };

  const handleAgentBuilderClose = () => {
    setShowAgentBuilder(false);
    // Reset the workflow data if user closes without saving
    setWorkflowData({
      name: '',
      description: '',
      workflowType: null,
      topology: null,
      agentData: null
    });
    setStep(1);
  };

  const handleAgentBuilderSave = async (payload) => {
    // payload may be a workflow (from AgentBuilder onSave) or an agent data object
    if (payload && payload.workflow_id) {
      // Saved via AgentBuilder; close everything and reset
      setShowAgentBuilder(false);
      setShowAgentSelection(false);
      setWorkflowData({ name: '', description: '', workflowType: null, topology: null, agentData: null });
      setCreatedWorkflowId(null);
      setStep(1);
      onClose();
      return;
    }

    // Fallback: if only agent data provided, store it
    setWorkflowData(prev => ({ ...prev, agentData: payload }));
  };

  const handleSingleAgentSelect = async () => {
    // Mark choice in local state - explicitly set as single_agent
    setWorkflowData(prev => ({ 
      ...prev, 
      workflowType: 'single_agent', // Explicit user choice
      topology: null 
    }));

    // Immediately create an empty single-agent workflow and close modal
    await handleCreateWorkflow({ workflowType: 'single_agent', topology: null, agentData: null });
  };

  const handleMultiAgentSelect = () => {
    setWorkflowData(prev => ({ 
      ...prev, 
      workflowType: 'multi_agent' // Explicit user choice
    }));
  };

  const handleAgentSelected = (agentData) => {
    setWorkflowData(prev => ({ ...prev, agentData }));
    setShowAgentSelection(false);
    // Automatically proceed to create workflow with selected agent
    handleCreateWorkflow();
  };

  const handleCreateFromStep2 = async () => {
    // Require a selection first
    if (!workflowData.workflowType) {
      return;
    }

    // For multi-agent, proceed to topology selection (step 3)
    if (workflowData.workflowType === 'multi_agent') {
      setStep(3);
      return;
    }

    // Single agent workflows are handled directly in handleSingleAgentSelect
    // This function now only handles multi-agent workflows
  };

  const renderStep1 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-2xl font-bold text-white mb-2">Name Your Agentic Workflow</h3>
        <p className="text-gray-300">Give your workflow a descriptive name and optional description</p>
      </div>

      <Input
        label="Workflow Name"
        type="text"
        value={workflowData.name}
        onChange={(e) => setWorkflowData(prev => ({ ...prev, name: e.target.value }))}
        placeholder="e.g., Customer Support Automation"
        required
        disabled={isLoading}
      />

      <div>
        <label className="block text-sm font-semibold text-gray-300 mb-2">
          Description (Optional)
        </label>
        <textarea
          value={workflowData.description}
          onChange={(e) => setWorkflowData(prev => ({ ...prev, description: e.target.value }))}
          placeholder="Brief description of what this workflow does..."
          disabled={isLoading}
          rows={3}
          className="w-full px-4 py-3 rounded-lg border-2 border-gray-600 bg-gray-800 text-white focus:border-cyan-500 focus:bg-gray-700 transition-all duration-200 outline-none"
        />
      </div>

      <div className="flex space-x-4 pt-4">
        <Button
          type="button"
          variant="ghost"
          onClick={handleClose}
          disabled={isLoading}
          className="flex-1"
        >
          Cancel
        </Button>
        <Button
          type="button"
          variant="primary"
          onClick={handleNext}
          disabled={isLoading}
          className="flex-1"
        >
          Next: Choose Flow Type
        </Button>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-2xl font-bold text-white mb-2">Choose Your Workflow Type</h3>
        <p className="text-gray-300">Select Single Agent to directly create your agent, or Multi-Agent for complex workflows</p>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {/* Single Agent Option */}
        <div 
          className={`p-6 rounded-xl border-2 cursor-pointer transition-all ${
            workflowData.workflowType === 'single_agent'
              ? 'border-cyan-500 bg-cyan-900/20'
              : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
          }`}
          onClick={handleSingleAgentSelect}
        >
          <div className="flex items-center space-x-4">
            <div className="text-3xl">🤖</div>
            <div className="flex-1">
              <h4 className="text-lg font-semibold text-white">Single Agent</h4>
              <p className="text-gray-300">One intelligent agent handles the entire workflow</p>
              <div className="mt-2 text-sm text-gray-400">
                • Directly opens Agent Builder to create your agent
                • No complex workflow orchestration needed
              </div>
            </div>
            <div className={`w-5 h-5 rounded-full border-2 ${
              workflowData.workflowType === 'single_agent'
                ? 'border-cyan-500 bg-cyan-500'
                : 'border-gray-500'
            }`}>
              {workflowData.workflowType === 'single_agent' && (
                <div className="w-full h-full rounded-full bg-white scale-50"></div>
              )}
            </div>
          </div>
        </div>

        {/* Multi-Agent Option */}
        <div 
          className={`p-6 rounded-xl border-2 cursor-pointer transition-all ${
            workflowData.workflowType === 'multi_agent'
              ? 'border-cyan-500 bg-cyan-900/20'
              : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
          }`}
          onClick={handleMultiAgentSelect}
        >
          <div className="flex items-center space-x-4">
            <div className="text-3xl">🤖🤖🤖</div>
            <div className="flex-1">
              <h4 className="text-lg font-semibold text-white">Multi-Agent</h4>
              <p className="text-gray-300">Multiple agents collaborate to complete tasks</p>
              <div className="mt-2 text-sm text-gray-400">
                • Visual flow editor with drag-and-drop interface
              </div>
            </div>
            <div className={`w-5 h-5 rounded-full border-2 ${
              workflowData.workflowType === 'multi_agent'
                ? 'border-cyan-500 bg-cyan-500'
                : 'border-gray-500'
            }`}>
              {workflowData.workflowType === 'multi_agent' && (
                <div className="w-full h-full rounded-full bg-white scale-50"></div>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="flex space-x-4 pt-4">
        <Button
          type="button"
          variant="ghost"
          onClick={handleBack}
          disabled={isLoading}
          className="flex-1"
        >
          Back
        </Button>
        <Button
          type="button"
          variant="ghost"
          onClick={handleClose}
          disabled={isLoading}
          className="flex-1"
        >
          Cancel
        </Button>
        <Button
          type="button"
          variant="primary"
          onClick={handleCreateFromStep2}
          disabled={isLoading || workflowData.workflowType !== 'multi_agent'}
          loading={isLoading}
          className="flex-1"
        >
          Next: Select Topology
        </Button>
      </div>
    </div>
  );

  const renderStep3 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-2xl font-bold text-white mb-2">Select Multi-Agent Topology</h3>
        <p className="text-gray-300">Choose how your agents will interact and collaborate</p>
      </div>

      <div className="grid grid-cols-1 gap-3">
        {/* Agent as Tools Pattern */}
        <div
          className={`p-4 rounded-lg border cursor-pointer transition-all ${
            workflowData.topology === TOPOLOGY_TYPE.AGENT_AS_TOOLS
              ? 'border-cyan-500 bg-cyan-900/20'
              : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
          }`}
          onClick={() => handleTopologySelect(TOPOLOGY_TYPE.AGENT_AS_TOOLS)}
        >
          <div className="flex items-center justify-between">
            <div>
              <div className="font-medium text-white capitalize flex items-center gap-2">
                <span>🎯</span>
                Agent as Tools
                <span className="text-xs bg-purple-600 text-purple-200 px-2 py-0.5 rounded">Recommended</span>
              </div>
              <div className="text-sm text-gray-300 mt-1">
                {TOPOLOGY_DESCRIPTIONS[TOPOLOGY_TYPE.AGENT_AS_TOOLS]}
              </div>
              <div className="text-xs text-gray-400 mt-2 space-y-1">
                <div>• One orchestrator agent (required)</div>
                <div>• Multiple tool agents (at least 1 required)</div>
                <div>• Orchestrator delegates tasks to tool agents</div>
              </div>
            </div>
            <div className={`w-4 h-4 rounded-full border-2 ${
              workflowData.topology === TOPOLOGY_TYPE.AGENT_AS_TOOLS
                ? 'border-cyan-500 bg-cyan-500'
                : 'border-gray-500'
            }`}></div>
          </div>
        </div>

        {/* Swarm Pattern */}
        <div
          className={`p-4 rounded-lg border cursor-pointer transition-all ${
            workflowData.topology === TOPOLOGY_TYPE.SWARM
              ? 'border-cyan-500 bg-cyan-900/20'
              : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
          }`}
          onClick={() => handleTopologySelect(TOPOLOGY_TYPE.SWARM)}
        >
          <div className="flex items-center justify-between">
            <div>
              <div className="font-medium text-white capitalize flex items-center gap-2">
                <span>🐝</span>
                Swarm
              </div>
              <div className="text-sm text-gray-300 mt-1">
                {TOPOLOGY_DESCRIPTIONS[TOPOLOGY_TYPE.SWARM]}
              </div>
              <div className="text-xs text-gray-400 mt-2 space-y-1">
                <div>• All agents are collaborators</div>
                <div>• Configure entry point agent</div>
                <div>• Automatic handoffs between agents</div>
              </div>
            </div>
            <div className={`w-4 h-4 rounded-full border-2 ${
              workflowData.topology === TOPOLOGY_TYPE.SWARM
                ? 'border-cyan-500 bg-cyan-500'
                : 'border-gray-500'
            }`}></div>
          </div>
        </div>
      </div>

      <div className="flex space-x-4 pt-4">
        <Button
          type="button"
          variant="ghost"
          onClick={handleBack}
          disabled={isLoading}
          className="flex-1"
        >
          Back
        </Button>
        <Button
          type="button"
          variant="primary"
          onClick={() => workflowData.topology && handleTopologySelect(workflowData.topology)}
          disabled={isLoading || !workflowData.topology}
          loading={isLoading}
          className="flex-1"
        >
          Create Now
        </Button>
      </div>
    </div>
  );

  return (
    <>
      <Modal 
        isOpen={isOpen && !showAgentBuilder} 
        onClose={handleClose} 
        title={`Create New Workflow - Step ${step} of ${workflowData.workflowType === 'multi_agent' ? 3 : 2}`}
        size="large"
      >
        {error && (
          <div className="bg-red-900/20 border border-red-600 text-red-300 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {step === 1 && renderStep1()}
        {step === 2 && renderStep2()}
        {step === 3 && renderStep3()}
      </Modal>

      {/* Agent Selection Modal */}
      <AgentSelectionModal
        isOpen={showAgentSelection}
        onClose={() => setShowAgentSelection(false)}
        onSelect={handleAgentSelected}
        workflowId={createdWorkflowId}
        workflow={{
          name: workflowData.name,
          description: workflowData.description,
          configuration: {
            flowType: workflowData.workflowType === 'single_agent' ? 'single-agent' : 'multi-agent',
            topology: workflowData.topology
          }
        }}
      />

      {/* Agent Builder Modal for Single Agent Workflow Creation */}
      <AgentBuilder
        isOpen={showAgentBuilder}
        onClose={handleAgentBuilderClose}
        onSave={handleAgentBuilderSave}
        initialAgent={{
          name: workflowData.name,
          description: workflowData.description
        }}
        workflowId={createdWorkflowId}
        workflow={{
          configuration: {
            flowType: workflowData.workflowType === 'single_agent' ? 'single-agent' : 'multi-agent',
            topology: workflowData.topology
          },
          name: workflowData.name,
          description: workflowData.description
        }}
      />
    </>
  );
} 
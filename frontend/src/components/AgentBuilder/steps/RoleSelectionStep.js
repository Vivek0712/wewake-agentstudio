import React, { useState, useEffect } from 'react';
import Button from '../../ui/Button';
import { TOPOLOGY_TYPE, TOPOLOGY_DESCRIPTIONS } from '../../../types/workflow';

/**
 * RoleSelectionStep - Step for selecting agent role in multi-agent workflows
 * 
 * This step appears only for multi-agent workflows and allows users to:
 * - Select agent role (orchestrator vs tool agent for Agent as Tools pattern)
 * - See pattern-specific requirements
 * - Understand role implications
 */
const RoleSelectionStep = ({ agentData, updateAgentData, errors = {}, workflow }) => {
  const workflowType = workflow?.type || 'single_agent';
  const topology = workflow?.configuration?.topology || null;
  const isMultiAgent = workflowType === 'multi_agent';
  const isAgentAsTools = topology === TOPOLOGY_TYPE.AGENT_AS_TOOLS;
  
  // Get existing agents to check if orchestrator already exists
  const existingAgents = workflow?.configuration?.agents || [];
  const hasOrchestrator = existingAgents.some(a => {
    const role = a?.role || a?.agentRole;
    return role === 'orchestrator';
  });
  
  // Determine default role based on pattern and existing agents
  const defaultRole = isAgentAsTools 
    ? (hasOrchestrator ? 'tool' : 'orchestrator')
    : 'agent'; // For other patterns, just 'agent'
  
  const [selectedRole, setSelectedRole] = useState(agentData?.role || agentData?.agentRole || defaultRole);
  
  useEffect(() => {
    // Update agentData when role changes
    if (selectedRole && selectedRole !== (agentData?.role || agentData?.agentRole)) {
      updateAgentData({
        ...agentData,
        role: selectedRole,
        agentRole: selectedRole // Also set for backward compatibility
      });
    }
  }, [selectedRole, agentData, updateAgentData]);
  
  // If not multi-agent, don't show this step
  if (!isMultiAgent) {
    return null;
  }
  
  // For Agent as Tools pattern, show role selection
  if (isAgentAsTools) {
    return (
      <div className="space-y-6">
        <div className="bg-gradient-to-r from-purple-900/30 to-cyan-900/30 border border-purple-700 rounded-lg p-4">
          <div className="flex items-start gap-3 mb-4">
            <div className="text-2xl">{TOPOLOGY_DESCRIPTIONS[TOPOLOGY_TYPE.AGENT_AS_TOOLS] ? '🎯' : '🔗'}</div>
            <div className="flex-1">
              <h3 className="text-white font-semibold mb-2">Agent as Tools Pattern</h3>
              <p className="text-gray-300 text-sm mb-3">
                In this pattern, one agent serves as the orchestrator that coordinates specialized tool agents.
              </p>
              <div className="text-xs text-gray-400 space-y-1">
                <div>• <strong>Orchestrator</strong>: Coordinates workflow and delegates tasks to tool agents</div>
                <div>• <strong>Tool Agent</strong>: Specialized agent that performs specific tasks when called by orchestrator</div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-3">
              Select Agent Role <span className="text-red-400">*</span>
            </label>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Orchestrator Option */}
              <div
                onClick={() => !hasOrchestrator && setSelectedRole('orchestrator')}
                className={`relative p-4 rounded-lg border-2 cursor-pointer transition-all ${
                  selectedRole === 'orchestrator'
                    ? 'border-purple-500 bg-purple-900/20'
                    : hasOrchestrator
                    ? 'border-gray-600 bg-gray-800/50 opacity-50 cursor-not-allowed'
                    : 'border-gray-700 bg-gray-800/30 hover:border-gray-600'
                }`}
              >
                {hasOrchestrator && selectedRole !== 'orchestrator' && (
                  <div className="absolute top-2 right-2 bg-yellow-900/50 text-yellow-300 px-2 py-1 rounded text-xs">
                    Already Set
                  </div>
                )}
                <div className="flex items-start gap-3">
                  <div className="text-2xl">🎯</div>
                  <div className="flex-1">
                    <div className="text-white font-semibold mb-1">Orchestrator</div>
                    <div className="text-gray-400 text-xs mb-2">
                      Coordinates workflow and delegates tasks to tool agents
                    </div>
                    <div className="text-xs text-gray-500 space-y-1">
                      <div>• Required: 1 orchestrator per workflow</div>
                      <div>• Has access to all tool agents as tools</div>
                      <div>• Makes routing decisions</div>
                    </div>
                  </div>
                </div>
                {selectedRole === 'orchestrator' && (
                  <div className="mt-3 pt-3 border-t border-purple-700">
                    <div className="text-xs text-purple-300">
                      ✓ Selected as orchestrator
                    </div>
                  </div>
                )}
              </div>
              
              {/* Tool Agent Option */}
              <div
                onClick={() => setSelectedRole('tool')}
                className={`relative p-4 rounded-lg border-2 cursor-pointer transition-all ${
                  selectedRole === 'tool'
                    ? 'border-cyan-500 bg-cyan-900/20'
                    : 'border-gray-700 bg-gray-800/30 hover:border-gray-600'
                }`}
              >
                <div className="flex items-start gap-3">
                  <div className="text-2xl">🛠️</div>
                  <div className="flex-1">
                    <div className="text-white font-semibold mb-1">Tool Agent</div>
                    <div className="text-gray-400 text-xs mb-2">
                      Specialized agent used as a tool by the orchestrator
                    </div>
                    <div className="text-xs text-gray-500 space-y-1">
                      <div>• Required: At least 1 tool agent</div>
                      <div>• Focused on specific domain/task</div>
                      <div>• Called by orchestrator as needed</div>
                    </div>
                  </div>
                </div>
                {selectedRole === 'tool' && (
                  <div className="mt-3 pt-3 border-t border-cyan-700">
                    <div className="text-xs text-cyan-300">
                      ✓ Selected as tool agent
                    </div>
                  </div>
                )}
              </div>
            </div>
            
            {hasOrchestrator && selectedRole === 'orchestrator' && (
              <div className="mt-3 p-3 bg-yellow-900/20 border border-yellow-700 rounded-lg">
                <div className="text-xs text-yellow-300">
                  ⚠️ Warning: An orchestrator already exists. Selecting this will change the existing orchestrator to a tool agent.
                </div>
              </div>
            )}
          </div>
          
          {/* Role-specific guidance */}
          {selectedRole === 'orchestrator' && (
            <div className="bg-purple-900/20 border border-purple-700 rounded-lg p-4">
              <div className="text-sm text-purple-300 font-semibold mb-2">Orchestrator Configuration Tips</div>
              <ul className="text-xs text-gray-300 space-y-1 list-disc list-inside">
                <li>Write a system prompt that explains the orchestrator's role in coordinating tool agents</li>
                <li>Mention the available tool agents in your system prompt</li>
                <li>Orchestrator will automatically have access to all tool agents as tools</li>
                <li>Focus on routing and coordination logic</li>
              </ul>
            </div>
          )}
          
          {selectedRole === 'tool' && (
            <div className="bg-cyan-900/20 border border-cyan-700 rounded-lg p-4">
              <div className="text-sm text-cyan-300 font-semibold mb-2">Tool Agent Configuration Tips</div>
              <ul className="text-xs text-gray-300 space-y-1 list-disc list-inside">
                <li>Write a focused system prompt for your specific domain</li>
                <li>Tool agents should be specialized and single-purpose</li>
                <li>You can add custom tools specific to this agent's domain</li>
                <li>The orchestrator will call this agent when relevant</li>
              </ul>
            </div>
          )}
        </div>
        
        {errors.role && (
          <div className="text-red-400 text-sm">{errors.role}</div>
        )}
      </div>
    );
  }
  
  // For other multi-agent patterns (swarm, graph, workflow), just show info
  return (
    <div className="space-y-4">
      <div className="bg-gradient-to-r from-purple-900/30 to-cyan-900/30 border border-purple-700 rounded-lg p-4">
        <div className="flex items-start gap-3">
          <div className="text-2xl">🔗</div>
          <div className="flex-1">
            <h3 className="text-white font-semibold mb-2">Multi-Agent Workflow</h3>
            <p className="text-gray-300 text-sm">
              {topology ? TOPOLOGY_DESCRIPTIONS[topology] || 'Multiple agents working together' : 'Multiple agents working together'}
            </p>
          </div>
        </div>
      </div>
      
      <div className="text-gray-400 text-sm">
        All agents in this workflow will collaborate based on the selected pattern.
      </div>
    </div>
  );
};

export default RoleSelectionStep;


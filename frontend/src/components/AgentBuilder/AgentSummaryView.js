import React from 'react';
import Modal from '../ui/Modal';

// Import step components for read-only display
import AgentIdentityStep from './steps/AgentIdentityStep';
import ModelProviderStep from './steps/ModelProviderStep';
import ModelCapabilitiesStep from './steps/ModelCapabilitiesStep';
import ToolsStep from './steps/ToolsStep';
import RuntimeStep from './steps/RuntimeStep';
import MemoryStep from './steps/MemoryStep';
import SystemPromptStep from './steps/SystemPromptStep';
import SaveStep from './steps/SaveStep';

const SUMMARY_SECTIONS = [
  { id: 'identity', name: 'Agent Identity', component: AgentIdentityStep },
  { id: 'model', name: 'Model Provider', component: ModelProviderStep },
  { id: 'capabilities', name: 'Model Capabilities', component: ModelCapabilitiesStep },
  { id: 'tools', name: 'Tools', component: ToolsStep },
  { id: 'mcp', name: 'MCP Configuration', component: RuntimeStep },
  { id: 'memory', name: 'Memory Configuration', component: MemoryStep },
  { id: 'systemPrompt', name: 'System Prompt', component: SystemPromptStep },
  { id: 'save', name: 'Summary', component: SaveStep }
];

const AgentSummaryView = ({ isOpen, onClose, agentData, agentName }) => {
  // Create a read-only version of agentData
  const readOnlyAgentData = {
    ...agentData,
    // Ensure we have a name
    name: agentName || agentData?.name || 'Agent',
    // Add any missing default values that the steps might expect
    description: agentData?.description || '',
    purpose: agentData?.purpose || '',
    hints: agentData?.hints || '',
    modelProvider: agentData?.modelProvider || 'bedrock',
    modelId: agentData?.modelId || 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    region: agentData?.region || 'us-west-2',
    temperature: agentData?.temperature || 0.7,
    maxTokens: agentData?.maxTokens || 4096,
    topP: agentData?.topP || 0.8,
    streaming: agentData?.streaming || true,
    selectedTools: agentData?.selectedTools || [],
    systemPrompt: agentData?.systemPrompt || '',
    modelCapabilities: agentData?.modelCapabilities || {
      streaming: false,
      guardrails: { enabled: false },
      promptCaching: { enabled: false },
      toolCaching: { enabled: false },
      reasoning: { enabled: false },
      multimodal: { enabled: false }
    },
    sessionManager: agentData?.sessionManager || { enabled: false },
    stateManager: agentData?.stateManager || { enabled: false },
    hooks: agentData?.hooks || { enabled: false }
  };

  // Dummy handlers for read-only mode
  const readOnlyHandlers = {
    setAgentData: () => {},
    updateAgentData: () => {},
    setValidationErrors: () => {},
    onNext: () => {},
    onPrev: () => {},
    validateStep: () => true
  };

  if (!isOpen) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="xl" title={`Agent Summary - ${readOnlyAgentData.name}`}>
      <div className="space-y-6">
        {/* Header with read-only indicator */}
        <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
            <span className="text-blue-800 dark:text-blue-200 font-medium text-sm">
              Read-Only View
            </span>
          </div>
          <p className="text-blue-700 dark:text-blue-300 text-sm mt-1">
            This is a summary view of the agent configuration. No changes can be made.
          </p>
        </div>

        {/* Agent Summary Sections */}
        <div className="space-y-6">
          {SUMMARY_SECTIONS.map((section, index) => {
            const StepComponent = section.component;
            
            return (
              <div key={section.id} className="bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-4">
                <div className="flex items-center gap-3 mb-4">
                  <div className="w-8 h-8 rounded-full bg-blue-100 dark:bg-blue-900 flex items-center justify-center">
                    <span className="text-blue-600 dark:text-blue-300 font-semibold text-sm">
                      {index + 1}
                    </span>
                  </div>
                  <h3 className="text-gray-900 dark:text-gray-100 font-semibold text-lg">
                    {section.name}
                  </h3>
                </div>
                
                {/* Render the step component in read-only mode */}
                <div className="pointer-events-none opacity-90">
                  <StepComponent
                    agentData={readOnlyAgentData}
                    setAgentData={readOnlyHandlers.setAgentData}
                    updateAgentData={readOnlyHandlers.updateAgentData}
                    validationErrors={{}}
                    setValidationErrors={readOnlyHandlers.setValidationErrors}
                    onNext={readOnlyHandlers.onNext}
                    onPrev={readOnlyHandlers.onPrev}
                    validateStep={readOnlyHandlers.validateStep}
                    currentStep={index}
                    // Additional props that some steps might need
                    workflow={null}
                    workflowId={null}
                    readOnly={true}
                  />
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer with close button */}
        <div className="flex justify-end pt-4 border-t border-gray-200 dark:border-gray-700">
          <button
            onClick={onClose}
            className="px-6 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-colors font-medium"
          >
            Close
          </button>
        </div>
      </div>
    </Modal>
  );
};

export default AgentSummaryView;

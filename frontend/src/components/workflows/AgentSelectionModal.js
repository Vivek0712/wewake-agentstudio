import React, { useState } from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';
import AgentBuilder from '../AgentBuilder/AgentBuilder';
import AgentPickerModal from './AgentPickerModal';

export default function AgentSelectionModal({ isOpen, onClose, onSelect, workflowId, workflow }) {
  const [selectionType, setSelectionType] = useState(null); // null | 'create' | 'library' | 'marketplace'
  const [showAgentBuilder, setShowAgentBuilder] = useState(false);
  const [showAgentPicker, setShowAgentPicker] = useState(false);
  const [pickerSource, setPickerSource] = useState('library');

  const handleSelectionTypeChange = (type) => {
    setSelectionType(type);
    
    if (type === 'create') {
      setShowAgentBuilder(true);
    } else if (type === 'library') {
      setPickerSource('library');
      setShowAgentPicker(true);
    } else if (type === 'marketplace') {
      setPickerSource('marketplace');
      setShowAgentPicker(true);
    }
  };

  const handleAgentBuilderSave = (agentData) => {
    // Create agent with dual configs
    const agent = {
      id: `agent_${Date.now()}`,
      name: agentData.name,
      description: agentData.description,
      source: 'new',
      sourceId: null,
      private_configuration: agentData,
      public_configuration: agentData, // Will be sanitized by backend
      placeholder_config: agentData.placeholderConfig || {},
      is_placeholder: false,
      ...agentData // Include all agent data
    };

    setShowAgentBuilder(false);
    onSelect && onSelect(agent);
    onClose();
  };

  const handleAgentPickerSelect = (item) => {
    let agent;
    
    if (pickerSource === 'library') {
      // Library agent - use private configuration
      agent = {
        id: `agent_${Date.now()}`,
        name: item.name,
        description: item.description,
        source: 'library',
        sourceId: item.item_id || item.id,
        private_configuration: item.private_configuration || item.configuration || {},
        public_configuration: item.public_configuration || {},
        placeholder_config: item.placeholder_config || {},
        is_placeholder: false,
        snapshotAt: new Date().toISOString()
      };
    } else {
      // Marketplace agent - only public configuration, needs setup
      agent = {
        id: `agent_${Date.now()}`,
        name: item.name || item.title,
        description: item.description || item.summary || '',
        source: 'marketplace',
        sourceId: item.tool_id || item.item_id,
        private_configuration: null,
        public_configuration: item.configuration || item.content?.configuration || {},
        placeholder_config: item.placeholder_config || {},
        is_placeholder: true,
        snapshotAt: new Date().toISOString()
      };
    }

    setShowAgentPicker(false);
    onSelect && onSelect(agent);
    onClose();
  };

  const resetState = () => {
    setSelectionType(null);
    setShowAgentBuilder(false);
    setShowAgentPicker(false);
  };

  const handleClose = () => {
    resetState();
    onClose();
  };

  if (showAgentBuilder) {
    return (
      <AgentBuilder
        isOpen={showAgentBuilder}
        onClose={() => {
          setShowAgentBuilder(false);
          setSelectionType(null);
        }}
        onSave={handleAgentBuilderSave}
        workflowId={workflowId}
        workflow={workflow}
      />
    );
  }

  if (showAgentPicker) {
    return (
      <AgentPickerModal
        isOpen={showAgentPicker}
        onClose={() => {
          setShowAgentPicker(false);
          setSelectionType(null);
        }}
        source={pickerSource}
        onSelect={handleAgentPickerSelect}
      />
    );
  }

  return (
    <Modal isOpen={isOpen} onClose={handleClose} title="Add Agent" size="lg">
      <div className="space-y-6">
        <div className="text-center">
          <h3 className="text-xl font-semibold text-white mb-2">How would you like to add an agent?</h3>
          <p className="text-gray-400">Choose from creating new, reusing from library, or cloning from marketplace</p>
        </div>

        <div className="grid grid-cols-1 gap-4">
          {/* Create New Agent */}
          <div 
            className={`p-6 rounded-xl border-2 cursor-pointer transition-all ${
              selectionType === 'create'
                ? 'border-cyan-500 bg-cyan-900/20'
                : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
            }`}
            onClick={() => handleSelectionTypeChange('create')}
          >
            <div className="flex items-center space-x-4">
              <div className="text-3xl">🆕</div>
              <div className="flex-1">
                <h4 className="text-lg font-semibold text-white">Create New Agent</h4>
                <p className="text-gray-300">Build a new agent from scratch using the Agent Builder</p>
                <div className="mt-2 text-sm text-gray-400">
                  • Full customization with tools, memory, and configurations
                  • Dual configs maintained automatically
                </div>
              </div>
            </div>
          </div>

          {/* Select from Library */}
          <div 
            className={`p-6 rounded-xl border-2 cursor-pointer transition-all ${
              selectionType === 'library'
                ? 'border-cyan-500 bg-cyan-900/20'
                : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
            }`}
            onClick={() => handleSelectionTypeChange('library')}
          >
            <div className="flex items-center space-x-4">
              <div className="text-3xl">📚</div>
              <div className="flex-1">
                <h4 className="text-lg font-semibold text-white">Select from Library</h4>
                <p className="text-gray-300">Reuse an agent from your private library with full configuration</p>
                <div className="mt-2 text-sm text-gray-400">
                  • Includes all private configurations and secrets
                  • Ready to use immediately
                </div>
              </div>
            </div>
          </div>

          {/* Select from Marketplace */}
          <div 
            className={`p-6 rounded-xl border-2 cursor-pointer transition-all ${
              selectionType === 'marketplace'
                ? 'border-cyan-500 bg-cyan-900/20'
                : 'border-gray-600 hover:border-cyan-400 bg-gray-800'
            }`}
            onClick={() => handleSelectionTypeChange('marketplace')}
          >
            <div className="flex items-center space-x-4">
              <div className="text-3xl">🏪</div>
              <div className="flex-1">
                <h4 className="text-lg font-semibold text-white">Clone from Marketplace</h4>
                <p className="text-gray-300">Clone a public agent and configure it for your use</p>
                <div className="mt-2 text-sm text-gray-400">
                  • Requires configuration setup for sensitive values
                  • Public templates with placeholder values
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-3">
          <Button variant="secondary" onClick={handleClose}>
            Cancel
          </Button>
        </div>
      </div>
    </Modal>
  );
}

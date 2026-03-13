import React, { useState } from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';
import InformativeActionModal from '../ui/InformativeActionModal';

export default function AgentExtractionModal({ isOpen, onClose, workflow, source, onExtractComplete }) {
  const [isExtracting, setIsExtracting] = useState(false);
  const [extractionResult, setExtractionResult] = useState(null);
  const [error, setError] = useState('');
  const [showExtractModal, setShowExtractModal] = useState(false);

  const handleExtractAgents = () => {
    setShowExtractModal(true);
  };

  const confirmExtractAgents = async () => {
    if (!workflow) {
      setError('No workflow data available for extraction');
      return;
    }

    setIsExtracting(true);
    setError('');
    setExtractionResult(null);

    try {
      const endpoint = source === 'library' 
        ? `/api/library/${workflow.item_id || workflow.id}/extract-agents`
        : `/api/marketplace/items/${workflow.tool_id || workflow.id}/extract-agents`;

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('accessToken')}`
        }
      });

      const result = await response.json();

      if (result.success) {
        setExtractionResult(result);
        onExtractComplete && onExtractComplete(result);
        setShowExtractModal(false);
      } else {
        setError(result.error || 'Failed to extract agents');
      }
    } catch (err) {
      setError('Network error occurred while extracting agents');
      console.error('Agent extraction error:', err);
    } finally {
      setIsExtracting(false);
    }
  };

  const handleClose = () => {
    setExtractionResult(null);
    setError('');
    onClose();
  };

  const getSourceIcon = (source) => {
    switch (source) {
      case 'library': return '📚';
      case 'marketplace': return '🏪';
      default: return '❓';
    }
  };

  const getSourceName = (source) => {
    switch (source) {
      case 'library': return 'Library';
      case 'marketplace': return 'Marketplace';
      default: return 'Unknown';
    }
  };

  return (
    <>
      <Modal isOpen={isOpen} onClose={handleClose} title="Extract Agents from Workflow" size="lg">
        <div className="space-y-6">
          {!extractionResult ? (
            <>
              {/* Workflow Information */}
              {workflow && (
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <div className="flex items-center space-x-3 mb-3">
                    <span className="text-2xl">{getSourceIcon(source)}</span>
                    <div>
                      <h3 className="text-lg font-semibold text-white">{workflow.name || 'Untitled Workflow'}</h3>
                      <p className="text-sm text-gray-400">From {getSourceName(source)}</p>
                    </div>
                  </div>
                  <p className="text-gray-300 text-sm">{workflow.description || 'No description available'}</p>
                </div>
              )}

              {/* Extraction Info */}
              {workflow ? (
                <div className="bg-blue-900/20 border border-blue-700 rounded-lg p-4">
                  <h4 className="text-blue-300 font-semibold mb-2">What will happen?</h4>
                  <ul className="text-sm text-gray-300 space-y-1">
                    <li>• Individual agents will be extracted from this workflow</li>
                    <li>• Each agent will be saved as a separate item in your library</li>
                    <li>• You can then reuse these agents in new workflows</li>
                    {source === 'marketplace' && (
                      <li>• Marketplace agents will require configuration setup (placeholders)</li>
                    )}
                    {source === 'library' && (
                      <li>• Library agents will retain their full private configurations</li>
                    )}
                  </ul>
                </div>
              ) : (
                <div className="bg-red-900/20 border border-red-700 rounded-lg p-4">
                  <h4 className="text-red-300 font-semibold mb-2">Error</h4>
                  <p className="text-gray-300 text-sm">No workflow data available for extraction.</p>
                </div>
              )}

              {/* Warning */}
              <div className="bg-yellow-900/20 border border-yellow-700 rounded-lg p-4">
                <h4 className="text-yellow-300 font-semibold mb-2">⚠️ Important Note</h4>
                <p className="text-sm text-gray-300">
                  This action will create new individual agent items in your library. 
                  The original workflow will remain unchanged.
                </p>
              </div>

              {/* Action Buttons */}
              <div className="flex justify-end gap-3">
                <Button variant="secondary" onClick={handleClose} disabled={isExtracting}>
                  Cancel
                </Button>
                <Button 
                  onClick={handleExtractAgents} 
                  disabled={isExtracting || !workflow}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  {isExtracting ? 'Extracting...' : 'Extract Agents'}
                </Button>
              </div>

              {/* Error Display */}
              {error && (
                <div className="bg-red-900/20 border border-red-700 rounded-lg p-4">
                  <p className="text-red-300 text-sm">{error}</p>
                </div>
              )}
            </>
          ) : (
            <>
              {/* Success Result */}
              <div className="bg-green-900/20 border border-green-700 rounded-lg p-4">
                <h4 className="text-green-300 font-semibold mb-2">✅ Extraction Successful!</h4>
                <p className="text-gray-300 text-sm mb-4">
                  {extractionResult.message || 'Agents extracted successfully!'}
                </p>
                
                <div className="space-y-2">
                  <h5 className="text-white font-medium">Extracted Agents:</h5>
                  {extractionResult.extracted_agents && extractionResult.extracted_agents.length > 0 ? (
                    extractionResult.extracted_agents.map((agent, index) => (
                      <div key={index} className="bg-gray-800 rounded p-3 border border-gray-700">
                        <div className="flex items-center justify-between">
                          <div>
                            <h6 className="text-white font-medium">{agent.name || 'Unnamed Agent'}</h6>
                            <p className="text-gray-400 text-sm">{agent.description || 'No description'}</p>
                          </div>
                          <span className="text-xs text-gray-500">
                            ID: {agent.item_id || agent.tool_id || 'N/A'}
                          </span>
                        </div>
                      </div>
                    ))
                  ) : (
                    <p className="text-gray-400 text-sm">No agents were extracted.</p>
                  )}
                </div>
              </div>

              {/* Next Steps */}
              <div className="bg-blue-900/20 border border-blue-700 rounded-lg p-4">
                <h4 className="text-blue-300 font-semibold mb-2">Next Steps</h4>
                <ul className="text-sm text-gray-300 space-y-1">
                  <li>• Go to your Library to see the extracted agents</li>
                  <li>• Use these agents when creating new workflows</li>
                  <li>• Configure any marketplace agents that need setup</li>
                </ul>
              </div>

              {/* Action Buttons */}
              <div className="flex justify-end gap-3">
                <Button onClick={handleClose} className="bg-green-600 hover:bg-green-700">
                  Done
                </Button>
              </div>
            </>
          )}
        </div>
      </Modal>

      {/* Extract Agents Informative Modal */}
      <InformativeActionModal
        isOpen={showExtractModal}
        onClose={() => setShowExtractModal(false)}
        action="extract"
        itemName={workflow?.name || ''}
        itemType="workflow"
        onConfirm={confirmExtractAgents}
        loading={isExtracting}
      />
    </>
  );
}

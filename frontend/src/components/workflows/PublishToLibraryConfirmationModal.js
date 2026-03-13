import React from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

const PublishToLibraryConfirmationModal = ({ isOpen, onClose, onConfirm, itemName, itemType = 'workflow' }) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Publish to Library" size="md">
      <div className="space-y-4">
        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4">
          <div className="flex items-start gap-2">
            <svg className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div>
              <h4 className="text-blue-300 font-medium mb-2">Library Benefits</h4>
              <p className="text-blue-200/80 text-sm mb-3">
                By publishing "{itemName}" to your library, you will be able to:
              </p>
              <ul className="text-blue-200/80 text-sm space-y-1">
                <li>• Access and reuse {itemType === 'agent' ? 'this agent' : 'agents'} in other workflows</li>
                <li>• Maintain a private collection of your work</li>
                <li>• Publish to marketplace later if desired</li>
                <li>• Keep sensitive configurations secure</li>
                <li>• Move back to draft for editing when needed</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="bg-amber-900/20 border border-amber-700/50 rounded-lg p-4">
          <div className="flex items-start gap-2">
            <svg className="w-5 h-5 text-amber-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            <div>
              <h4 className="text-amber-300 font-medium mb-2">What happens next?</h4>
              <p className="text-amber-200/80 text-sm">
                This {itemType} will be moved from your dashboard to your private library. 
                You can always move it back to draft for editing, or publish it to the marketplace later.
              </p>
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-3">
          <Button variant="outline" onClick={onClose}>
            Cancel
          </Button>
          <Button variant="primary" onClick={onConfirm}>
            Proceed to Library
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default PublishToLibraryConfirmationModal;

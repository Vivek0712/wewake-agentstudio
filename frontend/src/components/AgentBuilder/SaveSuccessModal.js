import React from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

const SaveSuccessModal = ({ isOpen, onClose, agentName }) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} size="md">
      <div className="text-center p-6">
        <div className="mb-6">
          <div className="mx-auto flex items-center justify-center h-16 w-16 rounded-full bg-green-100 mb-4">
            <svg className="h-8 w-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Agent Saved Successfully!
          </h3>
          <p className="text-sm text-gray-600">
            Your agent "{agentName}" has been saved and is now ready to use. The workflow status has been updated to "Private".
          </p>
        </div>
        
        <div className="flex justify-center space-x-3">
          <Button
            variant="primary"
            onClick={onClose}
            style={{ minWidth: '120px' }}
          >
            Continue
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default SaveSuccessModal;

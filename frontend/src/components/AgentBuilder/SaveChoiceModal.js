import React from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

const SaveChoiceModal = ({ isOpen, onClose, onSavePrivate, onPublishToLibrary }) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} size="md">
      <div className="p-6">
        <h3 className="text-lg font-semibold text-white mb-2">Save Agent</h3>
        <p className="text-sm text-gray-300 mb-6">Choose how you want to save your agent configuration.</p>

        <div className="space-y-4">
          <div className="border border-gray-600 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-white font-medium">Save as Private</h4>
              <span className="text-xs text-gray-400 bg-gray-700 px-2 py-1 rounded">Private</span>
            </div>
            <p className="text-sm text-gray-400 mb-3">Save to your private workspace. Only you can access it.</p>
            <Button
              variant="primary"
              onClick={onSavePrivate}
              style={{ width: '100%' }}
            >
              Save Private
            </Button>
          </div>

          <div className="border border-blue-600 rounded-lg p-4 bg-blue-900/20">
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-white font-medium">Publish to Library</h4>
              <span className="text-xs text-blue-400 bg-blue-800 px-2 py-1 rounded">Recommended</span>
            </div>
            <p className="text-sm text-gray-400 mb-3">
              Save to your private library with the option to publish to marketplace later. 
              Your sensitive data stays secure.
            </p>
            <Button
              variant="primary"
              onClick={onPublishToLibrary}
              style={{ 
                width: '100%',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
              }}
            >
              📚 Publish to Library
            </Button>
          </div>
        </div>

        <div className="mt-6 pt-4 border-t border-gray-600">
          <Button
            variant="ghost"
            onClick={onClose}
            style={{ width: '100%' }}
          >
            Cancel
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default SaveChoiceModal;



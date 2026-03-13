import React from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

const PublishToLibrarySuccessModal = ({ isOpen, onClose, itemName, itemType = 'workflow' }) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Successfully Published to Library" size="md">
      <div className="space-y-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-green-100 dark:bg-green-900/20 flex items-center justify-center">
            <svg className="w-6 h-6 text-green-600 dark:text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
              Successfully Moved to Library!
            </h3>
            <p className="text-gray-600 dark:text-gray-300">
              "{itemName}" has been moved to your private library.
            </p>
          </div>
        </div>

        <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-4">
          <div className="flex items-start gap-2">
            <svg className="w-5 h-5 text-green-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div>
              <h4 className="text-green-300 font-medium mb-2">What you can do now:</h4>
              <ul className="text-green-200/80 text-sm space-y-1">
                <li>• View and manage your {itemType} in the Library section</li>
                <li>• Publish to marketplace when ready to share publicly</li>
                <li>• Move back to draft for editing and modifications</li>
                <li>• Use this {itemType} as a template for new workflows</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4">
          <div className="flex items-start gap-2">
            <svg className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
            <div>
              <h4 className="text-blue-300 font-medium mb-2">Library Benefits</h4>
              <p className="text-blue-200/80 text-sm">
                Your {itemType} is now safely stored in your private library with full configuration. 
                You can access it anytime and reuse it across different projects.
              </p>
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-3">
          <Button variant="outline" onClick={onClose}>
            Continue
          </Button>
          <Button 
            variant="primary" 
            onClick={() => {
              onClose();
              // Navigate to library (this would need to be implemented based on your routing)
              window.location.href = '/library';
            }}
          >
            Go to Library
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default PublishToLibrarySuccessModal;

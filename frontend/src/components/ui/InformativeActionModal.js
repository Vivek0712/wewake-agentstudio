import React from 'react';
import { Modal, Button } from './index';

const InformativeActionModal = ({ 
  isOpen, 
  onClose, 
  action, 
  itemName, 
  itemType = 'item',
  onConfirm, 
  loading = false,
  customContent = null,
  showDangerZone = false,
  dangerMessage = null
}) => {
  const getActionConfig = () => {
    const configs = {
      publish: {
        title: 'Publish to Marketplace',
        icon: '🌐',
        iconBg: 'bg-blue-100',
        iconColor: 'text-blue-600',
        primaryButton: 'Publish',
        primaryVariant: 'primary',
        description: `You're about to publish "${itemName}" to the public marketplace.`,
        benefits: [
          'Make your work available to the community',
          'Gain visibility and recognition',
          'Help others discover and use your creation',
          'Contribute to the ecosystem'
        ],
        considerations: [
          'Your private configuration will be sanitized for security',
          'Environment variables will be replaced with placeholders',
          'Sensitive data will be removed',
          'You can unpublish anytime from your library'
        ],
        warning: 'This action will make your item publicly visible.'
      },
      unpublish: {
        title: 'Unpublish from Marketplace',
        icon: '🔒',
        iconBg: 'bg-amber-100',
        iconColor: 'text-amber-600',
        primaryButton: 'Unpublish',
        primaryVariant: 'danger',
        description: `You're about to unpublish "${itemName}" from the marketplace.`,
        benefits: [
          'Remove from public view immediately',
          'Keep your private copy in the library',
          'Maintain full control over your work',
          'Can republish anytime later'
        ],
        considerations: [
          'Item will no longer be visible to the public',
          'Existing users can still access their copies',
          'Your private configuration remains intact',
          'No data will be lost'
        ],
        warning: 'This will remove the item from public marketplace view.'
      },
      archive: {
        title: 'Archive Item',
        icon: '📦',
        iconBg: 'bg-gray-100',
        iconColor: 'text-gray-600',
        primaryButton: 'Archive',
        primaryVariant: 'secondary',
        description: `You're about to archive "${itemName}".`,
        benefits: [
          'Organize your workspace better',
          'Keep items for future reference',
          'Reduce clutter in active workflows',
          'Easy to restore when needed'
        ],
        considerations: [
          'Item will be moved to archived status',
          'Can be unarchived anytime',
          'No data will be lost',
          'Still accessible for editing'
        ],
        warning: 'This will move the item to archived status.'
      },
      unarchive: {
        title: 'Unarchive Item',
        icon: '📤',
        iconBg: 'bg-green-100',
        iconColor: 'text-green-600',
        primaryButton: 'Unarchive',
        primaryVariant: 'success',
        description: `You're about to unarchive "${itemName}".`,
        benefits: [
          'Restore to active workflows',
          'Make it available for editing',
          'Return to normal workflow status',
          'Ready for immediate use'
        ],
        considerations: [
          'Item will return to draft status',
          'All data and configurations preserved',
          'Ready for immediate editing',
          'No changes to content'
        ],
        warning: 'This will restore the item to active status.'
      },
      delete: {
        title: 'Delete Item',
        icon: '🗑️',
        iconBg: 'bg-red-100',
        iconColor: 'text-red-600',
        primaryButton: 'Delete',
        primaryVariant: 'danger',
        description: `You're about to permanently delete "${itemName}".`,
        benefits: [
          'Free up storage space',
          'Remove unused items',
          'Clean up your workspace',
          'Maintain organization'
        ],
        considerations: [
          'This action cannot be undone',
          'All data will be permanently lost',
          'No recovery possible',
          'Consider archiving instead'
        ],
        warning: 'This action is permanent and cannot be undone.',
        showDangerZone: true,
        dangerMessage: 'This will permanently delete the item and all associated data.'
      },
      clone: {
        title: 'Clone to Draft',
        icon: '📋',
        iconBg: 'bg-purple-100',
        iconColor: 'text-purple-600',
        primaryButton: 'Clone',
        primaryVariant: 'primary',
        description: `You're about to clone "${itemName}" to your draft workflows.`,
        benefits: [
          'Create a copy for modification',
          'Preserve the original item',
          'Customize for your needs',
          'Start with a working foundation'
        ],
        considerations: [
          'A new draft workflow will be created',
          'Original item remains unchanged',
          'You can modify the clone freely',
          'No connection to original after cloning'
        ],
        warning: 'This will create a new draft workflow based on this item.'
      },
      extract: {
        title: 'Extract Agents',
        icon: '🔧',
        iconBg: 'bg-cyan-100',
        iconColor: 'text-cyan-600',
        primaryButton: 'Extract',
        primaryVariant: 'primary',
        description: `You're about to extract agents from "${itemName}".`,
        benefits: [
          'Get individual agents from workflow',
          'Reuse agents in other workflows',
          'Modify agents independently',
          'Build new workflows faster'
        ],
        considerations: [
          'Each agent will become a separate item',
          'Original workflow remains unchanged',
          'Agents will be available in your library',
          'You can customize each agent'
        ],
        warning: 'This will extract all agents from the workflow as separate items.'
      },
      moveToDraft: {
        title: 'Move to Draft',
        icon: '📝',
        iconBg: 'bg-indigo-100',
        iconColor: 'text-indigo-600',
        primaryButton: 'Move',
        primaryVariant: 'primary',
        description: `You're about to move "${itemName}" to draft status.`,
        benefits: [
          'Make item editable again',
          'Modify configurations',
          'Update content and settings',
          'Prepare for republishing'
        ],
        considerations: [
          'Item will return to draft status',
          'All configurations preserved',
          'Ready for immediate editing',
          'Can be republished later'
        ],
        warning: 'This will move the item back to draft status for editing.'
      }
    };
    
    return configs[action] || {
      title: 'Confirm Action',
      icon: '❓',
      iconBg: 'bg-gray-100',
      iconColor: 'text-gray-600',
      primaryButton: 'Confirm',
      primaryVariant: 'primary',
      description: `You're about to perform an action on "${itemName}".`,
      benefits: [],
      considerations: [],
      warning: 'Please confirm this action.'
    };
  };

  const config = getActionConfig();

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={config.title}
      size="lg"
    >
      <div className="space-y-6">
        {/* Header with Icon */}
        <div className="flex items-start gap-4">
          <div className={`w-12 h-12 rounded-full flex items-center justify-center ${config.iconBg} ${config.iconColor}`}>
            <span className="text-2xl">{config.icon}</span>
          </div>
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-white mb-2">{config.title}</h3>
            <p className="text-gray-300">{config.description}</p>
          </div>
        </div>

        {/* Custom Content */}
        {customContent && (
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            {customContent}
          </div>
        )}

        {/* Benefits Section */}
        {config.benefits.length > 0 && (
          <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-4">
            <div className="flex items-start gap-2 mb-3">
              <svg className="w-5 h-5 text-green-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <h4 className="text-green-300 font-medium">Benefits</h4>
            </div>
            <ul className="text-green-200/80 text-sm space-y-1">
              {config.benefits.map((benefit, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span className="text-green-400 mt-1">•</span>
                  <span>{benefit}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Considerations Section */}
        {config.considerations.length > 0 && (
          <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4">
            <div className="flex items-start gap-2 mb-3">
              <svg className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <h4 className="text-blue-300 font-medium">What to Expect</h4>
            </div>
            <ul className="text-blue-200/80 text-sm space-y-1">
              {config.considerations.map((consideration, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span className="text-blue-400 mt-1">•</span>
                  <span>{consideration}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Danger Zone */}
        {(showDangerZone || config.showDangerZone) && (
          <div className="bg-red-900/20 border border-red-700/50 rounded-lg p-4">
            <div className="flex items-start gap-2 mb-3">
              <svg className="w-5 h-5 text-red-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
              <h4 className="text-red-300 font-medium">Warning</h4>
            </div>
            <p className="text-red-200/80 text-sm">
              {dangerMessage || config.warning}
            </p>
          </div>
        )}

        {/* Warning Section */}
        {!showDangerZone && !config.showDangerZone && (
          <div className="bg-amber-900/20 border border-amber-700/50 rounded-lg p-4">
            <div className="flex items-start gap-2">
              <svg className="w-5 h-5 text-amber-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
              <p className="text-amber-200/80 text-sm">{config.warning}</p>
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex justify-end gap-3 pt-4 border-t border-gray-700">
          <Button
            variant="outline"
            onClick={onClose}
            disabled={loading}
          >
            Cancel
          </Button>
          <Button
            variant={config.primaryVariant}
            onClick={onConfirm}
            loading={loading}
            disabled={loading}
          >
            {config.primaryButton}
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default InformativeActionModal;

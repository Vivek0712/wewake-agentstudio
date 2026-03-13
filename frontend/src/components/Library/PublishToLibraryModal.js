import React, { useState } from 'react';
import { Modal, Button, Input } from '../ui';
import libraryApi from '../../services/api/libraryApi';

const PublishToLibraryModal = ({ 
  isOpen, 
  onClose, 
  itemData, 
  itemType = 'agent', // 'agent' or 'workflow'
  onPublishSuccess 
}) => {
  const [formData, setFormData] = useState({
    name: itemData?.name || '',
    description: itemData?.description || '',
    category: 'General',
    tags: [],
    version: '1.0.0'
  });
  const [tagInput, setTagInput] = useState('');
  const [isPublishing, setIsPublishing] = useState(false);
  const [error, setError] = useState('');

  const categories = [
    'General',
    'Finance',
    'Health',
    'E-commerce',
    'Education',
    'Legal',
    'Travel',
    'Productivity',
    'Entertainment',
    'HR',
    'Marketing',
    'Development',
    'Data Science',
    'Automation',
    'Customer Service'
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddTag = () => {
    if (tagInput.trim() && !formData.tags.includes(tagInput.trim())) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const handleRemoveTag = (tagToRemove) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleAddTag();
    }
  };

  const handlePublish = async () => {
    setIsPublishing(true);
    setError('');

    try {
      // Validate required fields
      if (!formData.name.trim()) {
        setError('Name is required');
        return;
      }
      if (!formData.description.trim()) {
        setError('Description is required');
        return;
      }

      // Prepare the publish data
      const publishData = {
        name: formData.name.trim(),
        description: formData.description.trim(),
        category: formData.category,
        tags: formData.tags,
        version: formData.version,
        type: itemType,
        content: {
          configuration: itemData?.configuration || {}
        }
      };

      // If it's a workflow, include agents data
      if (itemType === 'workflow' && itemData?.agents) {
        publishData.content.agents = itemData.agents;
      }

      const response = await libraryApi.publishToLibrary(publishData);

      if (response.success) {
        onPublishSuccess && onPublishSuccess(response);
        onClose();
        // Reset form
        setFormData({
          name: '',
          description: '',
          category: 'General',
          tags: [],
          version: '1.0.0'
        });
      } else {
        setError(response.error || 'Failed to publish to library');
      }
    } catch (error) {
      setError(error.message || 'Failed to publish to library');
    } finally {
      setIsPublishing(false);
    }
  };

  const handleClose = () => {
    if (!isPublishing) {
      onClose();
      setError('');
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={handleClose}
      title={`Publish ${itemType} to Library`}
      size="md"
    >
      <div className="publish-library-form">
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-md">
          <h4 className="font-medium text-blue-800">Publishing to Library</h4>
          <ul className="mt-2 text-sm text-blue-700">
            <li>• Your {itemType} will be saved to your private library</li>
            <li>• You can publish it to the marketplace later</li>
            <li>• Private configurations will be preserved securely</li>
            <li>• You can edit or delete it anytime</li>
          </ul>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}

        <div className="space-y-4">
          <div>
            <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-1">
              Name *
            </label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => handleInputChange('name', e.target.value)}
              placeholder={`Enter ${itemType} name`}
              disabled={isPublishing}
            />
          </div>

          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-1">
              Description *
            </label>
            <textarea
              id="description"
              value={formData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              placeholder={`Describe what this ${itemType} does`}
              rows={3}
              disabled={isPublishing}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          <div>
            <label htmlFor="category" className="block text-sm font-medium text-gray-700 mb-1">
              Category
            </label>
            <select
              id="category"
              value={formData.category}
              onChange={(e) => handleInputChange('category', e.target.value)}
              disabled={isPublishing}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              {categories.map(category => (
                <option key={category} value={category}>{category}</option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="version" className="block text-sm font-medium text-gray-700 mb-1">
              Version
            </label>
            <Input
              id="version"
              value={formData.version}
              onChange={(e) => handleInputChange('version', e.target.value)}
              placeholder="1.0.0"
              disabled={isPublishing}
            />
          </div>

          <div>
            <label htmlFor="tags" className="block text-sm font-medium text-gray-700 mb-1">
              Tags
            </label>
            <div className="flex gap-2 mb-2">
              <Input
                id="tags"
                value={tagInput}
                onChange={(e) => setTagInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Add a tag and press Enter"
                disabled={isPublishing}
              />
              <Button
                onClick={handleAddTag}
                variant="outline"
                size="sm"
                disabled={!tagInput.trim() || isPublishing}
              >
                Add
              </Button>
            </div>
            {formData.tags.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {formData.tags.map((tag, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800"
                  >
                    {tag}
                    <button
                      onClick={() => handleRemoveTag(tag)}
                      disabled={isPublishing}
                      className="ml-1 text-blue-600 hover:text-blue-800"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="flex justify-end gap-3 mt-6">
          <Button
            onClick={handleClose}
            variant="outline"
            disabled={isPublishing}
          >
            Cancel
          </Button>
          <Button
            onClick={handlePublish}
            variant="primary"
            disabled={isPublishing || !formData.name.trim() || !formData.description.trim()}
          >
            {isPublishing ? 'Publishing...' : `Publish to Library`}
          </Button>
        </div>
      </div>
    </Modal>
  );
};

export default PublishToLibraryModal;

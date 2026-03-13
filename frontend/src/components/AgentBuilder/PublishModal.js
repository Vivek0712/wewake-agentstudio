import React, { useState } from 'react';
import { Modal, Button, Input, InformativeActionModal } from '../ui';
import marketplaceApi from '../../services/api/marketplaceApi';

const PublishModal = ({ isOpen, onClose, agentData, onPublishSuccess }) => {
  const [publishData, setPublishData] = useState({
    name: agentData?.name || '',
    description: agentData?.description || '',
    category: 'general',
    visibility: 'public',
    tags: [],
    license: 'MIT',
    documentation: '',
    screenshots: [],
    compatibility: [],
    requirements: []
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [tagInput, setTagInput] = useState('');

  const handleInputChange = (field, value) => {
    setPublishData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleTagAdd = () => {
    if (tagInput.trim() && !publishData.tags.includes(tagInput.trim())) {
      setPublishData(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const handleTagRemove = (tagToRemove) => {
    setPublishData(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  const handleTagKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleTagAdd();
    }
  };

  const handlePublish = async () => {
    try {
      setLoading(true);
      setError(null);

      // Validate required fields
      if (!publishData.name.trim()) {
        setError('Name is required');
        return;
      }

      if (!publishData.description.trim()) {
        setError('Description is required');
        return;
      }

      // Prepare the item data for publishing
      const itemData = {
        name: publishData.name,
        description: publishData.description,
        type: 'agent', // This will be determined by the context
        content: agentData,
        tags: publishData.tags,
        category: publishData.category,
        visibility: publishData.visibility,
        license: publishData.license,
        compatibility: publishData.compatibility,
        requirements: publishData.requirements,
        screenshots: publishData.screenshots,
        documentation: publishData.documentation
      };

      const response = await marketplaceApi.publishToMarketplace(itemData);

      if (response.success) {
        alert('Successfully published to marketplace!');
        onPublishSuccess && onPublishSuccess(response.item_id);
        onClose();
      } else {
        setError(response.error || 'Failed to publish to marketplace');
      }
    } catch (error) {
      setError(error.message || 'An error occurred while publishing');
    } finally {
      setLoading(false);
    }
  };

  const categories = [
    'general',
    'finance',
    'health',
    'e-commerce',
    'education',
    'legal',
    'travel',
    'productivity',
    'entertainment',
    'hr',
    'marketing',
    'development',
    'data-science',
    'automation',
    'customer-service'
  ];

  const licenses = [
    'MIT',
    'Apache-2.0',
    'GPL-3.0',
    'BSD-3-Clause',
    'CC0-1.0',
    'CC-BY-4.0',
    'CC-BY-SA-4.0'
  ];

  return (
    <InformativeActionModal
      isOpen={isOpen}
      onClose={onClose}
      action="publish"
      itemName={agentData?.name || ''}
      itemType="agent"
      onConfirm={handlePublish}
      loading={loading}
      customContent={
        <div className="publish-form">
          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          <div className="form-section">
            <h3>Basic Information</h3>
            
            <div className="form-group">
              <label htmlFor="publish-name">Name *</label>
              <Input
                id="publish-name"
                value={publishData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                placeholder="Enter a name for your item"
              />
            </div>

            <div className="form-group">
              <label htmlFor="publish-description">Description *</label>
              <textarea
                id="publish-description"
                value={publishData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                placeholder="Describe what your item does..."
                rows={3}
                className="form-textarea"
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="publish-category">Category</label>
                <select
                  id="publish-category"
                  value={publishData.category}
                  onChange={(e) => handleInputChange('category', e.target.value)}
                  className="form-select"
                >
                  {categories.map(category => (
                    <option key={category} value={category}>
                      {category.charAt(0).toUpperCase() + category.slice(1)}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="publish-visibility">Visibility</label>
                <select
                  id="publish-visibility"
                  value={publishData.visibility}
                  onChange={(e) => handleInputChange('visibility', e.target.value)}
                  className="form-select"
                >
                  <option value="public">Public</option>
                  <option value="private">Private</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-section">
            <h3>Tags</h3>
            <div className="form-group">
              <label htmlFor="tag-input">Add Tags</label>
              <div className="tag-input-container">
                <Input
                  id="tag-input"
                  value={tagInput}
                  onChange={(e) => setTagInput(e.target.value)}
                  onKeyPress={handleTagKeyPress}
                  placeholder="Enter a tag and press Enter"
                />
                <Button onClick={handleTagAdd} variant="outline" size="sm">
                  Add
                </Button>
              </div>
              {publishData.tags.length > 0 && (
                <div className="tags-container">
                  {publishData.tags.map((tag, index) => (
                    <span key={index} className="tag">
                      {tag}
                      <button
                        onClick={() => handleTagRemove(tag)}
                        className="tag-remove"
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="form-section">
            <h3>Additional Information</h3>
            
            <div className="form-group">
              <label htmlFor="publish-license">License</label>
              <select
                id="publish-license"
                value={publishData.license}
                onChange={(e) => handleInputChange('license', e.target.value)}
                className="form-select"
              >
                {licenses.map(license => (
                  <option key={license} value={license}>
                    {license}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="publish-documentation">Documentation</label>
              <textarea
                id="publish-documentation"
                value={publishData.documentation}
                onChange={(e) => handleInputChange('documentation', e.target.value)}
                placeholder="Add documentation for your item..."
                rows={4}
                className="form-textarea"
              />
            </div>

            <div className="form-group">
              <label htmlFor="publish-requirements">Requirements (one per line)</label>
              <textarea
                id="publish-requirements"
                value={publishData.requirements.join('\n')}
                onChange={(e) => handleInputChange('requirements', e.target.value.split('\n').filter(line => line.trim()))}
                placeholder="Enter requirements, one per line..."
                rows={3}
                className="form-textarea"
              />
            </div>

            <div className="form-group">
              <label htmlFor="publish-compatibility">Compatibility (one per line)</label>
              <textarea
                id="publish-compatibility"
                value={publishData.compatibility.join('\n')}
                onChange={(e) => handleInputChange('compatibility', e.target.value.split('\n').filter(line => line.trim()))}
                placeholder="Enter compatibility notes, one per line..."
                rows={3}
                className="form-textarea"
              />
            </div>
          </div>
        </div>
      }
    />
  );
};

export default PublishModal; 
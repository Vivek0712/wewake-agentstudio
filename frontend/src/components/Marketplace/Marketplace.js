import React, { useState, useEffect, useCallback } from 'react';
import marketplaceApi from '../../services/api/marketplaceApi';
import { Button, Modal, InformativeActionModal } from '../ui';
import MarketplaceDetailsModal from './MarketplaceDetailsModal';
import AgentExtractionModal from '../workflows/AgentExtractionModal';

const Marketplace = () => {
  const [items, setItems] = useState([]);
  const [filteredItems, setFilteredItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState({
    type: '',
    category: '',
    visibility: 'public',
    status: 'published'
  });
  const [selectedItem, setSelectedItem] = useState(null);
  const [showItemModal, setShowItemModal] = useState(false);
  const [showForkModal, setShowForkModal] = useState(false);
  const [forkName, setForkName] = useState('');
  const [forkingItem, setForkingItem] = useState(null);
  const [stats, setStats] = useState(null);
  const [openMenuId, setOpenMenuId] = useState(null);
  const [showExtractionModal, setShowExtractionModal] = useState(false);
  const [extractingWorkflow, setExtractingWorkflow] = useState(null);

  const loadMarketplaceStats = useCallback(async () => {
    try {
      const response = await marketplaceApi.getStats();
      if (response.success) {
        setStats(response.stats);
      } else {
        console.error('Error loading marketplace stats:', response.error);
      }
    } catch (error) {
      console.error('Error loading marketplace stats:', error);
    }
  }, []);

      // Load marketplace items when filters change
  useEffect(() => {
    const loadItems = async () => {
      try {
        setLoading(true);
        const response = await marketplaceApi.listAllItems();
        if (response.success) {
          setItems(response.items || []);
        } else {
          setError(response.error);
        }
      } catch (error) {
        setError(error.message);
      } finally {
        setLoading(false);
      }
    };

    loadItems();
    loadMarketplaceStats();
  }, [filters, loadMarketplaceStats]);

  // Filter items when items or search query changes
  useEffect(() => {
    let filtered = items;

    // Apply search filter
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(item => 
        item.name.toLowerCase().includes(query) ||
        item.description.toLowerCase().includes(query) ||
        (item.tags && item.tags.some(tag => tag.toLowerCase().includes(query)))
      );
    }

    setFilteredItems(filtered);
  }, [items, searchQuery]);

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = () => {
      if (openMenuId) {
        setOpenMenuId(null);
      }
    };

    document.addEventListener('click', handleClickOutside);
    return () => {
      document.removeEventListener('click', handleClickOutside);
    };
  }, [openMenuId]);

  const handleSearch = (query) => {
    setSearchQuery(query);
  };

  const handleFilterChange = (filterType, value) => {
    setFilters(prev => ({
      ...prev,
      [filterType]: value
    }));
  };

  const handleItemClick = (item) => {
    setSelectedItem(item);
    setShowItemModal(true);
  };

  const handleForkClick = (item) => {
    setForkingItem(item);
    setForkName(`${item.name} (Forked)`);
    setShowForkModal(true);
  };

  const handleFork = async () => {
    try {
      const itemId = forkingItem.tool_id || forkingItem.item_id;
      const result = await marketplaceApi.cloneToDraft(itemId);
      if (!result.success) {
        alert(result.error || 'Failed to clone item');
      } else {
        alert('Successfully cloned to draft workflows!');
      }
      setShowForkModal(false);
      setForkingItem(null);
      setForkName('');
    } catch (error) {
      alert(`Error cloning item: ${error.message}`);
    }
  };

  const handleLike = async (itemId) => {
    try {
      // For now, we'll just show a message since we don't have a like endpoint yet
      alert('Like functionality coming soon!');
    } catch (error) {
      console.error('Error liking item:', error);
    }
  };



  const getItemTypeColor = (type) => {
    switch (type) {
      case 'agent':
        return '#a855f7';
      case 'workflow':
        return '#06b6d4';
      default:
        return '#6b7280';
    }
  };

  const renderItemCard = (item) => {
    const itemId = item.tool_id || item.item_id;
    const showMenu = openMenuId === itemId;

    const handleViewDetails = () => {
      setOpenMenuId(null);
      handleItemClick(item);
    };

    const handleCloneItem = () => {
      setOpenMenuId(null);
      handleForkClick(item);
    };

    const handleLikeItem = () => {
      setOpenMenuId(null);
      handleLike(itemId);
    };

    const handleExtractAgents = () => {
      setOpenMenuId(null);
      setExtractingWorkflow(item);
      setShowExtractionModal(true);
    };

    return (
      <div key={itemId} className="bg-gray-800 rounded-xl border border-gray-700 shadow-sm hover:shadow-md transition-all duration-300 group">
        {/* Card Header */}
        <div className="p-6 border-b border-gray-700">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-2">
                <span className="text-2xl">{item.type === 'agent' ? '🤖' : '🔄'}</span>
                <h3 className="text-lg font-semibold text-white group-hover:text-cyan-400 transition-colors">
                  {item.name}
                </h3>
              </div>
              {item.description && (
                <p className="text-gray-300 text-sm line-clamp-2 mb-2">
                  {item.description}
                </p>
              )}
            </div>
            
            {/* Menu Button */}
            <div className="relative">
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setOpenMenuId(showMenu ? null : itemId);
                }}
                className="p-2 rounded-lg hover:bg-gray-700 transition-colors"
              >
                <svg className="w-5 h-5 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
                </svg>
              </button>
              
              {/* Dropdown Menu */}
              {showMenu && (
                <div className="absolute right-0 top-full mt-1 w-52 bg-gray-800 rounded-lg shadow-lg border border-gray-700 py-1 z-10">
                  {/* View Details */}
                  <button
                    onClick={handleViewDetails}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                    View Details
                  </button>
                  
                  {/* Clone to Draft */}
                  <button
                    onClick={handleCloneItem}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    Clone to Draft
                  </button>
                  
                  {/* Like */}
                  <button
                    onClick={handleLikeItem}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                    Like
                  </button>
                  
                  {/* Extract Agents (only for workflows) */}
                  {item.type === 'workflow' && (
                    <button
                      onClick={handleExtractAgents}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                      </svg>
                      Extract Agents
                    </button>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Card Body */}
        <div className="p-6">
          <div className="flex items-center justify-between">
            {/* Status + Type Pills */}
            <div className="flex items-center gap-2">
              <span className="px-2 py-1 text-xs font-medium rounded-full border border-green-600 text-green-300 bg-green-900/20">
                🌐 Public
              </span>
              <span className={`px-2 py-1 text-xs font-medium rounded-full border ${
                item.type === 'agent' 
                  ? 'border-purple-600 text-purple-300 bg-purple-900/20' 
                  : 'border-cyan-600 text-cyan-300 bg-cyan-900/20'
              }`}>
                {item.type === 'agent' ? '🤖 Agent' : '🔄 Workflow'}
              </span>
              <span className="px-2 py-1 text-xs font-medium rounded-full border border-gray-600 text-gray-300 bg-gray-900/20">
                🏷️ {item.category}
              </span>
            </div>
            {/* Stats */}
            <div className="text-right">
              <p className="text-xs text-gray-400">Downloads</p>
              <p className="text-sm font-medium text-gray-300">
                {item.downloads || 0}
              </p>
            </div>
          </div>
          
          {/* Tags */}
          {item.tags && item.tags.length > 0 && (
            <div className="flex flex-wrap gap-1 mt-3">
              {item.tags.slice(0, 3).map((tag, index) => (
                <span key={index} className="px-2 py-1 text-xs bg-gray-700 text-gray-300 rounded-full">
                  {tag}
                </span>
              ))}
              {item.tags.length > 3 && (
                <span className="px-2 py-1 text-xs bg-gray-700 text-gray-400 rounded-full">
                  +{item.tags.length - 3} more
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderItemModal = () => (
    <Modal
      isOpen={showItemModal}
      onClose={() => setShowItemModal(false)}
      title={selectedItem?.name}
      size="lg"
    >
      {selectedItem && (
        <div className="item-details">
          <div className="item-header-detail">
            <div className="item-type-badge" style={{ backgroundColor: getItemTypeColor(selectedItem.type) }}>
              {selectedItem.type === 'agent' ? '🤖 Agent' : '🔄 Workflow'}
            </div>
            <p className="item-description-detail">{selectedItem.description}</p>
          </div>
          
          <div className="item-content">
            <h4>Configuration</h4>
            <pre className="content-preview">
              {JSON.stringify(selectedItem.configuration || {}, null, 2)}
            </pre>
          </div>
          
          <div className="item-metadata">
            <h4>Metadata</h4>
            <div className="metadata-grid">
              <div className="metadata-item">
                <strong>Author:</strong> {selectedItem.author || 'Unknown'}
              </div>
              <div className="metadata-item">
                <strong>Version:</strong> {selectedItem.version || '1.0.0'}
              </div>
              <div className="metadata-item">
                <strong>Category:</strong> {selectedItem.category}
              </div>
              <div className="metadata-item">
                <strong>Created:</strong> {new Date(selectedItem.created_at).toLocaleString()}
              </div>
              <div className="metadata-item">
                <strong>Downloads:</strong> {selectedItem.downloads || 0}
              </div>
              <div className="metadata-item">
                <strong>Rating:</strong> {selectedItem.rating || 'N/A'}
              </div>
            </div>
          </div>
          

          
          <div className="item-actions-detail">
            <Button 
              onClick={() => {
                setShowItemModal(false);
                handleForkClick(selectedItem);
              }}
              variant="primary"
            >
              Fork This Item
            </Button>
            <Button 
              onClick={() => setShowItemModal(false)}
              variant="outline"
            >
              Close
            </Button>
          </div>
        </div>
      )}
    </Modal>
  );

  const renderForkModal = () => (
    <InformativeActionModal
      isOpen={showForkModal}
      onClose={() => {
        setShowForkModal(false);
        setForkingItem(null);
        setForkName('');
      }}
      action="clone"
      itemName={forkingItem?.name || ''}
      itemType={forkingItem?.type || 'item'}
      onConfirm={handleFork}
      loading={false}
      customContent={
        <div className="form-group">
          <label htmlFor="fork-name" className="block text-sm font-medium text-gray-300 mb-2">
            New Name:
          </label>
          <input
            id="fork-name"
            value={forkName}
            onChange={(e) => setForkName(e.target.value)}
            placeholder="Enter a name for your cloned item"
            className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500"
          />
        </div>
      }
    />
  );

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="text-center py-12">
          <div className="text-6xl mb-4">🌐</div>
          <div className="text-xl font-semibold text-white mb-2">Loading marketplace...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="text-center py-12">
          <div className="text-6xl mb-4">❌</div>
          <h2 className="text-xl font-semibold text-white mb-2">Error loading marketplace</h2>
          <p className="text-gray-400 mb-4">{error}</p>
          <Button 
            onClick={() => {
              const loadItems = async () => {
                try {
                  setLoading(true);
                  setError(null);
                  const response = await marketplaceApi.listAllItems();
                  if (response.success) {
                    setItems(response.items || []);
                  } else {
                    setError(response.error);
                  }
                } catch (error) {
                  setError(error.message);
                } finally {
                  setLoading(false);
                }
              };
              loadItems();
            }} 
            variant="primary"
          >
            Retry
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Marketplace</h1>
        <p className="text-gray-400">Discover and clone agents and workflows from the community</p>
        
        {stats && (
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-6">
            <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
              <div className="text-2xl font-bold text-white">{stats.total_items}</div>
              <div className="text-sm text-gray-400">Total Items</div>
            </div>
            <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
              <div className="text-2xl font-bold text-purple-400">{stats.agents_count}</div>
              <div className="text-sm text-gray-400">Agents</div>
            </div>
            <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
              <div className="text-2xl font-bold text-cyan-400">{stats.workflows_count}</div>
              <div className="text-sm text-gray-400">Workflows</div>
            </div>
          </div>
        )}
      </div>

      <div className="mb-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <button 
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filters.type === '' 
                  ? 'bg-cyan-600 text-white' 
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`} 
              onClick={() => handleFilterChange('type', '')}
            >
              All ({stats?.total_items || 0})
            </button>
            <button 
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filters.type === 'agent' 
                  ? 'bg-purple-600 text-white' 
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`} 
              onClick={() => handleFilterChange('type', 'agent')}
            >
              🤖 Agents ({stats?.agents_count || 0})
            </button>
            <button 
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filters.type === 'workflow' 
                  ? 'bg-cyan-600 text-white' 
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`} 
              onClick={() => handleFilterChange('type', 'workflow')}
            >
              🔄 Workflows ({stats?.workflows_count || 0})
            </button>
          </div>
          
          <div className="flex-1 max-w-md">
            <input
              type="text"
              placeholder="Search marketplace..."
              value={searchQuery}
              onChange={(e) => handleSearch(e.target.value)}
              className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500"
            />
          </div>
        </div>
      </div>

      <div>
        {filteredItems.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl mb-4">🌐</div>
            <h3 className="text-xl font-semibold text-white mb-2">No items found</h3>
            <p className="text-gray-400">
              {searchQuery 
                ? "Try adjusting your search to find what you're looking for." 
                : "The marketplace is empty. Be the first to publish an agent or workflow!"
              }
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredItems.map(renderItemCard)}
          </div>
        )}
      </div>

      <MarketplaceDetailsModal
        isOpen={showItemModal}
        onClose={() => setShowItemModal(false)}
        item={selectedItem}
      />
      {renderForkModal()}
      
      <AgentExtractionModal
        isOpen={showExtractionModal}
        onClose={() => {
          setShowExtractionModal(false);
          setExtractingWorkflow(null);
        }}
        workflow={extractingWorkflow}
        source="marketplace"
        onExtractComplete={() => {
          // Refresh the marketplace items after extraction
          const loadItems = async () => {
            try {
              const response = await marketplaceApi.listAllItems();
              if (response.success) {
                setItems(response.items || []);
              }
            } catch (error) {
              console.error('Error refreshing marketplace items:', error);
            }
          };
          loadItems();
        }}
      />
    </div>
  );
};

export default Marketplace; 
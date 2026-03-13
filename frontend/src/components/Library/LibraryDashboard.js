import React, { useState, useEffect, useCallback } from 'react';
import libraryApi from '../../services/api/libraryApi';
import { Button, Modal, InformativeActionModal } from '../ui';
import LibraryDetailsModal from './LibraryDetailsModal';
import AgentExtractionModal from '../workflows/AgentExtractionModal';

const LibraryDashboard = () => {
  const [items, setItems] = useState([]);
  const [filteredItems, setFilteredItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState({
    type: '',
  });
  const [selectedItem, setSelectedItem] = useState(null);
  const [showItemModal, setShowItemModal] = useState(false);
  const [showPublishModal, setShowPublishModal] = useState(false);
  const [publishingItem, setPublishingItem] = useState(null);
  const [publishing, setPublishing] = useState(false);

  const [stats, setStats] = useState(null);
  const [openMenuId, setOpenMenuId] = useState(null);
  const [showExtractionModal, setShowExtractionModal] = useState(false);
  const [extractingWorkflow, setExtractingWorkflow] = useState(null);

  const loadLibraryStats = useCallback(async () => {
    try {
      const response = await libraryApi.getLibraryStats();
      if (response.success) {
        setStats(response.stats);
      }
    } catch (error) {
      console.error('Error loading library stats:', error);
    }
  }, []);

  const refreshStats = useCallback(async () => {
    await loadLibraryStats();
  }, [loadLibraryStats]);

  // Load library items when filters change
  useEffect(() => {
    const loadItems = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await libraryApi.listLibraryItems(filters.type || null);
        if (response.success) {
          setItems(response.items || []);
          setError(null);
        } else {
          setError(response.error || 'Failed to load library');
        }
      } catch (error) {
        setError(error.message || 'Failed to load library');
      } finally {
        setLoading(false);
      }
    };

    loadItems();
    loadLibraryStats();
  }, [filters, loadLibraryStats]);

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

  // Refresh stats when returning to library (focus event)
  useEffect(() => {
    const handleFocus = () => {
      // Refresh stats when window gains focus (user returns to tab)
      loadLibraryStats();
    };

    window.addEventListener('focus', handleFocus);
    return () => {
      window.removeEventListener('focus', handleFocus);
    };
  }, [loadLibraryStats]);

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

  const handleItemUpdated = async () => {
    // Reload items and stats after an item is updated
    try {
      const [itemsResponse] = await Promise.all([
        libraryApi.listLibraryItems(filters.type || null),
        refreshStats()
      ]);
      
      if (itemsResponse.success) {
        setItems(itemsResponse.items);
      }
    } catch (error) {
      console.error('Error reloading items and stats:', error);
    }
  };

  const handlePublishClick = (item) => {
    setPublishingItem(item);
    setShowPublishModal(true);
  };

  const handlePublishToMarketplace = async () => {
    try {
      setPublishing(true);
      const response = await libraryApi.publishToMarketplace(publishingItem.item_id);
      if (response.success) {
        alert('Successfully published to marketplace! Your private copy remains in the library.');
        // Reload items and stats to reflect the updated status (item remains in library)
        const [itemsResponse] = await Promise.all([
          libraryApi.listLibraryItems(filters.type || null),
          refreshStats()
        ]);
        
        if (itemsResponse.success) {
          setItems(itemsResponse.items);
        }
      } else {
        alert(`Error publishing to marketplace: ${response.error}`);
      }
    } catch (error) {
      alert(`Error publishing to marketplace: ${error.message}`);
    } finally {
      setPublishing(false);
      setShowPublishModal(false);
      setPublishingItem(null);
    }
  };





  const getItemTypeColor = (type) => {
    switch (type) {
      case 'agent':
        return '#61dafb';
      case 'workflow':
        return '#b48ead';
      default:
        return '#d08770';
    }
  };

  const getItemTypeIcon = (type) => {
    switch (type) {
      case 'agent':
        return '🤖';
      case 'workflow':
        return '🔄';
      default:
        return '📦';
    }
  };

  const renderItemCard = (item) => {
    const showMenu = openMenuId === item.item_id;

    const handleViewDetails = () => {
      setOpenMenuId(null);
      handleItemClick(item);
    };

    const handlePublishToMarketplace = () => {
      setOpenMenuId(null);
      handlePublishClick(item);
    };



    const handleMoveToDraft = () => {
      setOpenMenuId(null);
      handleItemClick(item); // Open the details modal where move to draft is available
    };

    const handleExtractAgents = () => {
      setOpenMenuId(null);
      setExtractingWorkflow(item);
      setShowExtractionModal(true);
    };

  return (
      <div key={item.item_id} className="bg-gray-800 rounded-xl border border-gray-700 shadow-sm hover:shadow-md transition-all duration-300 group">
        {/* Card Header */}
        <div className="p-6 border-b border-gray-700">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-2">
                <span className="text-2xl">{getItemTypeIcon(item.type)}</span>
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
                  setOpenMenuId(showMenu ? null : item.item_id);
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
                  
                  {/* Publish to Marketplace */}
                  {!item.published_to_marketplace && (
                    <button
                      onClick={handlePublishToMarketplace}
                      className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                    >
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                      </svg>
                      Publish to Marketplace
                    </button>
                  )}
                  
                  {/* Move to Draft */}
                  <button
                    onClick={handleMoveToDraft}
                    className="w-full px-4 py-2 text-left text-sm text-gray-300 hover:bg-gray-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                    </svg>
                    Move to Draft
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

        {/* Card Body - same structure as WorkflowCard */}
        <div className="p-6">
          <div className="flex items-center justify-between">
            {/* Status + Type Pills - matching workflow cards exactly */}
            <div className="flex items-center gap-2">
              <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                item.published_to_marketplace 
                  ? 'bg-green-900/20 text-green-400 border border-green-600' 
                  : 'bg-blue-900/20 text-blue-400 border border-blue-600'
              }`}>
                {item.published_to_marketplace ? '🌟 Published' : '🔒 Private'}
              </span>
              <span className={`px-2 py-1 text-xs font-medium rounded-full border ${
                item.type === 'agent' 
                  ? 'border-purple-600 text-purple-300 bg-purple-900/20' 
                  : 'border-cyan-600 text-cyan-300 bg-cyan-900/20'
              }`}>
                {item.type === 'agent' ? 'Single Agent' : 'Multi Agent'}
              </span>
            </div>
            {/* Last Modified - matching workflow cards */}
            <div className="text-right">
              <p className="text-xs text-gray-400">Last modified</p>
              <p className="text-sm font-medium text-gray-300">
                {new Date(item.updated_at).toLocaleDateString()}
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  };



  const renderPublishModal = () => (
    <InformativeActionModal
      isOpen={showPublishModal}
      onClose={() => {
        setShowPublishModal(false);
        setPublishingItem(null);
      }}
      action="publish"
      itemName={publishingItem?.name || ''}
      itemType={publishingItem?.type || 'item'}
      onConfirm={handlePublishToMarketplace}
      loading={publishing}
    />
  );



  if (loading) {
    return (
      <div className="marketplace-loading">
        <div className="loading-spinner">Loading library...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="marketplace-error">
        <h2>Error loading library</h2>
        <p>{error}</p>
        <Button 
          onClick={() => window.location.reload()} 
          variant="primary"
        >
          Retry
        </Button>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Library</h1>
        <p className="text-gray-400">Your private collection of agents and workflows</p>
        
        {stats && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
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
            <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
              <div className="text-2xl font-bold text-green-400">{stats.published_to_marketplace}</div>
              <div className="text-sm text-gray-400">Published</div>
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
              placeholder="Search your library..."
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
            <div className="text-6xl mb-4">📚</div>
            <h3 className="text-xl font-semibold text-white mb-2">No items found</h3>
            <p className="text-gray-400">
              {searchQuery 
                ? "Try adjusting your search to find what you're looking for." 
                : "Your library is empty. Create some agents or workflows to get started!"
              }
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredItems.map(renderItemCard)}
          </div>
        )}
      </div>

      <LibraryDetailsModal
        isOpen={showItemModal}
        onClose={() => setShowItemModal(false)}
        item={selectedItem}
        onItemUpdated={handleItemUpdated}
      />
      {renderPublishModal()}
      
      <AgentExtractionModal
        isOpen={showExtractionModal}
        onClose={() => {
          setShowExtractionModal(false);
          setExtractingWorkflow(null);
        }}
        workflow={extractingWorkflow}
        source="library"
        onExtractComplete={handleItemUpdated}
      />
    </div>
  );
};

export default LibraryDashboard;



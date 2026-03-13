import React, { useState } from 'react';
import Modal from './Modal';
import Button from './Button';

const SystemGuideModal = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState('overview');

  const tabs = [
    { id: 'overview', name: 'Overview', icon: '🏠' },
    { id: 'workflows', name: 'Workflows', icon: '⚡' },
    { id: 'library', name: 'Library', icon: '📚' },
    { id: 'marketplace', name: 'Marketplace', icon: '🌐' }
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-100 mb-2">Agent Studio System Guide</h2>
        <p className="text-gray-400">Understanding workflows, library, and marketplace</p>
      </div>

      <div className="grid gap-4">
        {/* Workflows */}
        <div className="bg-gradient-to-r from-purple-900/20 to-purple-800/20 border border-purple-700/50 rounded-lg p-4">
          <div className="flex items-center gap-3 mb-2">
            <span className="text-2xl">⚡</span>
            <h3 className="text-lg font-semibold text-purple-300">Workflows (Draft)</h3>
          </div>
          <p className="text-gray-300 text-sm">
            Your active development space. Create, test, and iterate on agents with full access to configurations, 
            API keys, and custom settings. Perfect for experimentation and development.
          </p>
        </div>

        {/* Library */}
        <div className="bg-gradient-to-r from-blue-900/20 to-blue-800/20 border border-blue-700/50 rounded-lg p-4">
          <div className="flex items-center gap-3 mb-2">
            <span className="text-2xl">📚</span>
            <h3 className="text-lg font-semibold text-blue-300">Library (Private)</h3>
          </div>
          <p className="text-gray-300 text-sm">
            Your personal collection of completed agents and workflows. Stores both private configurations 
            (with your API keys) and public versions. Ready for deployment or sharing to marketplace.
          </p>
        </div>

        {/* Marketplace */}
        <div className="bg-gradient-to-r from-green-900/20 to-green-800/20 border border-green-700/50 rounded-lg p-4">
          <div className="flex items-center gap-3 mb-2">
            <span className="text-2xl">🌐</span>
            <h3 className="text-lg font-semibold text-green-300">Marketplace (Public)</h3>
          </div>
          <p className="text-gray-300 text-sm">
            Public templates for everyone to discover and use. Contains sanitized configurations with 
            placeholders for sensitive data. Clone to customize with your own settings.
          </p>
        </div>
      </div>

      <div className="bg-amber-900/20 border border-amber-700/50 rounded-lg p-4">
        <div className="flex items-start gap-2">
          <svg className="w-5 h-5 text-amber-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
          </svg>
          <div className="text-sm">
            <div className="text-amber-300 font-medium mb-1">Data Flow</div>
            <div className="text-amber-200/80">
              <strong>Workflows → Library:</strong> Move completed agents to your private library<br/>
              <strong>Library → Marketplace:</strong> Share sanitized versions publicly<br/>
              <strong>Marketplace → Workflows:</strong> Clone public templates to customize
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const renderWorkflows = () => (
    <div className="space-y-6">
      <div className="text-center">
        <div className="text-4xl mb-2">⚡</div>
        <h2 className="text-2xl font-bold text-purple-300 mb-2">Workflows (Draft)</h2>
        <p className="text-gray-400">Your development workspace</p>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Purpose</h3>
          <p className="text-gray-300 text-sm">
            Workflows are your active development environment where you create, test, and iterate on AI agents. 
            This is where you experiment with different configurations, test functionality, and refine your agents 
            before they're ready for production use.
          </p>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Key Features</h3>
          <ul className="text-gray-300 text-sm space-y-1">
            <li>• <strong>Full Configuration Access:</strong> Edit all settings, API keys, and parameters</li>
            <li>• <strong>Real-time Testing:</strong> Test your agents with actual API calls</li>
            <li>• <strong>Version Control:</strong> Save different versions and iterations</li>
            <li>• <strong>Debug Mode:</strong> Comprehensive debugging and logging</li>
            <li>• <strong>Custom Tools:</strong> Add and configure custom tools and integrations</li>
          </ul>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Best Practices</h3>
          <ul className="text-gray-300 text-sm space-y-1">
            <li>• Start with simple configurations and gradually add complexity</li>
            <li>• Test thoroughly before moving to library</li>
            <li>• Use descriptive names and documentation</li>
            <li>• Keep sensitive information secure</li>
            <li>• Archive completed workflows to keep workspace clean</li>
          </ul>
        </div>

        <div className="bg-purple-900/20 border border-purple-700/50 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-purple-300 mb-2">Next Steps</h3>
          <p className="text-purple-200 text-sm">
            Once your workflow is complete and tested, move it to your <strong>Library</strong> for long-term storage 
            and potential sharing. This preserves your work while keeping your workflow space organized.
          </p>
        </div>
      </div>
    </div>
  );

  const renderLibrary = () => (
    <div className="space-y-6">
      <div className="text-center">
        <div className="text-4xl mb-2">📚</div>
        <h2 className="text-2xl font-bold text-blue-300 mb-2">Library (Private)</h2>
        <p className="text-gray-400">Your personal collection</p>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Purpose</h3>
          <p className="text-gray-300 text-sm">
            Your Library is your personal collection of completed, tested agents and workflows. It serves as both 
            a storage system for your finished work and a staging area for items you might want to share publicly 
            on the Marketplace.
          </p>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Dual Configuration System</h3>
          <div className="space-y-3">
            <div className="bg-blue-900/20 border border-blue-700/50 rounded p-3">
              <h4 className="text-blue-300 font-medium mb-1">Private Configuration</h4>
              <p className="text-blue-200/80 text-sm">
                Contains your actual API keys, tokens, and sensitive settings. Only visible to you. 
                Used when you move items back to workflows for editing.
              </p>
            </div>
            <div className="bg-green-900/20 border border-green-700/50 rounded p-3">
              <h4 className="text-green-300 font-medium mb-1">Public Configuration</h4>
              <p className="text-green-200/80 text-sm">
                Sanitized version with placeholders like "your_api_key_here". Safe for sharing. 
                Used when publishing to marketplace.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Available Actions</h3>
          <ul className="text-gray-300 text-sm space-y-1">
            <li>• <strong>Move to Draft:</strong> Return to workflows for editing (uses private config)</li>
            <li>• <strong>Publish to Marketplace:</strong> Share publicly (uses sanitized config)</li>
            <li>• <strong>Download Code:</strong> Export as executable project</li>
            <li>• <strong>View Details:</strong> Inspect configurations and settings</li>
            <li>• <strong>Delete:</strong> Remove from library permanently</li>
          </ul>
        </div>

        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-blue-300 mb-2">Security & Privacy</h3>
          <p className="text-blue-200 text-sm">
            Your library items are completely private. Your sensitive configurations, API keys, and custom settings 
            are never exposed when sharing to marketplace - only sanitized, placeholder versions are made public.
          </p>
        </div>
      </div>
    </div>
  );

  const renderMarketplace = () => (
    <div className="space-y-6">
      <div className="text-center">
        <div className="text-4xl mb-2">🌐</div>
        <h2 className="text-2xl font-bold text-green-300 mb-2">Marketplace (Public)</h2>
        <p className="text-gray-400">Community templates</p>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Purpose</h3>
          <p className="text-gray-300 text-sm">
            The Marketplace is a public repository of agent and workflow templates that anyone can discover, 
            explore, and use. It's designed to foster community sharing and help users get started quickly 
            with proven configurations.
          </p>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">How It Works</h3>
          <div className="space-y-3">
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 rounded-full bg-green-600 flex items-center justify-center text-white text-xs font-bold">1</div>
              <div>
                <h4 className="text-green-300 font-medium">Browse & Discover</h4>
                <p className="text-gray-300 text-sm">Explore agents and workflows created by the community</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 rounded-full bg-green-600 flex items-center justify-center text-white text-xs font-bold">2</div>
              <div>
                <h4 className="text-green-300 font-medium">Clone Template</h4>
                <p className="text-gray-300 text-sm">Copy the template to your workflows as a starting point</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 rounded-full bg-green-600 flex items-center justify-center text-white text-xs font-bold">3</div>
              <div>
                <h4 className="text-green-300 font-medium">Customize</h4>
                <p className="text-gray-300 text-sm">Add your API keys, modify settings, and adapt to your needs</p>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-amber-900/20 border border-amber-700/50 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-amber-300 mb-2">Important: Sanitized Data</h3>
          <p className="text-amber-200 text-sm mb-2">
            All marketplace items contain <strong>sanitized configurations</strong> with placeholders:
          </p>
          <ul className="text-amber-200/80 text-sm space-y-1">
            <li>• API keys → "your_api_key_here"</li>
            <li>• Tokens → "your_token_here"</li>
            <li>• URLs → "your_url_here"</li>
            <li>• Passwords → "your_password_here"</li>
          </ul>
          <p className="text-amber-200 text-sm mt-2">
            You must replace these placeholders with your actual values after cloning.
          </p>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-gray-100 mb-2">Publishing Guidelines</h3>
          <ul className="text-gray-300 text-sm space-y-1">
            <li>• Ensure your agent works well before publishing</li>
            <li>• Write clear descriptions and documentation</li>
            <li>• Use appropriate tags for discoverability</li>
            <li>• Test that cloned versions work with placeholder values</li>
            <li>• Be respectful and helpful to the community</li>
          </ul>
        </div>

        <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-green-300 mb-2">Benefits</h3>
          <ul className="text-green-200 text-sm space-y-1">
            <li>• <strong>For Users:</strong> Quick start with proven templates</li>
            <li>• <strong>For Contributors:</strong> Share expertise and get community feedback</li>
            <li>• <strong>For Everyone:</strong> Accelerated learning and development</li>
          </ul>
        </div>
      </div>
    </div>
  );

  const renderContent = () => {
    switch (activeTab) {
      case 'workflows':
        return renderWorkflows();
      case 'library':
        return renderLibrary();
      case 'marketplace':
        return renderMarketplace();
      default:
        return renderOverview();
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="xl" title="">
      <div className="flex h-[600px]">
        {/* Sidebar */}
        <div className="w-48 border-r border-gray-700 pr-4">
          <div className="space-y-1">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full text-left px-3 py-2 rounded-lg text-sm flex items-center gap-2 transition-colors ${
                  activeTab === tab.id
                    ? 'bg-blue-600 text-white'
                    : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                }`}
              >
                <span>{tab.icon}</span>
                {tab.name}
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 pl-6 overflow-y-auto">
          {renderContent()}
        </div>
      </div>

      {/* Footer */}
      <div className="mt-6 pt-4 border-t border-gray-700 flex justify-end">
        <Button variant="outline" onClick={onClose}>
          Close
        </Button>
      </div>
    </Modal>
  );
};

export default SystemGuideModal;

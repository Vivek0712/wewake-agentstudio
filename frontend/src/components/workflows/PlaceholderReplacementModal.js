import React, { useState, useMemo } from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

const PlaceholderReplacementModal = ({ isOpen, onClose, agentData, onComplete }) => {
  const [replacements, setReplacements] = useState({});
  const [currentStep, setCurrentStep] = useState(0);

  // Find all placeholder values in the agent configuration
  const placeholders = useMemo(() => {
    const findPlaceholders = (obj, path = '') => {
      const found = [];
      
      if (typeof obj === 'object' && obj !== null) {
        for (const [key, value] of Object.entries(obj)) {
          const currentPath = path ? `${path}.${key}` : key;
          
          if (typeof value === 'string' && value.includes('your_') && value.includes('_here')) {
            found.push({
              path: currentPath,
              key: key,
              placeholder: value,
              category: getCategoryFromPath(currentPath),
              description: getDescriptionFromPath(currentPath),
              required: isRequiredField(currentPath),
              sensitive: isSensitiveField(key)
            });
          } else if (typeof value === 'object') {
            found.push(...findPlaceholders(value, currentPath));
          }
        }
      }
      
      return found;
    };

    return findPlaceholders(agentData || {});
  }, [agentData]);

  // Categorize placeholders for better organization
  const categorizedPlaceholders = useMemo(() => {
    const categories = {};
    placeholders.forEach(placeholder => {
      const category = placeholder.category;
      if (!categories[category]) {
        categories[category] = [];
      }
      categories[category].push(placeholder);
    });
    return categories;
  }, [placeholders]);

  const getCategoryFromPath = (path) => {
    if (path.includes('toolConfigurations')) return 'Tool Configurations';
    if (path.includes('customTools')) return 'Custom Tools';
    if (path.includes('mcp')) return 'MCP Clients';
    if (path.includes('memory')) return 'Memory System';
    if (path.includes('environmentVariables')) return 'Environment Variables';
    if (path.includes('sessionManager')) return 'Session Management';
    if (path.includes('stateManager')) return 'State Management';
    return 'General Configuration';
  };

  const getDescriptionFromPath = (path) => {
    const descriptions = {
      'toolConfigurations.web_search.api_key': 'API key for web search functionality',
      'toolConfigurations.email_sender.password': 'Password for email SMTP authentication',
      'toolConfigurations.database_query.connection_string': 'Database connection string with credentials',
      'mcp.clients.api_key': 'API key for MCP client authentication',
      'memory.config.api_key': 'API key for vector memory storage service',
      'environmentVariables.GLOBAL_API_KEY': 'Global API key for all services',
      'sessionManager.config.password': 'Password for session storage authentication',
      'stateManager.config.access_key': 'Access key for state storage service',
      'stateManager.config.secret_key': 'Secret key for state storage service'
    };
    
    return descriptions[path] || `Configuration value for ${path.split('.').pop()}`;
  };

  const isRequiredField = (path) => {
    const requiredPaths = [
      'toolConfigurations.web_search.api_key',
      'toolConfigurations.email_sender.password',
      'memory.config.api_key',
      'environmentVariables.GLOBAL_API_KEY'
    ];
    return requiredPaths.some(required => path.includes(required));
  };

  const isSensitiveField = (key) => {
    const sensitiveKeys = ['api_key', 'password', 'token', 'secret', 'credential'];
    return sensitiveKeys.some(sensitive => key.toLowerCase().includes(sensitive));
  };

  const handleReplacementChange = (path, value) => {
    setReplacements(prev => ({
      ...prev,
      [path]: value
    }));
  };

  const getReplacementStatus = () => {
    const requiredPlaceholders = placeholders.filter(p => p.required);
    const requiredReplaced = requiredPlaceholders.filter(p => replacements[p.path]?.trim()).length;
    const totalReplaced = Object.keys(replacements).filter(path => replacements[path]?.trim()).length;
    
    return {
      requiredReplaced,
      requiredTotal: requiredPlaceholders.length,
      totalReplaced,
      totalPlaceholders: placeholders.length,
      canProceed: requiredReplaced === requiredPlaceholders.length
    };
  };

  const applyReplacements = () => {
    if (!agentData) return agentData;
    
    const applyToObject = (obj) => {
      if (typeof obj === 'string' && obj.includes('your_') && obj.includes('_here')) {
        // Find replacement for this placeholder
        const matchingPlaceholder = placeholders.find(p => p.placeholder === obj);
        if (matchingPlaceholder && replacements[matchingPlaceholder.path]) {
          return replacements[matchingPlaceholder.path];
        }
        return obj;
      } else if (Array.isArray(obj)) {
        return obj.map(applyToObject);
      } else if (typeof obj === 'object' && obj !== null) {
        const result = {};
        for (const [key, value] of Object.entries(obj)) {
          result[key] = applyToObject(value);
        }
        return result;
      }
      return obj;
    };

    return applyToObject(agentData);
  };

  const handleComplete = () => {
    const updatedAgentData = applyReplacements();
    onComplete(updatedAgentData, replacements);
  };

  const status = getReplacementStatus();
  const categoryKeys = Object.keys(categorizedPlaceholders);

  if (!isOpen || placeholders.length === 0) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="xl" title="Replace Configuration Placeholders">
      <div className="space-y-6">
        {/* Header with progress */}
        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <svg className="w-6 h-6 text-blue-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div className="flex-1">
              <h3 className="text-blue-300 font-semibold mb-2">Configure Your Cloned Agent</h3>
              <p className="text-blue-200/80 text-sm mb-3">
                This agent contains placeholder values that need to be replaced with your actual configuration. 
                Placeholders are used to protect sensitive information in public marketplace templates.
              </p>
              
              <div className="flex items-center gap-4 text-sm">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-red-500"></div>
                  <span className="text-blue-200">Required: {status.requiredReplaced}/{status.requiredTotal}</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-gray-500"></div>
                  <span className="text-blue-200">Optional: {status.totalReplaced - status.requiredReplaced}/{status.totalPlaceholders - status.requiredTotal}</span>
                </div>
              </div>
              
              {/* Progress bar */}
              <div className="mt-3 bg-blue-900/40 rounded-full h-2">
                <div 
                  className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${(status.totalReplaced / status.totalPlaceholders) * 100}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Category tabs */}
        {categoryKeys.length > 1 && (
          <div className="border-b border-gray-700">
            <nav className="flex space-x-8">
              {categoryKeys.map((category, index) => {
                const categoryPlaceholders = categorizedPlaceholders[category];
                const categoryReplaced = categoryPlaceholders.filter(p => replacements[p.path]?.trim()).length;
                const isActive = currentStep === index;
                
                return (
                  <button
                    key={category}
                    onClick={() => setCurrentStep(index)}
                    className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
                      isActive
                        ? 'border-blue-500 text-blue-400'
                        : 'border-transparent text-gray-400 hover:text-gray-300 hover:border-gray-300'
                    }`}
                  >
                    {category}
                    <span className={`ml-2 px-2 py-0.5 rounded-full text-xs ${
                      categoryReplaced === categoryPlaceholders.length
                        ? 'bg-green-900/50 text-green-300'
                        : categoryReplaced > 0
                        ? 'bg-yellow-900/50 text-yellow-300'
                        : 'bg-gray-700 text-gray-300'
                    }`}>
                      {categoryReplaced}/{categoryPlaceholders.length}
                    </span>
                  </button>
                );
              })}
            </nav>
          </div>
        )}

        {/* Current category placeholders */}
        <div className="space-y-4 max-h-96 overflow-y-auto">
          {categoryKeys.length > 0 && categorizedPlaceholders[categoryKeys[currentStep]]?.map((placeholder, index) => {
            const hasReplacement = replacements[placeholder.path]?.trim();
            
            return (
              <div
                key={placeholder.path}
                className={`border rounded-lg p-4 transition-colors ${
                  placeholder.required
                    ? hasReplacement
                      ? 'border-green-600 bg-green-900/10'
                      : 'border-red-600 bg-red-900/10'
                    : hasReplacement
                    ? 'border-blue-600 bg-blue-900/10'
                    : 'border-gray-700 bg-gray-800/50'
                }`}
              >
                <div className="flex items-start gap-3">
                  <div className={`w-3 h-3 rounded-full mt-1.5 flex-shrink-0 ${
                    placeholder.required ? 'bg-red-500' : 'bg-gray-500'
                  }`} />
                  
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <h4 className="font-medium text-gray-100">{placeholder.key}</h4>
                      {placeholder.required && (
                        <span className="px-2 py-0.5 bg-red-900/50 text-red-300 text-xs rounded-full">
                          Required
                        </span>
                      )}
                      {placeholder.sensitive && (
                        <span className="px-2 py-0.5 bg-amber-900/50 text-amber-300 text-xs rounded-full">
                          Sensitive
                        </span>
                      )}
                    </div>
                    
                    <p className="text-gray-400 text-sm mb-3">{placeholder.description}</p>
                    
                    <div className="space-y-2">
                      <div className="text-xs text-gray-500">
                        Current placeholder: <code className="bg-gray-700 px-2 py-1 rounded">{placeholder.placeholder}</code>
                      </div>
                      
                      <div className="space-y-1">
                        <label className="block text-sm font-medium text-gray-300">
                          Your {placeholder.sensitive ? 'secure ' : ''}value:
                        </label>
                        <input
                          type={placeholder.sensitive ? 'password' : 'text'}
                          value={replacements[placeholder.path] || ''}
                          onChange={(e) => handleReplacementChange(placeholder.path, e.target.value)}
                          placeholder={`Enter your ${placeholder.key.toLowerCase()}...`}
                          className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:border-blue-500 focus:outline-none"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer with actions */}
        <div className="border-t border-gray-700 pt-4">
          <div className="flex items-center justify-between">
            <div className="text-sm text-gray-400">
              {!status.canProceed && (
                <span className="text-red-400">
                  ⚠️ Please fill in all required fields to continue
                </span>
              )}
              {status.canProceed && status.totalReplaced < status.totalPlaceholders && (
                <span className="text-yellow-400">
                  ✓ Ready to proceed. {status.totalPlaceholders - status.totalReplaced} optional fields remain
                </span>
              )}
              {status.totalReplaced === status.totalPlaceholders && (
                <span className="text-green-400">
                  ✓ All placeholders configured!
                </span>
              )}
            </div>
            
            <div className="flex gap-3">
              <Button variant="outline" onClick={onClose}>
                Cancel
              </Button>
              <Button
                variant="primary"
                onClick={handleComplete}
                disabled={!status.canProceed}
              >
                Apply Configuration
              </Button>
            </div>
          </div>
        </div>
      </div>
    </Modal>
  );
};

export default PlaceholderReplacementModal;

import React, { useState, useEffect, useCallback } from 'react';
import Modal from '../ui/Modal';
import agentApi from '../../services/api/agentApi';
import JSZip from 'jszip';
import workflowService from '../../services/workflowService';

// Import all step components
import AgentIdentityStep from './steps/AgentIdentityStep';
import ModelProviderStep from './steps/ModelProviderStep';
import ModelCapabilitiesStep from './steps/ModelCapabilitiesStep';
import ToolsStep from './steps/ToolsStep';
import RuntimeStep from './steps/RuntimeStep';
import MemoryStep from './steps/MemoryStep';
import SystemPromptStep from './steps/SystemPromptStep';
// RoleSelectionStep removed - agents are created independently, roles assigned at workflow level
import SaveStep from './steps/SaveStep';
import DebugTab from './DebugTab';
import SaveChoiceModal from './SaveChoiceModal';

import { buildProject } from '../../utils/projectGenerator';

// Helper function to get steps based on workflow type
// Always use the same steps - keep agent builder independent of workflow context
const getSteps = (workflow) => {
  // Base steps - same for all workflows (single-agent and multi-agent)
  // Agents are created independently; role assignment happens at workflow level
  return [
    { id: 'identity', name: 'Agent Identity', component: AgentIdentityStep },
    { id: 'model', name: 'Model Provider', component: ModelProviderStep },
    { id: 'capabilities', name: 'Model Capabilities', component: ModelCapabilitiesStep },
    { id: 'tools', name: 'Tools', component: ToolsStep },
    { id: 'mcp', name: 'MCP Configuration', component: RuntimeStep },
    { id: 'memory', name: 'Memory Configuration', component: MemoryStep },
    { id: 'systemPrompt', name: 'System Prompt', component: SystemPromptStep },
    { id: 'save', name: 'Summary', component: SaveStep }
  ];
};

const AgentBuilder = ({ isOpen, onClose, workflowId, onSave, workflow, initialStep, initialAgentData, initialAgentIndex }) => {
  // Get steps based on workflow type - use useMemo to avoid recalculating
  const steps = React.useMemo(() => getSteps(workflow), [workflow]);
  const [currentStep, setCurrentStep] = useState(0);

  const [validationErrors, setValidationErrors] = useState({});
  // Fullscreen overlays
  const [isDebugOpen, setIsDebugOpen] = useState(false);
  const [generateProjectStructure, setGenerateProjectStructure] = useState(null);
  const [showSaveChoice, setShowSaveChoice] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [isPublishingToLibrary, setIsPublishingToLibrary] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [showSaveConfirmation, setShowSaveConfirmation] = useState(false);


  const [agentData, setAgentData] = useState({
    id: null,
    name: '',
    description: '',
    purpose: '',
    hints: '',
    modelProvider: 'bedrock',
            modelId: 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    region: 'us-west-2',
    temperature: 0.7,
    maxTokens: 4096,
    topP: 0.8,
    streaming: true,
    modelCapabilities: {
      streaming: false,
      guardrails: {
        enabled: false,
        guardrailId: 'us.guardrail.v1:0',
        guardrailVersion: 'DRAFT',
        guardrailTrace: 'enabled',
        guardrailStreamProcessingMode: 'sync',
        guardrailRedactInput: true,
        guardrailRedactInputMessage: '[User input redacted.]',
        guardrailRedactOutput: false,
        guardrailRedactOutputMessage: '[Assistant output redacted.]'
      },
      promptCaching: {
        enabled: false,
        mode: 'default'
      },
      toolCaching: {
        enabled: false,
        mode: 'default'
      },
      reasoning: {
        enabled: false,
        budgetTokens: 4096
      },
      multimodal: {
        enabled: false,
        supportedFormats: ['image', 'document']
      }
    },
    sessionManager: {
      enabled: false,
      type: 'default',
      config: ''
    },
    stateManager: {
      enabled: false,
      type: 'default',
      config: ''
    },
    hooks: {
      enabled: false,
      types: [],
      code: ''
    },
    conversationManager: {
      enabled: false,
      type: 'sliding_window',
      windowSize: 10,
      shouldTruncateResults: true,
      summaryRatio: 0.3,
      preserveRecentMessages: 10,
      customSystemPrompt: ''
    },
    selectedTools: [],
    selectedAdvancedTools: [],
    customTools: [],
    mcpTools: [],
    toolConfigurations: {},
    placeholderConfig: {},

    autoLoadTools: false,
    toolsDirectory: './tools/',
    asyncToolSupport: false,
    mcp: {
      enabled: false,
      transportType: 'stdio',
      command: '',
      args: '',
      url: '',
      selectedServer: '',
      clients: [],
      placeholderConfig: {}
    },
    agentCore: {
      enabled: false
    },
    memory: {
      enabled: false,
      provider: 'agentcore',
      memoryId: '',
      mem0Enabled: false,
      actorIdConfig: {
        mode: 'runtime_dynamic',
        value: '',
        generated: ''
      },
      sessionIdConfig: {
        mode: 'runtime_dynamic',
        value: '',
        generateNew: true
      },
      placeholderConfig: {}
    },
    components: [],
    runtime: 'local',
    systemPrompt: 'You are a helpful AI assistant.',
    lastSavedStep: 0
  });

  // Get workflowId from either prop or workflow object
  const effectiveWorkflowId = workflowId || (workflow ? workflow.workflow_id : null);
  
  console.log('🔧 AgentBuilder Debug:', {
    hasWorkflow: !!workflow,
    workflowKeys: workflow ? Object.keys(workflow) : [],
    workflowId: workflow?.workflow_id,
    effectiveWorkflowId,
    isOpen,
    workflowData: workflow
  });

  // Data migration function to convert old structure to new structure
  const migrateLegacyData = (data) => {
    const migratedData = { ...data };
    
    // Migrate old caching structure to new modelCapabilities structure
    if (data.caching && !data.modelCapabilities) {
      console.log('🔄 Migrating legacy caching structure to modelCapabilities');
      migratedData.modelCapabilities = {
        ...migratedData.modelCapabilities,
        promptCaching: {
          enabled: data.caching.enabled || false,
          mode: data.caching.cachePrompt || 'default'
        },
        toolCaching: {
          enabled: data.caching.enabled || false,
          mode: data.caching.cacheTools || 'default'
        }
      };
      // Remove old caching structure
      delete migratedData.caching;
    }
    
    // Migrate old capabilities structure to new modelCapabilities structure
    if (data.capabilities && !data.modelCapabilities) {
      console.log('🔄 Migrating legacy capabilities structure to modelCapabilities');
      migratedData.modelCapabilities = {
        ...migratedData.modelCapabilities,
        ...data.capabilities
      };
      // Remove old capabilities structure
      delete migratedData.capabilities;
    }
    
    return migratedData;
  };

  const loadBuilderState = useCallback(async () => {
    try {
      console.log('🔍 Loading builder state for workflow:', effectiveWorkflowId);
      console.log('🔍 Workflow object available:', !!workflow);
      
      if (!effectiveWorkflowId) {
        console.warn('⚠️ No effectiveWorkflowId available, cannot load builder state');
        return;
      }
      
      // CRITICAL: Only load builder state when editing an existing agent
      // For new agents (initialAgentIndex === null), skip builder state loading entirely
      if (initialAgentIndex === null) {
        console.log('🆕 Creating NEW agent - skipping ALL workflow data loading');
        return;
      }
      
      // For editing existing agents, initialize with workflow data
      if (workflow && initialAgentIndex !== null) {
        console.log('📋 Loading workflow details (keys):', Object.keys(workflow));
        console.log('📋 Workflow name:', workflow.name);
        console.log('📋 Workflow description:', workflow.description);
        
        // Only set workflow-level data if this is a single-agent workflow
        // For multi-agent workflows, each agent has its own name/description
        const isSingleAgent = workflow.type === 'single_agent';
        
        if (isSingleAgent) {
          // Single-agent: workflow name = agent name
          setAgentData(prevData => ({
            ...prevData,
            name: workflow.name || '',
            description: workflow.description || '',
            lastSavedStep: 0
          }));
        } else {
          // Multi-agent: agent will have its own name/description, don't use workflow name
          setAgentData(prevData => ({
            ...prevData,
            lastSavedStep: 0
          }));
        }
      }
      
      console.log('🌐 Calling API to get builder state for EXISTING agent...');
      const response = await agentApi.getBuilderState(effectiveWorkflowId);
      console.log('📥 API Response:', response);
      console.log('📥 API Response success:', response?.success);
      console.log('📥 API Response has builder_state:', !!response?.builder_state);
      
      if (response.success && response.builder_state) {
        console.log('✅ Builder state loaded successfully:', response.builder_state);
        
        // Migrate legacy data structure if needed
        const migratedData = migrateLegacyData(response.builder_state);
        console.log('🔄 Migrated data:', migratedData);
        console.log('🔧 Debug: MCP in migrated data:', migratedData.mcp);
        
        setAgentData(prevData => {
          const newData = {
            ...prevData,
            ...migratedData,
            // Ensure we preserve workflow info if it exists
            ...(workflow && {
              name: migratedData.name || workflow.name || prevData.name,
              description: migratedData.description || workflow.description || prevData.description,
            })
          };
          console.log('🔧 Debug: Final agentData after merge:', newData.mcp);
          return newData;
        });
        // Clamp the step index to valid range (steps will be calculated below)
        const calculatedSteps = getSteps(workflow);
        setCurrentStep(
          Math.max(0, Math.min(migratedData.lastSavedStep || 0, calculatedSteps.length - 1))
        );
      } else {
        console.log('⚠️ No builder state found, checking for agent configuration in workflow');
        
        // If no builder state but we have agent configuration in workflow, try to use it
        // Load the agent at the specific index when editing an existing agent
        if (workflow && workflow.configuration && workflow.configuration.agents && workflow.configuration.agents.length > 0 && initialAgentIndex !== null) {
          // Get the agent at the specific index (not just the first one)
          const agents = workflow.configuration.agents;
          const agentIndex = typeof initialAgentIndex === 'number' ? initialAgentIndex : 0;
          
          if (agentIndex >= 0 && agentIndex < agents.length) {
            const targetAgent = agents[agentIndex];
            console.log(`📋 Found agent configuration at index ${agentIndex}, using as builder state:`, targetAgent);
            
            // Extract the complete agent configuration, handling both top-level and nested structure
            const agentConfig = targetAgent.configuration || targetAgent;
            console.log('🔧 Agent configuration extracted:', agentConfig);
            
            // Determine if this is a single-agent workflow
            const isSingleAgent = workflow.type === 'single_agent';
            
            // Create builder state from agent configuration
            // For single-agent: workflow name = agent name
            // For multi-agent: use agent's own name
            const agentName = isSingleAgent 
              ? (workflow.name || targetAgent.name || agentConfig.name || '')
              : (targetAgent.name || agentConfig.name || '');
            const agentDescription = isSingleAgent
              ? (workflow.description || targetAgent.description || agentConfig.description || '')
              : (targetAgent.description || agentConfig.description || '');
            
            const agentBuilderState = {
              // Spread the complete agent configuration first to preserve all fields
              ...agentConfig,
              // Then override with any top-level fields that might be more specific
              ...targetAgent,
              // Ensure name/description takes precedence based on workflow type
              name: agentName,
              description: agentDescription,
              // Preserve source references from the agent configuration
              sourceAgentId: targetAgent.sourceAgentId || agentConfig.sourceAgentId,
              sourceVersion: targetAgent.sourceVersion || agentConfig.sourceVersion,
              sourceLibraryItemId: targetAgent.sourceLibraryItemId || agentConfig.sourceLibraryItemId,
              restoredFromLibrary: targetAgent.restoredFromLibrary || agentConfig.restoredFromLibrary || false,
              lastSavedStep: 7 // Set to final step since it's a complete agent from library/marketplace
            };
            
            setAgentData(prevData => ({
              ...prevData,
              ...agentBuilderState
            }));
            
            // Set to final step since this is a complete agent
            const calculatedSteps = getSteps(workflow);
            setCurrentStep(Math.min(agentBuilderState.lastSavedStep || 7, calculatedSteps.length - 1));
          } else {
            console.log(`⚠️ Agent index ${agentIndex} out of range (${agents.length} agents available)`);
          }
        } else {
          console.log('⚠️ No agent configuration found, using workflow data only');
        }
      }
    } catch (error) {
      console.error('❌ Failed to load builder state:', error);
      // Fallback to workflow data if API fails
      if (workflow) {
        console.log('🔧 Debug: Using fallback workflow data, MCP config:', workflow.mcp);
        
        // Check if workflow has agent configuration to use as fallback
        let fallbackData = {
          name: workflow.name || '',
          description: workflow.description || '',
          mcp: workflow.mcp || { enabled: false, clients: [] },
          lastSavedStep: 0
        };
        
        // Only use agent data if we're editing an existing agent (initialAgentIndex is not null)
        if (workflow.configuration && workflow.configuration.agents && workflow.configuration.agents.length > 0 && initialAgentIndex !== null) {
          // Get the agent at the specific index (not just the first one)
          const agents = workflow.configuration.agents;
          const agentIndex = typeof initialAgentIndex === 'number' ? initialAgentIndex : 0;
          
          if (agentIndex >= 0 && agentIndex < agents.length) {
            const targetAgent = agents[agentIndex];
            console.log(`🔧 Debug: Using agent configuration at index ${agentIndex} from workflow as fallback:`, targetAgent);
            
            // Extract the complete agent configuration, handling both top-level and nested structure
            const agentConfig = targetAgent.configuration || targetAgent;
            console.log('🔧 Agent configuration extracted for fallback:', agentConfig);
            
            // Determine if this is a single-agent workflow
            const isSingleAgent = workflow.type === 'single_agent';
            
            // For single-agent: workflow name = agent name
            // For multi-agent: use agent's own name
            const agentName = isSingleAgent
              ? (workflow.name || targetAgent.name || agentConfig.name || fallbackData.name)
              : (targetAgent.name || agentConfig.name || fallbackData.name);
            const agentDescription = isSingleAgent
              ? (workflow.description || targetAgent.description || agentConfig.description || fallbackData.description)
              : (targetAgent.description || agentConfig.description || fallbackData.description);
            
            fallbackData = {
              ...fallbackData,
              // Spread the complete agent configuration first to preserve all fields
              ...agentConfig,
              // Then override with any top-level fields that might be more specific
              ...targetAgent,
              // Ensure name/description takes precedence based on workflow type
              name: agentName,
              description: agentDescription,
              // Preserve source references from the agent configuration
              sourceAgentId: targetAgent.sourceAgentId || agentConfig.sourceAgentId,
              sourceVersion: targetAgent.sourceVersion || agentConfig.sourceVersion,
              sourceLibraryItemId: targetAgent.sourceLibraryItemId || agentConfig.sourceLibraryItemId,
              restoredFromLibrary: targetAgent.restoredFromLibrary || agentConfig.restoredFromLibrary || false,
              lastSavedStep: 7 // Set to final step since it's a complete agent
            };
          }
        }
        
        setAgentData(prevData => ({
          ...prevData,
          ...fallbackData
        }));
        
        // Set appropriate step
        const calculatedSteps = getSteps(workflow);
        setCurrentStep(Math.min(fallbackData.lastSavedStep || 0, calculatedSteps.length - 1));
      }
    }
  }, [effectiveWorkflowId, workflow, initialAgentIndex]);

  // Draft auto-save feature removed - workflows are now saved as 'private' by default

  // Load existing builder state when workflow is opened
  // Only load builder state if we're editing an existing agent (initialAgentIndex is not null)
  useEffect(() => {
    if (isOpen && effectiveWorkflowId && initialAgentIndex !== null) {
      loadBuilderState();
    }
  }, [isOpen, effectiveWorkflowId, initialAgentIndex, loadBuilderState]);

  // Reset agentData to fresh defaults when creating a NEW agent
  // This ensures we don't inherit any configuration from existing agents
  useEffect(() => {
    if (isOpen && initialAgentIndex === null) {
      console.log('🆕 Creating NEW agent - resetting to fresh defaults');
      
      // Get default agentData structure
      const defaultAgentData = {
        id: null,
        name: '',
        description: '',
        purpose: '',
        hints: '',
        modelProvider: 'bedrock',
        modelId: 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
        region: 'us-west-2',
        temperature: 0.7,
        maxTokens: 4096,
        topP: 0.8,
        streaming: true,
        modelCapabilities: {
          streaming: false,
          guardrails: {
            enabled: false,
            guardrailId: 'us.guardrail.v1:0',
            guardrailVersion: 'DRAFT',
            guardrailTrace: 'enabled',
            guardrailStreamProcessingMode: 'sync',
            guardrailRedactInput: true,
            guardrailRedactInputMessage: '[User input redacted.]',
            guardrailRedactOutput: false,
            guardrailRedactOutputMessage: '[Assistant output redacted.]'
          },
          promptCaching: {
            enabled: false,
            mode: 'default'
          },
          toolCaching: {
            enabled: false,
            mode: 'default'
          },
          reasoning: {
            enabled: false,
            budgetTokens: 4096
          },
          multimodal: {
            enabled: false,
            supportedFormats: ['image', 'document']
          }
        },
        sessionManager: {
          enabled: false,
          type: 'default',
          config: ''
        },
        stateManager: {
          enabled: false,
          type: 'default',
          config: ''
        },
        hooks: {
          enabled: false,
          types: [],
          code: ''
        },
        conversationManager: {
          enabled: false,
          type: 'sliding_window',
          windowSize: 10,
          shouldTruncateResults: true,
          summaryRatio: 0.3,
          preserveRecentMessages: 10,
          customSystemPrompt: ''
        },
        selectedTools: [],
        selectedAdvancedTools: [],
        customTools: [],
        mcpTools: [],
        toolConfigurations: {},
        placeholderConfig: {},
        autoLoadTools: false,
        toolsDirectory: './tools/',
        asyncToolSupport: false,
        mcp: {
          enabled: false,
          transportType: 'stdio',
          command: '',
          args: '',
          url: '',
          selectedServer: '',
          clients: [],
          placeholderConfig: {}
        },
        agentCore: {
          enabled: false
        },
        memory: {
          enabled: false,
          provider: 'agentcore',
          memoryId: '',
          mem0Enabled: false,
          actorIdConfig: {
            mode: 'runtime_dynamic',
            value: '',
            generated: ''
          },
          sessionIdConfig: {
            mode: 'runtime_dynamic',
            value: '',
            generateNew: true
          },
          placeholderConfig: {}
        },
        components: [],
        runtime: 'local',
        systemPrompt: 'You are a helpful AI assistant.',
        lastSavedStep: 0
      };
      
      // Apply only name/description from initialAgentData if provided
      const freshAgentData = {
        ...defaultAgentData,
        name: (initialAgentData?.name || '').trim() || '',
        description: (initialAgentData?.description || '').trim() || ''
      };
      
      setAgentData(freshAgentData);
      setCurrentStep(0);
      console.log('✅ NEW agent initialized with fresh defaults:', {
        name: freshAgentData.name,
        description: freshAgentData.description
      });
    }
  }, [isOpen, initialAgentIndex, initialAgentData]);
  
  // Apply initial agent data for EXISTING agents (editing)
  useEffect(() => {
    if (isOpen && initialAgentIndex !== null && initialAgentData) {
      console.log('✏️ Editing EXISTING agent - merging with existing data');
      setAgentData(prev => ({ ...prev, ...initialAgentData }));
    }
  }, [isOpen, initialAgentIndex, initialAgentData]);

  // Jump to a specific step if requested
  useEffect(() => {
    if (isOpen && typeof initialStep === 'number') {
      const calculatedSteps = getSteps(workflow);
      const clamped = Math.max(0, Math.min(initialStep, calculatedSteps.length - 1));
      setCurrentStep(clamped);
    }
  }, [isOpen, initialStep, workflow]);

  const handleStepChange = (stepIndex) => {
    // Validate current step before allowing navigation
    if (stepIndex > currentStep) {
      const errors = validateCurrentStep();
      setValidationErrors(errors);
      if (Object.keys(errors).length > 0) {
        console.log('❌ Validation errors when trying to jump to step:', stepIndex, errors);
        alert(`Please complete the current step first:\n${Object.values(errors).join('\n')}`);
        return;
      }
    }
    
    setValidationErrors({}); // Clear errors on successful navigation
    setCurrentStep(stepIndex);
  };

  const updateAgentData = React.useCallback((updates) => {
    setAgentData(prev => ({ ...prev, ...updates }));
  }, []);

  const handleGenerateProjectStructure = useCallback((generateFunction) => {
    setGenerateProjectStructure(() => generateFunction);
  }, []);





  // Validation function for required fields
  const validateCurrentStep = () => {
    const errors = {};
    
    switch (currentStep) {
      case 0: // Agent Identity
        if (!agentData.name?.trim()) {
          errors.name = 'Agent name is required';
        }
        if (!agentData.description?.trim()) {
          errors.description = 'Agent description is required';
        }
        break;
        
      case 1: // Model Provider
        if (!agentData.modelProvider) {
          errors.modelProvider = 'Model provider is required';
        }
        if (!agentData.modelId) {
          errors.modelId = 'Model selection is required';
        }
        break;
        
      case 2: // Model Capabilities
        const capabilities = agentData.modelCapabilities || {};
        const hasEnabledCapabilities = Object.keys(capabilities).some(key => 
          capabilities[key] && typeof capabilities[key] === 'object' 
            ? Object.values(capabilities[key]).some(val => val) 
            : capabilities[key]
        );
        if (!hasEnabledCapabilities) {
          errors.modelCapabilities = 'At least one model capability must be selected';
        }
        break;
        
      case 3: // Tools
        // Optional step - no validation required
        break;
        
      case 4: // MCP Configuration
        // Optional step - no validation required
        break;
        
      case 5: // Memory Configuration
        // Optional step - no validation required
        break;
        
      case 6: // System Prompt
        if (!agentData.systemPrompt?.trim()) {
          errors.systemPrompt = 'System prompt is required';
        }
        break;
        
      default:
        break;
    }
    
    return errors;
  };

  const handleNext = () => {
    const errors = validateCurrentStep();
    setValidationErrors(errors);
    
    if (Object.keys(errors).length > 0) {
      console.log('❌ Validation errors:', errors);
      alert(`Please fix the following errors:\n${Object.values(errors).join('\n')}`);
      return;
    }
    
    setValidationErrors({}); // Clear errors on successful navigation
    const calculatedSteps = getSteps(workflow);
    if (currentStep < calculatedSteps.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handlePrevious = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
      setValidationErrors({}); // Clear errors when going back
    }
  };

  // const handleSave = async () => {
  //   const errors = validateCurrentStep();
  //   setValidationErrors(errors);
  //   
  //   if (Object.keys(errors).length > 0) {
  //     console.log('❌ Validation errors before save:', errors);
  //     alert(`Please fix the following errors before saving:\n${Object.values(errors).join('\n')}`);
  //     return;
  //   }
  //   
  //   setValidationErrors({}); // Clear errors on successful save
  //   
  //   try {
  //     console.log('💾 Saving agent configuration:', agentData);
  //     
  //     // Save the current state as a draft first
  //     await saveDraft();
  //     
  //     // Then save the final configuration
  //     const result = await agentApi.createAgent({
  //       ...agentData,
  //       workflowId: effectiveWorkflowId
  //     });
  //     
  //     if (result.success) {
  //       console.log('✅ Agent saved successfully:', result);
  //         onSave && onSave(result.agent);
  //         onClose();
  //       } else {
  //         console.error('❌ Failed to save agent:', result.error);
  //         alert('Failed to save agent: ' + (result.error || 'Unknown error'));
  //       }
  //     } catch (error) {
  //       console.error('❌ Error saving agent:', error);
  //       alert('Failed to save agent: ' + error.message);
  //     }
  //   };

  const handleClose = () => {
    // Close without saving (user should use "Save Agent" button)
    onClose();
  };

  const handleCreateAgent = async () => {
    // Show confirmation modal first
    setShowSaveConfirmation(true);
  };

  const handleConfirmSave = async () => {
    setShowSaveConfirmation(false);
    setIsSaving(true);
    
    try {
      console.log('💾 Saving agent to workflow...');
      console.log('   Step 1: Store agent separately in agents table');
      console.log('   Step 2: Store agent_id reference in workflow');
      
      if (!effectiveWorkflowId) {
        console.warn('⚠️ No workflow ID, cannot save agent');
        alert('No workflow ID found. Please create a workflow first.');
        return;
      }

      // STEP 1: Create or update agent in agents table with full configuration
      // Generate a unique agent ID if one doesn't exist
      const agentId = agentData.id || `agent_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      
      console.log(`📝 Agent ID: ${agentId}`);
      
      // Build complete agent configuration for agents table
      const completeAgentConfiguration = {
        // Basic identification
        id: agentId,
        name: agentData.name,
        description: agentData.description,
        purpose: agentData.purpose,
        hints: agentData.hints,
        
        // Model configuration
        modelProvider: agentData.modelProvider,
        modelId: agentData.modelId,
        region: agentData.region,
        temperature: agentData.temperature,
        maxTokens: agentData.maxTokens,
        topP: agentData.topP,
        streaming: agentData.streaming,
        modelCapabilities: agentData.modelCapabilities,
        
        // Prompts and instructions
        systemPrompt: agentData.systemPrompt,
        
        // Tools
        selectedTools: agentData.selectedTools || [],
        selectedAdvancedTools: agentData.selectedAdvancedTools || [],
        customTools: agentData.customTools || [],
        toolConfigurations: agentData.toolConfigurations || {},
        
        // MCP Configuration
        mcp: agentData.mcp || {},
        
        // Memory Configuration
        memory: agentData.memory || {},
        
        // Metadata
        created_at: agentData.created_at || new Date().toISOString(),
        updated_at: new Date().toISOString(),
        
        // Source tracking
        sourceAgentId: agentData.sourceAgentId || null,
        sourceVersion: agentData.sourceVersion || null,
        sourceLibraryItemId: agentData.sourceLibraryItemId || null,
        restoredFromLibrary: agentData.restoredFromLibrary || false,
        
        // Full original data for complete preservation
        lastSavedStep: currentStep
      };

      // STEP 1: Store agent in agents table (create or update)
      // Use DynamoDBService.create_agent/update_agent which handles S3 storage properly
      let savedAgentId = agentId;
      
      // Check if agent already exists in the database before deciding to create or update
      // For single-agent workflows, initialAgentIndex is typically 0 (not null)
      // So we check if we have an agentId and try to fetch it
      let agentExists = false;
      if (agentId) {
        try {
          const existingAgent = await agentApi.getAgent(agentId);
          agentExists = existingAgent && existingAgent.success && existingAgent.agent;
          if (agentExists) {
            console.log(`✅ Agent ${agentId} exists in database`);
          } else {
            console.log(`ℹ️ Agent ${agentId} does not exist in database yet`);
          }
        } catch (e) {
          // Agent doesn't exist or couldn't be fetched - this is OK, we'll create it
          agentExists = false;
          console.log(`ℹ️ Agent ${agentId} check failed (will create):`, e.message);
        }
      } else {
        console.log(`ℹ️ No agent ID provided, will create new agent`);
      }
      
      if (agentExists) {
        // Editing existing agent - update it
        console.log(`✏️ Updating existing agent ${agentId} in agents table...`);
        const updateResult = await agentApi.updateAgent(agentId, {
          name: completeAgentConfiguration.name,
          description: completeAgentConfiguration.description,
          lastSavedStep: completeAgentConfiguration.lastSavedStep,
          configuration: completeAgentConfiguration,
          status: 'draft'
        });
        
        if (!updateResult.success) {
          throw new Error(updateResult.message || 'Failed to update agent');
        }
        savedAgentId = updateResult.agent?.id || agentId;
        console.log(`✅ Agent updated in agents table: ${savedAgentId}`);
      } else {
        // Creating new agent (or agent doesn't exist yet)
        console.log(`➕ Creating new agent ${agentId} in agents table...`);
        const createResult = await agentApi.createAgent({
          id: agentId,
          name: completeAgentConfiguration.name,
          description: completeAgentConfiguration.description,
          lastSavedStep: completeAgentConfiguration.lastSavedStep,
          configuration: completeAgentConfiguration,
          status: 'draft'
        });
        
        if (!createResult.success) {
          throw new Error(createResult.message || 'Failed to create agent');
        }
        savedAgentId = createResult.agent?.id || agentId;
        // Update agentData with the returned agent ID
        setAgentData(prev => ({ ...prev, id: savedAgentId }));
        console.log(`✅ Agent created in agents table: ${savedAgentId}`);
      }

      // STEP 2: Update workflow with agent_id reference only (not full configuration)
      // Fetch latest workflow to avoid overwriting concurrent changes
      const current = await workflowService.getWorkflow(effectiveWorkflowId);
      if (!current.success) {
        alert(current.error || 'Failed to load workflow');
        onClose();
        return;
      }

      const existingConfig = current.workflow?.configuration || {};
      const existingAgentIds = current.workflow?.agent_ids || [];
      
      // Determine if we're editing or creating
      const idx = (typeof initialAgentIndex === 'number')
        ? initialAgentIndex
        : -1;

      // STEP 2: Update workflow with agent_id reference only (not full configuration)
      // Update agent_ids array
      const newAgentIds = [...existingAgentIds];
      if (idx >= 0 && idx < newAgentIds.length) {
        // Editing existing agent - replace agent_id at index
        newAgentIds[idx] = savedAgentId;
        console.log(`✏️ Updating agent reference at index ${idx} -> ${savedAgentId}`);
      } else {
        // Adding new agent - append agent_id
        newAgentIds.push(savedAgentId);
        console.log(`➕ Adding new agent reference (total: ${newAgentIds.length}) -> ${savedAgentId}`);
      }
      
      // For UI compatibility, maintain lightweight agent metadata in configuration.agents
      // Full agent configurations are stored separately in agents table (not in workflow)
      const existingAgents = Array.isArray(existingConfig.agents) ? existingConfig.agents : [];
      
      // Agent role assignment happens automatically at workflow level
      // Agents are created independently - role is assigned when agent is added to workflow
      const workflowType = current.workflow?.type || 'single_agent';
      const topology = current.workflow?.configuration?.topology || null;
      const isAgentAsTools = topology === 'agent-as-tools' && workflowType === 'multi_agent';
      
      // Auto-determine role based on existing agents (keep agents independent)
      let agentRole = null;
      
      if (isAgentAsTools) {
        if (idx === -1) {
          // New agent: check if we already have an orchestrator
          const hasOrchestrator = existingAgents.some(a => {
            const role = a?.role || a?.agentRole;
            return role === 'orchestrator';
          });
          agentRole = hasOrchestrator ? 'tool' : 'orchestrator';
        } else {
          // Editing existing agent: preserve existing role or default to tool
          agentRole = existingAgents[idx]?.role || existingAgents[idx]?.agentRole || 'tool';
        }
      }
      
      console.log(`🎭 Agent role auto-determined: ${agentRole} (workflow: ${workflowType}, topology: ${topology})`);
      
      const lightweightAgentRef = {
        id: savedAgentId,
        name: agentData.name,
        description: agentData.description
      };
      
      // Only add role metadata for Agent as Tools pattern
      if (isAgentAsTools && agentRole) {
        lightweightAgentRef.role = agentRole;
        lightweightAgentRef.agentRole = agentRole; // Also set for backward compatibility
      }
      
      const newAgents = [...existingAgents];
      if (idx >= 0 && idx < newAgents.length) {
        // Update lightweight reference with role
        newAgents[idx] = lightweightAgentRef;
      } else {
        // Add lightweight reference with role
        newAgents.push(lightweightAgentRef);
      }
      
      // For Agent as Tools pattern, ensure only one orchestrator
      if (isAgentAsTools && agentRole === 'orchestrator') {
        // Demote all other agents to tool agents
        newAgents.forEach((a, i) => {
          if (i !== idx && (a.role === 'orchestrator' || a.agentRole === 'orchestrator')) {
            newAgents[i] = {
              ...a,
              role: 'tool',
              agentRole: 'tool'
            };
          }
        });
      }

      const updatedConfig = {
        ...existingConfig,
        // Store lightweight agent references (for UI display)
        // Full agent configurations are stored separately in agents table
        agents: newAgents,
      };

      // Update workflow with agent_ids (references) and lightweight agent metadata
      const workflowUpdate = { 
        configuration: updatedConfig,
        // Store agent_ids array (references to agents table)
        agent_ids: newAgentIds
      };
      
      // For single-agent workflows, also update agent_builder_state so downloads work correctly
      if (workflowType === 'single_agent' && newAgents.length === 1) {
        // Save the current agentData as agent_builder_state for single-agent workflows
        console.log(`💾 Saving agent_builder_state for single-agent workflow...`);
        workflowUpdate.agent_builder_state = {
          ...agentData,
          id: savedAgentId,
          lastSavedStep: currentStep
        };
      }

      // Save workflow with agent_ids (references) only
      // Full agent configurations are stored separately in agents table
      console.log(`💾 Saving workflow with ${newAgents.length} agent reference(s) to database...`);
      console.log(`   Agent IDs: ${newAgentIds.join(', ')}`);
      const update = await workflowService.updateWorkflow(effectiveWorkflowId, workflowUpdate);
      if (!update.success) {
        console.error('❌ Failed to save workflow:', update.error);
        alert(update.error || 'Failed to save agent to workflow');
        onClose();
        return;
      }

      console.log('✅ SUCCESS: Agent saved separately and workflow updated with reference!');
      console.log(`   Agent ID: ${savedAgentId} (stored in agents table)`);
      console.log(`   Workflow ID: ${effectiveWorkflowId}`);
      console.log(`   Total agents: ${newAgents.length}`);
      console.log(`   Agent IDs in workflow: ${newAgentIds.join(', ')}`);
      console.log(`   Full agent configuration stored separately: ✓`);
      console.log('🔄 Triggering onSave callback to refresh dashboard...');
      
      if (onSave) {
        onSave(update.workflow);
        console.log('✅ onSave callback triggered');
      } else {
        console.warn('⚠️ No onSave callback provided');
      }
      
      setSaveSuccess(true);
      // Do not auto-close; show success CTA to save to library
    } catch (e) {
      console.error('❌ Failed to save agent:', e);
      alert('Failed to save agent: ' + (e.message || e));
    } finally {
      setIsSaving(false);
    }
  };

  const handleSaveToLibrary = async () => {
    setIsPublishingToLibrary(true);
    try {
      console.log('📚 Publishing agent to library as private...');
      
      // Create as draft first
      const created = await agentApi.createAgent({
        name: agentData.name,
        description: agentData.description,
        lastSavedStep: agentData.lastSavedStep || 0,
        configuration: agentData,
        status: 'draft'
      });
      const agentId = created?.agent?.id;
      const version = created?.agent?.version;
      if (!agentId) {
        console.error('❌ Failed to create agent in library');
        alert('Failed to save to library');
        return;
      }
      
      console.log(`✅ Agent created in library with ID: ${agentId}`);
      
      // Immediately promote to private (library) - this makes it accessible but not public
      const updated = await agentApi.updateAgent(agentId, {
        name: agentData.name,
        description: agentData.description,
        lastSavedStep: agentData.lastSavedStep || 0,
        configuration: agentData,
        status: 'private'  // Private = in library, not marketplace
      });
      
      console.log('✅ Agent status set to PRIVATE (in library, not public)');
      const newVersion = updated?.agent?.version || version;
      // Remember source for snapshot metadata
      setAgentData(prev => ({
        ...prev,
        sourceAgentId: agentId,
        sourceVersion: newVersion,
        sourceLibraryItemId: null, // Clear library item reference since this is now the source
        restoredFromLibrary: false
      }));

      // Also persist custom tools into Library
      try {
        const custom = Array.isArray(agentData.customTools) ? agentData.customTools : [];
        for (const t of custom) {
          const configuration = t.configuration || {
            code: t.code,
            environmentVariables: t.environmentVariables,
          };
          await agentApi.createLibraryTool({
            id: t.id,
            name: t.name || t.id,
            description: t.description || '',
            status: 'private',
            configuration
          });
        }
      } catch (e) {
        console.warn('Saving custom tools to Library had issues:', e?.message || e);
      }

      alert('Agent configuration saved successfully. Agent and custom tools added to your Library.');
    } catch (e) {
      console.error('Save to Library failed:', e);
      alert(e?.message || 'Failed to save to library');
    } finally {
      setIsPublishingToLibrary(false);
    }
  };

  // Guard against invalid step index
  if (!steps[currentStep]) {
    return <div className="text-red-500 p-8">Invalid step. Please restart the Agent Builder.</div>;
  }

  const CurrentStepComponent = steps[currentStep].component;

  return (
    <>
    <Modal isOpen={isOpen} onClose={handleClose} size="full" hideCloseButton={true} disableBackdropClose={true}>
      <div className="flex flex-col h-full bg-gray-900">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <div className="flex items-center space-x-4">
            <h2 className="text-xl font-semibold text-white">
              {steps[currentStep].name}
            </h2>
            <div className="text-sm text-gray-400">
              Step {currentStep + 1} of {steps.length}
            </div>
          </div>
          
          {/* Progress Bar */}
          <div className="flex-1 mx-8">
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${((currentStep + 1) / steps.length) * 100}%` }}
              />
            </div>
          </div>

          {/* Right side controls */}
          <div className="flex items-center space-x-4">
            {/* Show Agent Code Button */}
            <button
              onClick={() => setIsDebugOpen(true)}
              className="px-4 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 font-medium text-sm shadow-lg hover:shadow-xl transform hover:scale-105"
            >
              <span className="flex items-center space-x-2">
                <span className="text-lg">💻</span>
                <span>Show Agent Code</span>
              </span>
            </button>

            {/* Save Agent (visible after Step 1) */}
            {currentStep >= 1 && (
              <button
                onClick={handleCreateAgent}
                disabled={isSaving}
                className={`px-4 py-2.5 bg-emerald-600 text-white rounded-lg transition-all duration-200 font-medium text-sm shadow-lg ${
                  isSaving 
                    ? 'opacity-50 cursor-not-allowed' 
                    : 'hover:bg-emerald-700'
                }`}
                title="Save Agent"
              >
                {isSaving ? (
                  <span className="flex items-center space-x-2">
                    <svg className="animate-spin h-4 w-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    <span>Saving...</span>
                  </span>
                ) : (
                  '✓ Save Agent'
                )}
              </button>
            )}

            {/* Step Indicators */}
            <div className="flex space-x-2">
              {steps.map((step, index) => (
                <button
                  key={step.id}
                  onClick={() => handleStepChange(index)}
                  className={`w-8 h-8 rounded-full text-xs font-medium transition-colors ${
                    index <= currentStep
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-700 text-gray-400 hover:bg-gray-600'
                  }`}
                >
                  {index + 1}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Main Content - always full width */}
        <div className="flex flex-1 overflow-hidden">
          <div className={`flex-1 overflow-y-auto w-full transition-all duration-300`}>
            <div className="p-6">
              <CurrentStepComponent
                agentData={agentData}
                updateAgentData={updateAgentData}
                onNext={handleNext}
                onPrevious={handlePrevious}
                isFirstStep={currentStep === 0}
                isLastStep={currentStep === steps.length - 1}
                errors={validationErrors}
                onGenerateProjectStructure={currentStep === 3 ? handleGenerateProjectStructure : undefined}
                workflowId={workflowId}
                workflow={workflow}
                onSave={onSave}
                onExit={() => setShowSaveChoice(true)}
                initialAgentIndex={initialAgentIndex}
              />
            </div>
          </div>
        </div>



        {/* Fullscreen Debug Overlay (delegated to DebugTab) */}
        {isDebugOpen && (
          <DebugTab 
            agentData={agentData}
            currentStep={currentStep}
            generateProjectStructure={generateProjectStructure}
            externalOpenReview={true}
            onCloseReview={() => setIsDebugOpen(false)}
          />
        )}

        {/* Footer */}
        <div className="flex items-center justify-between p-6 border-t border-gray-700">
          <button
            onClick={handlePrevious}
            disabled={currentStep === 0}
            className="px-6 py-2 text-gray-300 hover:text-white disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>

          <div className="flex space-x-4 items-center">
            {currentStep < steps.length - 1 ? (
              <button
                onClick={handleNext}
                className="px-6 py-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg hover:from-blue-600 hover:to-purple-700"
              >
                Next
              </button>
            ) : (
              <button
                onClick={handleCreateAgent}
                disabled={isSaving}
                className={`px-6 py-2 bg-emerald-600 text-white rounded-lg transition-all ${
                  isSaving 
                    ? 'opacity-50 cursor-not-allowed' 
                    : 'hover:bg-emerald-700'
                }`}
              >
                {isSaving ? (
                  <span className="flex items-center space-x-2">
                    <svg className="animate-spin h-4 w-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    <span>Saving...</span>
                  </span>
                ) : (
                  'Save Agent'
                )}
              </button>
            )}
          </div>
        </div>

        {/* Success banner with Save to Library CTA */}
        {saveSuccess && (
          <div className="px-6 py-4 bg-emerald-900/20 border-t border-emerald-700 flex items-center justify-between">
            <div className="text-sm text-emerald-300">
              Agent configuration saved successfully.
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={handleSaveToLibrary}
                disabled={isPublishingToLibrary}
                className={`px-4 py-2 text-white rounded-lg text-sm transition-all ${
                  isPublishingToLibrary 
                    ? 'bg-blue-400 cursor-not-allowed' 
                    : 'bg-blue-600 hover:bg-blue-700'
                }`}
                title="Save agent to your Library. The agent will be in your library along with all custom tools created."
              >
                {isPublishingToLibrary ? (
                  <span className="flex items-center gap-2">
                    <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="m4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Publishing...
                  </span>
                ) : (
                  'Save to Library'
                )}
              </button>
              <button
                onClick={onClose}
                className="px-4 py-2 bg-gray-700 text-white rounded-lg hover:bg-gray-600 text-sm"
              >
                Close
              </button>
            </div>
          </div>
        )}
      </div>
    </Modal>

    {/* Save Confirmation Modal */}
    {showSaveConfirmation && (
      <Modal
        isOpen={showSaveConfirmation}
        onClose={() => setShowSaveConfirmation(false)}
        title="Confirm Save Agent"
        size="small"
      >
        <div className="space-y-4">
          <p className="text-gray-300">
            Are you sure you want to save this agent? This will update the workflow with your current configuration.
          </p>
          <div className="flex justify-end space-x-3">
            <button
              onClick={() => setShowSaveConfirmation(false)}
              className="px-4 py-2 text-gray-300 hover:text-white border border-gray-600 rounded-lg hover:border-gray-500 transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleConfirmSave}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors"
            >
              Save Agent
            </button>
          </div>
        </div>
      </Modal>
    )}

    {/* Loading Modal for Save */}
    {isSaving && (
      <Modal
        isOpen={isSaving}
        onClose={() => {}} // Prevent closing during save
        title="Saving Agent"
        size="small"
        disableBackdropClose={true}
      >
        <div className="space-y-4">
          <div className="flex items-center justify-center space-x-3">
            <svg className="animate-spin h-6 w-6 text-emerald-500" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <p className="text-gray-300">Saving agent configuration...</p>
          </div>
          <p className="text-sm text-gray-400 text-center">
            This may take a few moments. Please don't close this window.
          </p>
        </div>
      </Modal>
    )}
    </>
  );
};

export default AgentBuilder; 
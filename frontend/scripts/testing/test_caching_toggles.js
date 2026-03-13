// Test file to verify caching toggle functionality
console.log('🧪 Testing Caching Toggle Functionality\n');

// Simulate the CAPABILITIES array from ModelCapabilitiesStep.js
const CAPABILITIES = [
  {
    id: 'promptCaching',
    name: 'Prompt Caching',
    description: 'Cache system prompts for improved performance',
    icon: '⚡',
    configurable: false,
    defaultEnabled: false,
    config: {
      enabled: true,
      mode: 'default'
    }
  },
  {
    id: 'toolCaching',
    name: 'Tool Caching',
    description: 'Cache tools for improved performance',
    icon: '🔧',
    configurable: false,
    defaultEnabled: false,
    config: {
      enabled: true,
      mode: 'default'
    }
  }
];

// Simulate the initial state
let selectedCapabilities = {
  promptCaching: {
    enabled: false,
    mode: 'default'
  },
  toolCaching: {
    enabled: false,
    mode: 'default'
  }
};

console.log('📋 Initial State:');
console.log(JSON.stringify(selectedCapabilities, null, 2));

// Simulate the handleCapabilityChange function
const handleCapabilityChange = (capability, enabled) => {
  const updatedCapabilities = {
    ...selectedCapabilities
  };
  
  // Get capability configuration
  const capabilityConfig = CAPABILITIES.find(c => c.id === capability);
  
  if (enabled) {
    // For all capabilities, preserve existing config or use default
    if (capabilityConfig) {
      console.log(`🔧 Enabling capability: ${capability} with config:`, capabilityConfig.config);
      updatedCapabilities[capability] = {
        enabled: true,
        ...(selectedCapabilities[capability] && typeof selectedCapabilities[capability] === 'object' 
          ? { ...selectedCapabilities[capability], enabled: true } 
          : capabilityConfig.config)
      };
      console.log(`🔧 Updated capability config:`, updatedCapabilities[capability]);
    } else {
      updatedCapabilities[capability] = { enabled: true };
    }
  } else {
    // For all capabilities, preserve config but mark as disabled
    if (capabilityConfig) {
      updatedCapabilities[capability] = {
        enabled: false,
        ...(selectedCapabilities[capability] && typeof selectedCapabilities[capability] === 'object' 
          ? { ...selectedCapabilities[capability], enabled: false } 
          : { ...capabilityConfig.config, enabled: false })
      };
    } else {
      updatedCapabilities[capability] = { enabled: false };
    }
  }
  
  selectedCapabilities = updatedCapabilities;
  return updatedCapabilities;
};

// Test 1: Enable prompt caching
console.log('\n🧪 Test 1: Enable Prompt Caching');
const result1 = handleCapabilityChange('promptCaching', true);
console.log('Result:', JSON.stringify(result1, null, 2));

// Test 2: Enable tool caching
console.log('\n🧪 Test 2: Enable Tool Caching');
const result2 = handleCapabilityChange('toolCaching', true);
console.log('Result:', JSON.stringify(result2, null, 2));

// Test 3: Disable prompt caching
console.log('\n🧪 Test 3: Disable Prompt Caching');
const result3 = handleCapabilityChange('promptCaching', false);
console.log('Result:', JSON.stringify(result3, null, 2));

// Test 4: Disable tool caching
console.log('\n🧪 Test 4: Disable Tool Caching');
const result4 = handleCapabilityChange('toolCaching', false);
console.log('Result:', JSON.stringify(result4, null, 2));

// Test 5: Re-enable both
console.log('\n🧪 Test 5: Re-enable Both Caching Options');
const result5a = handleCapabilityChange('promptCaching', true);
const result5b = handleCapabilityChange('toolCaching', true);
console.log('Final Result:', JSON.stringify(result5b, null, 2));

console.log('\n✅ All tests completed!');
console.log('📝 Expected behavior:');
console.log('- Toggles should change the "enabled" property to true/false');
console.log('- The "mode" property should remain "default"');
console.log('- The object structure should be preserved');

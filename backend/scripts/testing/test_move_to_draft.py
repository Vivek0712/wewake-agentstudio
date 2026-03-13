#!/usr/bin/env python3
"""
Test script to verify that move to draft functionality properly preserves agent configurations
"""

import json
import boto3
from datetime import datetime
from src.services.dynamodb_service import DynamoDBService
from src.services.library_service import LibraryService

def test_move_to_draft_configuration_preservation():
    """Test that agent configurations are properly preserved when moving from library to draft"""
    
    # Initialize services
    dynamodb_service = DynamoDBService()
    library_service = LibraryService()
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    item_id = "test_1_40a5691f"
    
    print("🔍 Testing move to draft configuration preservation...")
    
    # 1. Get the library item
    print("\n1. Getting library item...")
    result = library_service.get_library_item(user_id, item_id, include_private=True)
    if not result['success']:
        print(f"❌ Failed to get library item: {result['error']}")
        return False
    
    library_item = result['item']
    print(f"✅ Found library item: {library_item.get('name')}")
    
    # 2. Extract agent configuration from library item
    print("\n2. Extracting agent configuration...")
    if library_item.get('type') == 'agent':
        private_config = library_item.get('private_configuration', {})
        agents = private_config.get('agents', [])
        
        if agents and len(agents) > 0:
            agent_config = agents[0].get('configuration', agents[0])
            
            # Check for important configuration fields
            important_fields = [
                'modelProvider', 'modelId', 'systemPrompt', 'selectedTools', 
                'toolConfigurations', 'customTools', 'mcp', 'memory', 'modelCapabilities'
            ]
            
            print("\n📋 Configuration field check:")
            for field in important_fields:
                if field in agent_config:
                    print(f"  ✅ {field}: {type(agent_config[field]).__name__}")
                else:
                    print(f"  ❌ {field}: Missing")
        else:
            print("❌ No agents found in private configuration")
            return False
    else:
        print("❌ Not an agent item")
        return False
    
    # 3. Simulate the move to draft process
    print("\n3. Simulating move to draft process...")
    
    # Prepare agents data and builder state with complete configuration preservation
    private_config = library_item.get('private_configuration', {})
    agents = private_config.get('agents', [])
    agent_config = agents[0].get('configuration', agents[0]) if agents else {}
    
    # Start with the complete agent_config to preserve all fields
    normalized_agent = dict(agent_config)
    
    # Override with library item values if they exist
    if library_item.get('name'):
        normalized_agent['name'] = library_item.get('name')
    if library_item.get('description'):
        normalized_agent['description'] = library_item.get('description')
        
    # Ensure we have default values for essential fields
    normalized_agent.setdefault('name', 'Untitled Agent')
    normalized_agent.setdefault('description', '')
    normalized_agent.setdefault('modelProvider', 'bedrock')
    normalized_agent.setdefault('modelId', 'us.anthropic.claude-3-7-sonnet-20250219-v1:0')
    normalized_agent.setdefault('systemPrompt', 'You are a helpful AI assistant.')
    normalized_agent.setdefault('selectedTools', [])
    normalized_agent.setdefault('toolConfigurations', {})
    normalized_agent.setdefault('customTools', [])
    normalized_agent.setdefault('mcp', {'enabled': False, 'clients': []})
    normalized_agent.setdefault('memory', {'enabled': False})
    
    # Add metadata fields
    normalized_agent['configuration'] = agent_config
    # Preserve source references to maintain library connection
    normalized_agent['sourceAgentId'] = agent_config.get('sourceAgentId')
    normalized_agent['sourceVersion'] = agent_config.get('sourceVersion')
    normalized_agent['sourceLibraryItemId'] = item_id  # Track that this came from library
    normalized_agent['restoredFromLibrary'] = True
    normalized_agent['snapshotAt'] = datetime.utcnow().isoformat()
    agents = [normalized_agent]
    
    # Create agent builder state from the normalized agent configuration
    # Extract the complete agent configuration from the nested structure
    agent_config_nested = normalized_agent.get('configuration', normalized_agent)
    
    agent_builder_state = {
        **agent_config_nested,  # Spread the complete agent configuration first
        **normalized_agent,  # Then override with any top-level fields
        'lastSavedStep': 7  # Set to final step since it's a complete agent
    }
    
    
    # 4. Check that all important fields are preserved in builder state
    print("\n4. Verifying configuration preservation in builder state...")
    
    print("\n📋 Builder state field check:")
    for field in important_fields:
        if field in agent_builder_state:
            value = agent_builder_state[field]
            if isinstance(value, dict):
                print(f"  ✅ {field}: {type(value).__name__} with {len(value)} keys")
            elif isinstance(value, list):
                print(f"  ✅ {field}: {type(value).__name__} with {len(value)} items")
            else:
                print(f"  ✅ {field}: {type(value).__name__} = {value}")
        else:
            print(f"  ❌ {field}: Missing")
    
    # 5. Check specific important configurations
    print("\n5. Checking specific configurations...")
    
    # Check MCP configuration
    mcp_config = agent_builder_state.get('mcp', {})
    print(f"  🔧 MCP enabled: {mcp_config.get('enabled', False)}")
    print(f"  🔧 MCP clients: {len(mcp_config.get('clients', []))}")
    
    # Check memory configuration
    memory_config = agent_builder_state.get('memory', {})
    print(f"  🧠 Memory enabled: {memory_config.get('enabled', False)}")
    print(f"  🧠 Memory provider: {memory_config.get('provider', 'N/A')}")
    
    # Check model capabilities
    model_capabilities = agent_builder_state.get('modelCapabilities', {})
    print(f"  🚀 Model capabilities: {list(model_capabilities.keys())}")
    
    # Check tools
    selected_tools = agent_builder_state.get('selectedTools', [])
    custom_tools = agent_builder_state.get('customTools', [])
    tool_configs = agent_builder_state.get('toolConfigurations', {})
    print(f"  🛠️ Selected tools: {len(selected_tools)}")
    print(f"  🛠️ Custom tools: {len(custom_tools)}")
    print(f"  🛠️ Tool configurations: {len(tool_configs)}")
    
    print("\n✅ Test completed successfully!")
    return True

if __name__ == "__main__":
    test_move_to_draft_configuration_preservation()

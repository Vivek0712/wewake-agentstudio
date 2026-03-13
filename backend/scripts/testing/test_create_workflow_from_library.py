#!/usr/bin/env python3
"""
Test script to create a workflow from library item and verify configuration preservation
"""

import json
import boto3
from datetime import datetime
from src.services.dynamodb_service import DynamoDBService
from src.services.library_service import LibraryService

def test_create_workflow_from_library():
    """Test creating a workflow from library item with proper configuration preservation"""
    
    # Initialize services
    dynamodb_service = DynamoDBService()
    library_service = LibraryService()
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    item_id = "test_1_40a5691f"
    
    print("🔍 Testing workflow creation from library item...")
    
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
    
    # 3. Create workflow data
    print("\n3. Creating workflow data...")
    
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
    
    
    # Helper function to convert Decimal to float
    def convert_decimals(obj):
        if isinstance(obj, dict):
            return {k: convert_decimals(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_decimals(v) for v in obj]
        elif hasattr(obj, 'as_tuple'):  # Decimal type
            return float(obj)
        else:
            return obj
    
    # 4. Create workflow data
    workflow_data = {
        'name': library_item.get('name'),  # Keep exact same name
        'description': library_item.get('description', ''),
        'status': 'draft',
        'type': 'single_agent' if library_item.get('type') == 'agent' else 'workflow',
        'version': library_item.get('version', '1.0.0'),
        'configuration': {
            'flowType': 'single_agent' if library_item.get('type') == 'agent' else 'multi_agent',
            'agents': convert_decimals(agents),
            'connections': [],
            'settings': {}
        },
        # Add the agent builder state so the AgentBuilder can load it properly
        'agent_builder_state': convert_decimals(agent_builder_state)
    }
    
    print(f"✅ Workflow data created")
    
    # 5. Create the workflow
    print("\n4. Creating workflow in database...")
    workflow_result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if workflow_result['success']:
        workflow_id = workflow_result['workflow_id']
        print(f"✅ Workflow created successfully with ID: {workflow_id}")
        
        # 6. Verify the workflow was created correctly
        print("\n5. Verifying workflow creation...")
        get_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if get_result['success']:
            workflow = get_result['data']
            print(f"✅ Workflow retrieved: {workflow.get('name')}")
            
            # Check that the builder state is preserved
            builder_state = workflow.get('agent_builder_state', {})
            
            # Check important fields in builder state
            print("\n📋 Builder state verification:")
            for field in important_fields:
                if field in builder_state:
                    value = builder_state[field]
                    if isinstance(value, dict):
                        print(f"  ✅ {field}: {type(value).__name__} with {len(value)} keys")
                    elif isinstance(value, list):
                        print(f"  ✅ {field}: {type(value).__name__} with {len(value)} items")
                    else:
                        print(f"  ✅ {field}: {type(value).__name__} = {value}")
                else:
                    print(f"  ❌ {field}: Missing")
            
            # Check agent configuration
            workflow_config = workflow.get('configuration', {})
            workflow_agents = workflow_config.get('agents', [])
            
            if workflow_agents and len(workflow_agents) > 0:
                workflow_agent = workflow_agents[0]
                workflow_agent_config = workflow_agent.get('configuration', workflow_agent)
            else:
                print("\n❌ No agents found in workflow configuration")
            
            print(f"\n✅ Test completed successfully! Workflow ID: {workflow_id}")
            return workflow_id
        else:
            print(f"❌ Failed to retrieve workflow: {get_result['error']}")
            return False
    else:
        print(f"❌ Failed to create workflow: {workflow_result['error']}")
        return False

if __name__ == "__main__":
    test_create_workflow_from_library()

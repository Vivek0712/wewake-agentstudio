#!/usr/bin/env python3
"""
Debug script to test publish to library functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.library_service import LibraryService
from src.services.dynamodb_service import DynamoDBService
import json

def test_publish_library():
    """Test the publish to library functionality"""
    print("🧪 Testing Publish to Library Debug")
    print("=" * 50)
    
    # Initialize services
    library_service = LibraryService()
    dynamodb_service = DynamoDBService()
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "ba321599-96f2-484a-b5a8-90b77ae3bd3e"
    
    try:
        # Get workflow from database
        workflow_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if not workflow_result['success']:
            print(f"❌ Workflow not found: {workflow_result['error']}")
            return False
            
        workflow = workflow_result['data']
        print(f"✅ Workflow found: {workflow.get('name')}")
        
        # Check workflow structure
        print(f"📊 Workflow type: {workflow.get('type')}")
        print(f"📊 Has configuration: {'configuration' in workflow}")
        
        config = workflow.get('configuration', {})
        
        agents = config.get('agents', [])
        print(f"📊 Number of agents: {len(agents)}")
        
        # Check if it's a single agent workflow
        is_single_agent = len(agents) == 1 and workflow.get('type') == 'single_agent'
        print(f"📊 Is single agent: {is_single_agent}")
        
        # Prepare library data
        item_type = 'agent' if is_single_agent else 'workflow'
        item_name = workflow.get('name', 'Untitled Workflow')
        
        print(f"📊 Item type: {item_type}")
        print(f"📊 Item name: {item_name}")
        
        # Normalize agents
        normalized_agents = []
        for agent in agents:
            if isinstance(agent, dict):
                agent_config = agent.get('configuration', agent)
                public_config = agent.get('public_configuration') or {}
                placeholder_config = agent.get('placeholder_config') or {}

                normalized_agent = dict(agent_config)
                # Back-compat field overrides
                for f in ['name','description','modelProvider','modelId','systemPrompt','selectedTools','toolConfigurations','customTools','mcp','memory']:
                    if agent.get(f) is not None:
                        normalized_agent[f] = agent.get(f)
                # Defaults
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
                # Dual configs
                normalized_agent['configuration'] = agent_config
                normalized_agent['public_configuration'] = public_config
                normalized_agent['placeholder_config'] = placeholder_config

                normalized_agents.append(normalized_agent)
        
        print(f"📊 Normalized agents: {len(normalized_agents)}")
        
        # Prepare library data
        library_data = {
            'name': item_name,
            'description': workflow.get('description', ''),
            'category': 'General',
            'tags': [],
            'type': item_type,
            'version': workflow.get('version', '1.0.0'),
            'content': {
                'configuration': workflow.get('configuration', {}),
                'agents': normalized_agents
            }
        }
        
        print(f"📊 Library data prepared")
        print(f"📊 Content keys: {list(library_data['content'].keys())}")
        
        # Test sanitization step by step
        print(f"\n🔒 Testing sanitization...")
        try:
            private_config = library_data['content'].get('configuration', {})
            
            # Test sanitization
            public_config = library_service._sanitize_config_for_public(private_config)
            print(f"✅ Sanitization successful")
            
        except Exception as e:
            print(f"❌ Sanitization failed: {e}")
            return False
        
        # Test library publishing
        print(f"\n📚 Testing library publishing...")
        try:
            result = library_service.publish_to_library(user_id, library_data)
            
            if result['success']:
                print(f"✅ Library publishing successful")
                print(f"📊 Item ID: {result.get('item_id')}")
                print(f"📊 Message: {result.get('message')}")
                return True
            else:
                print(f"❌ Library publishing failed: {result['error']}")
                return False
                
        except Exception as e:
            print(f"❌ Library publishing exception: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_publish_library()
    sys.exit(0 if success else 1)

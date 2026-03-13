#!/usr/bin/env python3
"""
Test marketplace code generation endpoint
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.marketplace_service import MarketplaceService
from src.services.library_service import LibraryService
from src.services.agent_service import AgentService
from src.services.dynamodb_service import DynamoDBService

def test_marketplace_code_generation():
    """Test the marketplace code generation functionality"""
    print("🧪 Testing Marketplace Code Generation")
    print("=" * 60)
    
    # Initialize services
    marketplace_service = MarketplaceService()
    library_service = LibraryService()
    dynamodb_service = DynamoDBService()
    agent_service = AgentService(dynamodb_service)
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    
    try:
        # List marketplace items
        print("📋 Listing marketplace items...")
        result = marketplace_service.list_marketplace_items({})
        
        if not result['success']:
            print(f"❌ Failed to list marketplace items: {result['error']}")
            return False
        
        marketplace_items = result['items']
        if not marketplace_items:
            print("❌ No marketplace items found")
            return False
        
        # Find an item with library reference
        test_item = None
        for item in marketplace_items:
            if item.get('library_item_id'):
                test_item = item
                break
        
        if not test_item:
            print("❌ No marketplace items with library reference found")
            return False
        
        print(f"✅ Found test item: {test_item.get('name')} (ID: {test_item.get('tool_id')})")
        
        # Test the code generation logic
        print(f"\n🔧 Testing code generation for: {test_item.get('name')}")
        
        # Get the library item with private configuration
        library_item_id = test_item.get('library_item_id')
        library_result = library_service.get_library_item(user_id, library_item_id, include_private=True)
        
        if not library_result['success']:
            print(f"❌ Failed to get library item: {library_result['error']}")
            return False
        
        library_item = library_result['item']
        private_config = library_item.get('private_configuration', {})
        
        print(f"✅ Retrieved private configuration")
        
        # Generate code based on item type
        item_type = test_item.get('type')
        if item_type == 'agent':
            print("🔧 Generating agent code...")
            code_files = agent_service.generate_agent_code(private_config)
        else:
            print("🔧 Generating workflow code...")
            code_files = agent_service.generate_workflow_code(private_config)
        
        print(f"✅ Generated {len(code_files)} code files:")
        for file_path in code_files.keys():
            print(f"  📄 {file_path}")
        
        # Check for essential files
        essential_files = ['main.py', 'requirements.txt']
        for essential_file in essential_files:
            if essential_file in code_files:
                print(f"  ✅ {essential_file} - Found")
            else:
                print(f"  ❌ {essential_file} - Missing")
        
        # Check for agent files
        agent_files = [f for f in code_files.keys() if f.startswith('agents/')]
        if agent_files:
            print(f"  ✅ Agent files - Found {len(agent_files)} files")
        else:
            print(f"  ⚠️  No agent files found")
        
        print(f"\n🎯 Code generation test completed successfully!")
        print(f"📊 Generated {len(code_files)} files for {item_type}: {test_item.get('name')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_marketplace_code_generation()
    sys.exit(0 if success else 1)

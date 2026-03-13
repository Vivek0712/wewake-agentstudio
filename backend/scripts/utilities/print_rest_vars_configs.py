#!/usr/bin/env python3
"""
Print public and private configurations of rest-vars agent
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.library_service import LibraryService
from src.services.marketplace_service import MarketplaceService
import boto3
from botocore.exceptions import ClientError

def print_rest_vars_configs():
    """Print public and private configurations of rest-vars agent"""
    print("🔍 Printing rest-vars Agent Configurations")
    print("=" * 60)
    
    # Initialize services
    library_service = LibraryService()
    marketplace_service = MarketplaceService()
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    
    try:
        # First, let's check if the agent is in the library
        print("📚 Checking Library for rest-vars agent...")
        library_result = library_service.list_library_items(user_id, item_type='agent')
        
        if library_result['success']:
            library_items = library_result['items']
            rest_vars_library_item = None
            
            for item in library_items:
                if item.get('name') == 'rest-vars':
                    rest_vars_library_item = item
                    break
            
            if rest_vars_library_item:
                print(f"✅ Found rest-vars agent in library with ID: {rest_vars_library_item.get('item_id')}")
                
                # Get detailed library item with private configuration
                detailed_result = library_service.get_library_item(
                    user_id, 
                    rest_vars_library_item.get('item_id'), 
                    include_private=True
                )
                
                if detailed_result['success']:
                    library_item = detailed_result['item']
                    
                    print("\n" + "="*60)
                    print("🔒 PRIVATE CONFIGURATION (Library)")
                    print("="*60)
                    
                    private_config = library_item.get('private_configuration', {})
                    print(f"Configuration keys: {list(private_config.keys()) if private_config else 'None'}")
                    
                    print("\n" + "="*60)
                    print("🌐 PUBLIC CONFIGURATION (Library)")
                    print("="*60)
                    
                    public_config = library_item.get('public_configuration', {})
                    print(f"Configuration keys: {list(public_config.keys()) if public_config else 'None'}")
                    
                    print("\n" + "="*60)
                    print("📋 PLACEHOLDER CONFIG")
                    print("="*60)
                    
                    placeholder_config = library_item.get('placeholder_config', {})
                    print(f"Configuration keys: {list(placeholder_config.keys()) if placeholder_config else 'None'}")
                    
                else:
                    print(f"❌ Failed to get detailed library item: {detailed_result['error']}")
            else:
                print("❌ rest-vars agent not found in library")
        else:
            print(f"❌ Failed to list library items: {library_result['error']}")
        
        # Now check marketplace
        print("\n" + "="*60)
        print("🏪 Checking Marketplace for rest-vars agent...")
        
        marketplace_result = marketplace_service.list_marketplace_items({})
        if marketplace_result['success']:
            marketplace_items = marketplace_result['items']
            rest_vars_marketplace_item = None
            
            for item in marketplace_items:
                if item.get('name') == 'rest-vars':
                    rest_vars_marketplace_item = item
                    break
            
            if rest_vars_marketplace_item:
                print(f"✅ Found rest-vars agent in marketplace with ID: {rest_vars_marketplace_item.get('tool_id')}")
                
                print("\n" + "="*60)
                print("🌐 MARKETPLACE CONFIGURATION (Public/Sanitized)")
                print("="*60)
                
                marketplace_config = rest_vars_marketplace_item.get('configuration', {})
                print(f"Configuration keys: {list(marketplace_config.keys()) if marketplace_config else 'None'}")
                
                print("\n" + "="*60)
                print("📋 MARKETPLACE PLACEHOLDER CONFIG")
                print("="*60)
                
                marketplace_placeholder_config = rest_vars_marketplace_item.get('placeholder_config', {})
                print(f"Configuration keys: {list(marketplace_placeholder_config.keys()) if marketplace_placeholder_config else 'None'}")
                
                # Check if there's a library reference
                library_item_id = rest_vars_marketplace_item.get('library_item_id')
                if library_item_id:
                    print(f"\n🔗 Library Reference: {library_item_id}")
                    
                    # Try to get private config from library reference
                    try:
                        detailed_result = library_service.get_library_item(
                            user_id, 
                            library_item_id, 
                            include_private=True
                        )
                        
                        if detailed_result['success']:
                            print("\n" + "="*60)
                            print("🔒 PRIVATE CONFIGURATION (via Marketplace Library Reference)")
                            print("="*60)
                            
                            private_config = detailed_result['item'].get('private_configuration', {})
                            print(f"Configuration keys: {list(private_config.keys()) if private_config else 'None'}")
                        else:
                            print(f"❌ Failed to get private config via library reference: {detailed_result['error']}")
                    except Exception as e:
                        print(f"❌ Error accessing private config via library reference: {e}")
                else:
                    print("❌ No library reference found in marketplace item")
            else:
                print("❌ rest-vars agent not found in marketplace")
        else:
            print(f"❌ Failed to list marketplace items: {marketplace_result['error']}")
        
        # Also check the original workflow in the workflows table
        print("\n" + "="*60)
        print("📋 Checking Original Workflow...")
        
        try:
            dynamodb = boto3.resource('dynamodb')
            workflows_table = dynamodb.Table('dev-agentic-workflows')
            
            response = workflows_table.get_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': 'ba321599-96f2-484a-b5a8-90b77ae3bd3e'
                }
            )
            
            workflow_item = response.get('Item')
            if workflow_item:
                print(f"✅ Found original workflow: {workflow_item.get('name')}")
                
                print("\n" + "="*60)
                print("📋 ORIGINAL WORKFLOW CONFIGURATION")
                print("="*60)
                
                workflow_config = workflow_item.get('configuration', {})
                print(f"Configuration keys: {list(workflow_config.keys()) if workflow_config else 'None'}")
            else:
                print("❌ Original workflow not found (may have been moved to library)")
                
        except Exception as e:
            print(f"❌ Error checking original workflow: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = print_rest_vars_configs()
    sys.exit(0 if success else 1)

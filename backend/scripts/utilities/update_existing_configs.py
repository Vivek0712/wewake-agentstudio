#!/usr/bin/env python3
"""
Update existing configurations to use new sanitization logic
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.library_service import LibraryService
from src.services.marketplace_service import MarketplaceService
import boto3
from botocore.exceptions import ClientError

def update_existing_configs():
    """Update existing configurations to use new sanitization logic"""
    print("🔄 Updating Existing Configurations")
    print("=" * 60)
    
    # Initialize services
    library_service = LibraryService()
    marketplace_service = MarketplaceService()
    
    # Test user ID
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    
    try:
        # Update library items
        print("📚 Updating Library Items...")
        library_result = library_service.list_library_items(user_id)
        
        if library_result['success']:
            library_items = library_result['items']
            
            for item in library_items:
                if item.get('name') == 'rest-vars':
                    print(f"🔄 Updating rest-vars agent in library...")
                    
                    # Get the current private configuration
                    detailed_result = library_service.get_library_item(
                        user_id, 
                        item.get('item_id'), 
                        include_private=True
                    )
                    
                    if detailed_result['success']:
                        library_item = detailed_result['item']
                        private_config = library_item.get('private_configuration', {})
                        
                        # Re-sanitize the configuration
                        public_config = library_service._sanitize_config_for_public(private_config)
                        
                        # Update the library item with new public configuration
                        update_result = library_service.update_library_item(
                            user_id,
                            item.get('item_id'),
                            {
                                'public_configuration': public_config
                            }
                        )
                        
                        if update_result['success']:
                            print(f"✅ Updated rest-vars agent in library")
                        else:
                            print(f"❌ Failed to update rest-vars agent in library: {update_result['error']}")
                    else:
                        print(f"❌ Failed to get detailed library item: {detailed_result['error']}")
        
        # Update marketplace items
        print("\n🏪 Updating Marketplace Items...")
        marketplace_result = marketplace_service.list_marketplace_items({})
        
        if marketplace_result['success']:
            marketplace_items = marketplace_result['items']
            
            for item in marketplace_items:
                if item.get('name') == 'rest-vars':
                    print(f"🔄 Updating rest-vars agent in marketplace...")
                    
                    # Get the current configuration
                    current_config = item.get('configuration', {})
                    
                    # Re-sanitize the configuration
                    sanitized_config = marketplace_service._sanitize_config_for_public(current_config)
                    
                    # Update the marketplace item
                    try:
                        dynamodb = boto3.resource('dynamodb')
                        marketplace_table = dynamodb.Table('marketplace_tools')
                        
                        update_result = marketplace_table.update_item(
                            Key={'tool_id': item.get('tool_id')},
                            UpdateExpression='SET configuration = :config',
                            ExpressionAttributeValues={':config': sanitized_config}
                        )
                        
                        print(f"✅ Updated rest-vars agent in marketplace")
                        
                    except Exception as e:
                        print(f"❌ Failed to update marketplace item: {e}")
        
        print("\n🎯 Configuration update completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error updating configurations: {e}")
        return False

if __name__ == "__main__":
    success = update_existing_configs()
    sys.exit(0 if success else 1)

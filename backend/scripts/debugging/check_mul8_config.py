#!/usr/bin/env python3

"""
Script to check "mul8" configuration from database
Queries workflows, library items, and marketplace items for mul8 configurations
"""

import boto3
import json
import sys
import os
from datetime import datetime
from decimal import Decimal

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService
from services.library_service import LibraryService
from services.marketplace_service import MarketplaceService

def check_workflows_for_mul8():
    """Check all workflows for mul8 configurations"""
    print("🔍 Checking workflows for mul8 configurations...")
    
    dynamodb_service = DynamoDBService()
    
    # Get DynamoDB resource to scan all workflows
    dynamodb = boto3.resource('dynamodb')
    workflows_table = dynamodb.Table('dev-agentic-workflows')
    
    try:
        # Scan all workflows
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        mul8_workflows = []
        
        for workflow in workflows:
            workflow_name = workflow.get('name', 'Unknown')
            user_id = workflow.get('user_id', 'Unknown')
            workflow_id = workflow.get('workflow_id', 'Unknown')
            
            # Check if workflow contains "mul8" in any field
            workflow_json = json.dumps(workflow, default=str)
            if 'mul8' in workflow_json.lower():
                mul8_workflows.append({
                    'user_id': user_id,
                    'workflow_id': workflow_id,
                    'name': workflow_name,
                    'type': workflow.get('type', 'Unknown'),
                    'status': workflow.get('status', 'Unknown')
                })
        
        print(f"📊 Found {len(mul8_workflows)} workflows with mul8 references:")
        for workflow in mul8_workflows:
            print(f"     Type: {workflow['type']}, Status: {workflow['status']}")
        
        return mul8_workflows
        
    except Exception as e:
        print(f"❌ Error scanning workflows: {e}")
        return []

def check_library_for_mul8():
    """Check library items for mul8 configurations"""
    print("\n📚 Checking library items for mul8 configurations...")
    
    library_service = LibraryService()
    
    try:
        # Get DynamoDB resource to scan library table
        dynamodb = boto3.resource('dynamodb')
        library_table = dynamodb.Table('dev-library')
        
        # Scan all library items
        response = library_table.scan()
        library_items = response.get('Items', [])
        
        mul8_library_items = []
        
        for item in library_items:
            item_name = item.get('name', 'Unknown')
            user_id = item.get('user_id', 'Unknown')
            item_id = item.get('item_id', 'Unknown')
            
            # Check if item contains "mul8" in any field
            item_json = json.dumps(item, default=str)
            if 'mul8' in item_json.lower():
                mul8_library_items.append({
                    'user_id': user_id,
                    'item_id': item_id,
                    'name': item_name,
                    'type': item.get('type', 'Unknown'),
                    'category': item.get('category', 'Unknown')
                })
        
        print(f"📊 Found {len(mul8_library_items)} library items with mul8 references:")
        for item in mul8_library_items:
            print(f"     Type: {item['type']}, Category: {item['category']}")
        
        return mul8_library_items
        
    except Exception as e:
        print(f"❌ Error scanning library items: {e}")
        return []

def check_marketplace_for_mul8():
    """Check marketplace items for mul8 configurations"""
    print("\n🌐 Checking marketplace items for mul8 configurations...")
    
    marketplace_service = MarketplaceService()
    
    try:
        # Get DynamoDB resource to scan marketplace table
        dynamodb = boto3.resource('dynamodb')
        marketplace_table = dynamodb.Table('dev-marketplace')
        
        # Scan all marketplace items
        response = marketplace_table.scan()
        marketplace_items = response.get('Items', [])
        
        mul8_marketplace_items = []
        
        for item in marketplace_items:
            item_name = item.get('name', 'Unknown')
            tool_id = item.get('tool_id', 'Unknown')
            user_id = item.get('user_id', 'Unknown')
            
            # Check if item contains "mul8" in any field
            item_json = json.dumps(item, default=str)
            if 'mul8' in item_json.lower():
                mul8_marketplace_items.append({
                    'user_id': user_id,
                    'tool_id': tool_id,
                    'name': item_name,
                    'type': item.get('type', 'Unknown'),
                    'category': item.get('category', 'Unknown')
                })
        
        print(f"📊 Found {len(mul8_marketplace_items)} marketplace items with mul8 references:")
        for item in mul8_marketplace_items:
            print(f"     Type: {item['type']}, Category: {item['category']}")
        
        return mul8_marketplace_items
        
    except Exception as e:
        print(f"❌ Error scanning marketplace items: {e}")
        return []

def get_detailed_mul8_config(user_id, workflow_id):
    """Get detailed configuration for a specific mul8 workflow"""
    print(f"\n🔍 Getting detailed configuration for workflow {workflow_id}...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if result['success']:
            workflow = result['data']
            print(f"✅ Found workflow: {workflow.get('name', 'Unknown')}")
            
            # Print the full configuration
            print("\n📋 Full Workflow Configuration:")
            print("=" * 60)
            print(json.dumps(workflow, indent=2, default=str))
            
            # Extract and highlight mul8 specific configurations
            print("\n🎯 Mul8 Specific Configurations:")
            print("=" * 60)
            
            configuration = workflow.get('configuration', {})
            agents = configuration.get('agents', [])
            
            for i, agent in enumerate(agents):
                print(f"\nAgent {i+1}: {agent.get('name', 'Unknown')}")
                
                # Check various fields for mul8 references
                fields_to_check = [
                    'name', 'description', 'systemPrompt', 'selectedTools',
                    'toolConfigurations', 'customTools', 'mcp', 'memory',
                    'modelCapabilities', 'environmentVariables'
                ]
                
                for field in fields_to_check:
                    value = agent.get(field)
                    if value and isinstance(value, (str, list, dict)):
                        value_str = json.dumps(value, default=str).lower()
                        if 'mul8' in value_str:
                            print(f"   🔍 {field}: {value}")
            
            return workflow
        else:
            print(f"❌ Failed to get workflow: {result.get('error')}")
            return None
            
    except Exception as e:
        return None

def main():
    """Main function to check mul8 configurations"""
    print("🔍 Mul8 Configuration Database Check")
    print("=" * 60)
    
    try:
        # Check workflows
        mul8_workflows = check_workflows_for_mul8()
        
        # Check library items
        mul8_library_items = check_library_for_mul8()
        
        # Check marketplace items
        mul8_marketplace_items = check_marketplace_for_mul8()
        
        # Summary
        total_mul8_items = len(mul8_workflows) + len(mul8_library_items) + len(mul8_marketplace_items)
        
        print(f"\n📊 Summary:")
        print(f"   Workflows with mul8: {len(mul8_workflows)}")
        print(f"   Library items with mul8: {len(mul8_library_items)}")
        print(f"   Marketplace items with mul8: {len(mul8_marketplace_items)}")
        print(f"   Total items with mul8: {total_mul8_items}")
        
        # If we found mul8 workflows, get detailed configuration for the first one
        if mul8_workflows:
            print(f"\n🔍 Getting detailed configuration for first mul8 workflow...")
            first_workflow = mul8_workflows[0]
            detailed_config = get_detailed_mul8_config(
                first_workflow['user_id'], 
                first_workflow['workflow_id']
            )
        
        if total_mul8_items == 0:
            print("\n✅ No mul8 configurations found in the database.")
        else:
            print(f"\n🎯 Found {total_mul8_items} items with mul8 configurations.")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Error during mul8 configuration check: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

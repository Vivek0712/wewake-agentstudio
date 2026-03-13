#!/usr/bin/env python3

"""
Script to clear all data from all DynamoDB tables in the system.
This will remove all workflows, agents, tools, library items, marketplace items, and user stats.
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

def clear_workflows_table():
    """Clear all data from the workflows table"""
    
    print("🗑️  Clearing Workflows Table...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all items in the workflows table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    user_id = item['user_id']
                    workflow_id = item['workflow_id']
                    
                    dynamodb_service.table.delete_item(
                        Key={
                            'user_id': user_id,
                            'workflow_id': workflow_id
                        }
                    )
                    deleted_count += 1
                    
                except Exception as e:
                    print(f"   ❌ Failed to delete workflow {item.get('workflow_id', 'unknown')}: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total workflows deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing workflows table: {e}")
        return False

def clear_library_table():
    """Clear all data from the library table"""
    
    print("🗑️  Clearing Library Table...")
    
    library_service = LibraryService()
    
    try:
        # Scan all items in the library table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = library_service.library_table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    user_id = item['user_id']
                    item_id = item['item_id']
                    
                    library_service.library_table.delete_item(
                        Key={
                            'user_id': user_id,
                            'item_id': item_id
                        }
                    )
                    deleted_count += 1
                    
                except Exception as e:
                    print(f"   ❌ Failed to delete library item {item.get('item_id', 'unknown')}: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total library items deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing library table: {e}")
        return False

def clear_marketplace_table():
    """Clear all data from the marketplace table"""
    
    print("🗑️  Clearing Marketplace Table...")
    
    marketplace_service = MarketplaceService()
    
    try:
        # Scan all items in the marketplace table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = marketplace_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    tool_id = item['tool_id']
                    
                    marketplace_service.table.delete_item(
                        Key={
                            'tool_id': tool_id
                        }
                    )
                    deleted_count += 1
                    print(f"   ✅ Deleted marketplace item: {tool_id}")
                    
                except Exception as e:
                    print(f"   ❌ Failed to delete marketplace item {item.get('tool_id', 'unknown')}: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total marketplace items deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing marketplace table: {e}")
        return False

def clear_user_stats_table():
    """Clear all data from the user stats table"""
    
    print("🗑️  Clearing User Stats Table...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all items in the user stats table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.stats_table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    user_id = item['user_id']
                    
                    dynamodb_service.stats_table.delete_item(
                        Key={
                            'user_id': user_id
                        }
                    )
                    deleted_count += 1
                    
                except Exception as e:
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total user stats deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing user stats table: {e}")
        return False

def clear_agents_table():
    """Clear all data from the agents table"""
    
    print("🗑️  Clearing Agents Table...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all items in the agents table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.agents_table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    user_id = item['user_id']
                    agent_id = item['agent_id']
                    
                    dynamodb_service.agents_table.delete_item(
                        Key={
                            'user_id': user_id,
                            'agent_id': agent_id
                        }
                    )
                    deleted_count += 1
                    
                except Exception as e:
                    print(f"   ❌ Failed to delete agent {item.get('agent_id', 'unknown')}: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total agents deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing agents table: {e}")
        return False

def clear_tools_table():
    """Clear all data from the tools table"""
    
    print("🗑️  Clearing Tools Table...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all items in the tools table
        scan_kwargs = {}
        deleted_count = 0
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.tools_table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete each item
            for item in items:
                try:
                    user_id = item['user_id']
                    tool_id = item['tool_id']
                    
                    dynamodb_service.tools_table.delete_item(
                        Key={
                            'user_id': user_id,
                            'tool_id': tool_id
                        }
                    )
                    deleted_count += 1
                    
                except Exception as e:
                    print(f"   ❌ Failed to delete tool {item.get('tool_id', 'unknown')}: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        print(f"   📊 Total tools deleted: {deleted_count}")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing tools table: {e}")
        return False

def confirm_clear_all_data():
    """Ask for confirmation before clearing all data"""
    
    print("⚠️  WARNING: This will delete ALL data from ALL database tables!")
    print("=" * 70)
    print("This includes:")
    print("   • All workflows")
    print("   • All agents")
    print("   • All tools")
    print("   • All library items")
    print("   • All marketplace items")
    print("   • All user statistics")
    print("=" * 70)
    print("This action is IRREVERSIBLE!")
    print("=" * 70)
    
    while True:
        confirmation = input("Type 'CLEAR ALL DATA' to confirm: ").strip()
        if confirmation == "CLEAR ALL DATA":
            return True
        elif confirmation.lower() in ['cancel', 'no', 'exit', 'quit']:
            return False
        else:
            print("❌ Please type 'CLEAR ALL DATA' exactly to confirm, or 'cancel' to abort.")

def main():
    """Main function to clear all database data"""
    
    print("🗑️  Database Clear All Data Tool")
    print("=" * 70)
    
    # Ask for confirmation
    if not confirm_clear_all_data():
        print("❌ Operation cancelled by user.")
        return False
    
    print("\n🚀 Starting database clear operation...")
    print("=" * 70)
    
    try:
        # Clear all tables
        results = []
        
        # Clear workflows table
        results.append(('Workflows', clear_workflows_table()))
        
        # Clear library table
        results.append(('Library', clear_library_table()))
        
        # Clear marketplace table
        results.append(('Marketplace', clear_marketplace_table()))
        
        # Clear user stats table
        results.append(('User Stats', clear_user_stats_table()))
        
        # Clear agents table
        results.append(('Agents', clear_agents_table()))
        
        # Clear tools table
        results.append(('Tools', clear_tools_table()))
        
        # Summary
        print("\n📊 Clear Operation Summary:")
        print("=" * 70)
        
        all_success = True
        for table_name, success in results:
            status = "✅ Success" if success else "❌ Failed"
            if not success:
                all_success = False
        
        if all_success:
            print("\n🎉 All database tables cleared successfully!")
            print("📝 All data has been removed from the system.")
            print("💡 You can now start fresh with a clean database.")
        else:
            print("\n⚠️  Some tables failed to clear completely.")
            print("💡 You may need to manually check the failed tables.")
        
        return all_success
        
    except Exception as e:
        print(f"\n💥 Error during database clear operation: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

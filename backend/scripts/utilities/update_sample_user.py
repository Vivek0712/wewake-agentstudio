#!/usr/bin/env python3
"""
Helper script to update sample workflows to use the actual authenticated user ID.
Run this after signing in with your account to associate sample workflows with your user.
"""

import os
import sys
import boto3
from dotenv import load_dotenv

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

# Load environment variables
load_dotenv()

def update_sample_workflows_user(old_user_id, new_user_id):
    """Update sample workflows to use the new user ID"""
    
    try:
        dynamodb_service = DynamoDBService()
        print("✅ Connected to DynamoDB")
    except Exception as e:
        print(f"❌ Failed to connect to DynamoDB: {e}")
        return False
    
    # Get all workflows for the old user
    try:
        result = dynamodb_service.list_workflows(old_user_id)
        if not result['success']:
            return False
        
        workflows = result['data']
        print(f"Found {len(workflows)} workflows to migrate:")
        
        # Get DynamoDB table directly for batch operations
        table = dynamodb_service.table
        
        migrated_count = 0
        for workflow in workflows:
            try:
                # Delete old item
                table.delete_item(
                    Key={
                        'user_id': old_user_id,
                        'workflow_id': workflow['workflow_id']
                    }
                )
                
                # Create new item with new user_id
                workflow['user_id'] = new_user_id
                table.put_item(Item=workflow)
                
                migrated_count += 1
                status_emoji = {"draft": "📝", "private": "🔒", "published": "🌟"}.get(workflow.get('status'), "❓")
                print(f"✅ {status_emoji} {workflow.get('name')}")
                
            except Exception as e:
                print(f"❌ Failed to migrate {workflow.get('name')}: {e}")
        
        print(f"\n🎉 Successfully migrated {migrated_count}/{len(workflows)} workflows!")
        
        # Verify migration
        result = dynamodb_service.list_workflows(new_user_id)
        if result['success']:
            print(f"✅ Verification: Found {len(result['data'])} workflows for new user")
        
        return migrated_count > 0
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        return False

if __name__ == "__main__":
    print("🔄 WeWake Agent Studio - Sample Workflow User Migration")
    
    old_user_id = "test-user-123"  # Default test user ID
    
    if len(sys.argv) > 1:
        new_user_id = sys.argv[1]
    else:
        print("1. Sign in to the application")
        print("2. Open browser DevTools (F12)")
        print("3. Go to Application tab > Local Storage > http://localhost:3000")
        print("\nExample: python update_sample_user.py 64e8b448-1091-703c-8a40-03fa87e19e3e")
        sys.exit(1)
    
    print("=" * 60)
    
    success = update_sample_workflows_user(old_user_id, new_user_id)
    
    if success:
        print(f"\n✅ Migration complete! Sign in to see your workflows.")
    else:
        sys.exit(1) 
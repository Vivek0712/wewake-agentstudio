#!/usr/bin/env python3
"""
Script to delete all workflows and clean up related data:
- Workflows from DynamoDB
- S3 blobs (configuration and builder-state)
- workflow_agents relationship records
- Update agent workflow counts
"""

import os
import sys
import boto3
from botocore.exceptions import ClientError

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from src.services.dynamodb_service import DynamoDBService
from src.services.storage_service import StorageService

def clear_all_workflows(confirm=False):
    """
    Delete all workflows and related data.
    
    Args:
        confirm: If True, proceed with deletion. If False, show preview only.
    """
    print("=" * 70)
    print("🗑️  Clear All Workflows")
    print("=" * 70)
    
    if not confirm:
        print("\n⚠️  DRY RUN MODE - No data will be deleted")
        print("   Add --confirm flag to actually delete workflows\n")
    
    # Initialize services
    dynamodb_service = DynamoDBService()
    storage_service = StorageService() if os.getenv('WORKFLOW_STORAGE_BUCKET') else None
    
    workflows_table = dynamodb_service.table
    workflow_agents_table = dynamodb_service.workflow_agents_table
    
    deleted_count = 0
    error_count = 0
    s3_deleted = 0
    relationships_deleted = 0
    
    try:
        # Scan all workflows
        print("📋 Scanning workflows...")
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in response:
            response = workflows_table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            workflows.extend(response.get('Items', []))
        
        print(f"   Found {len(workflows)} workflow(s)\n")
        
        if not workflows:
            print("✅ No workflows to delete")
            return
        
        # Process each workflow
        for workflow in workflows:
            user_id = workflow.get('user_id')
            workflow_id = workflow.get('workflow_id')
            workflow_name = workflow.get('name', 'Untitled')
            
            print(f"🗑️  Deleting workflow: {workflow_name} ({workflow_id})")
            
            try:
                # 1. Delete S3 blobs if storage service is available
                if storage_service:
                    config_key = workflow.get('configuration_s3_key')
                    builder_key = workflow.get('agent_builder_state_s3_key')
                    
                    if config_key:
                        try:
                            if confirm:
                                storage_service.delete_blob(config_key)
                            s3_deleted += 1
                            print(f"   ✅ S3 blob deleted: {config_key}")
                        except Exception as e:
                            print(f"   ⚠️  Error deleting S3 blob {config_key}: {e}")
                    
                    if builder_key:
                        try:
                            if confirm:
                                storage_service.delete_blob(builder_key)
                            s3_deleted += 1
                            print(f"   ✅ S3 blob deleted: {builder_key}")
                        except Exception as e:
                            print(f"   ⚠️  Error deleting S3 blob {builder_key}: {e}")
                
                # 2. Delete workflow_agents relationship records
                try:
                    if confirm:
                        dynamodb_service._delete_workflow_agent_relationships(workflow_id)
                    
                    # Count relationships (query to get count)
                    try:
                        rel_response = workflow_agents_table.query(
                            KeyConditionExpression='workflow_id = :workflow_id',
                            ExpressionAttributeValues={':workflow_id': workflow_id}
                        )
                        rel_count = len(rel_response.get('Items', []))
                        relationships_deleted += rel_count
                        
                        # Handle pagination for relationships
                        while 'LastEvaluatedKey' in rel_response:
                            rel_response = workflow_agents_table.query(
                                KeyConditionExpression='workflow_id = :workflow_id',
                                ExpressionAttributeValues={':workflow_id': workflow_id},
                                ExclusiveStartKey=rel_response['LastEvaluatedKey']
                            )
                            relationships_deleted += len(rel_response.get('Items', []))
                        
                        if rel_count > 0:
                            print(f"   ✅ {rel_count} relationship record(s) deleted")
                    except Exception as e:
                        print(f"   ⚠️  Error counting relationships: {e}")
                except Exception as e:
                    print(f"   ⚠️  Error deleting relationships: {e}")
                
                # 3. Update agent workflow counts before deleting workflow
                agent_ids = workflow.get('agent_ids', [])
                if agent_ids and confirm:
                    try:
                        dynamodb_service._update_agent_workflow_counts(agent_ids, increment=False)
                        print(f"   ✅ Updated workflow counts for {len(agent_ids)} agent(s)")
                    except Exception as e:
                        print(f"   ⚠️  Error updating agent workflow counts: {e}")
                
                # 4. Delete workflow from DynamoDB
                if confirm:
                    workflows_table.delete_item(
                        Key={
                            'user_id': user_id,
                            'workflow_id': workflow_id
                        }
                    )
                
                deleted_count += 1
                print(f"   ✅ Workflow deleted successfully\n")
                
            except Exception as e:
                error_count += 1
                print(f"   ❌ Error deleting workflow {workflow_id}: {e}\n")
                import traceback
                traceback.print_exc()
        
        # Summary
        print("=" * 70)
        print("📊 Summary")
        print("=" * 70)
        print(f"   Workflows processed: {len(workflows)}")
        print(f"   Workflows deleted: {deleted_count}")
        print(f"   S3 blobs deleted: {s3_deleted}")
        print(f"   Relationship records deleted: {relationships_deleted}")
        print(f"   Errors: {error_count}")
        
        if not confirm:
            print("\n⚠️  DRY RUN MODE - No data was actually deleted")
            print("   Run with --confirm flag to delete workflows")
        else:
            print("\n✅ All workflows cleared successfully!")
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Delete all workflows and related data')
    parser.add_argument('--confirm', action='store_true', 
                       help='Actually delete workflows (default: dry run)')
    
    args = parser.parse_args()
    
    clear_all_workflows(confirm=args.confirm)


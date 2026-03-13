#!/usr/bin/env python3
"""
Script to delete all workflows from DynamoDB and S3.
This will scan all workflows and delete them along with their S3 blobs.
"""

import os
import sys
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

# Load environment variables
load_dotenv()

# Initialize DynamoDB
table_name = os.getenv('DYNAMODB_TABLE', 'dev-agentic-workflows')
region = os.getenv('AWS_REGION', 'us-east-1')
dynamodb = boto3.resource('dynamodb', region_name=region)
table = dynamodb.Table(table_name)

# Initialize S3 client
storage_bucket = os.getenv('WORKFLOW_STORAGE_BUCKET')
s3_client = boto3.client('s3', region_name=region) if storage_bucket else None

def scan_all_workflows():
    """Scan all workflows from DynamoDB"""
    all_workflows = []
    last_evaluated_key = None
    
    print(f"📋 Scanning all workflows from table: {table_name}")
    
    while True:
        if last_evaluated_key:
            response = table.scan(ExclusiveStartKey=last_evaluated_key)
        else:
            response = table.scan()
        
        items = response.get('Items', [])
        all_workflows.extend(items)
        
        last_evaluated_key = response.get('LastEvaluatedKey')
        if not last_evaluated_key:
            break
    
    print(f"✅ Found {len(all_workflows)} workflow(s)")
    return all_workflows

def delete_s3_blobs(user_id, workflow_id):
    """Delete S3 blobs for a workflow"""
    if not s3_client or not storage_bucket:
        return
    
    prefixes = [
        f"{user_id}/{workflow_id}/configuration.json",
        f"{user_id}/{workflow_id}/builder-state.json",
        f"{user_id}/{workflow_id}/agent-configuration.json"
    ]
    
    deleted_count = 0
    for prefix in prefixes:
        try:
            s3_client.delete_object(Bucket=storage_bucket, Key=prefix)
            deleted_count += 1
            print(f"   🗑️  Deleted S3: {prefix}")
        except ClientError as e:
            if e.response['Error']['Code'] != 'NoSuchKey':
                print(f"   ⚠️  Error deleting S3 {prefix}: {e}")
    
    return deleted_count

def delete_all_workflows():
    """Delete all workflows from DynamoDB and S3"""
    workflows = scan_all_workflows()
    
    if not workflows:
        print("✅ No workflows found. Nothing to delete.")
        return
    
    print(f"\n⚠️  WARNING: About to delete {len(workflows)} workflow(s)")
    print("   This will delete:")
    print("   - All workflow records from DynamoDB")
    print("   - All configuration blobs from S3")
    print("   - All builder state blobs from S3")
    
    response = input("\n   Type 'DELETE' to confirm: ")
    if response != 'DELETE':
        print("❌ Deletion cancelled.")
        return
    
    print(f"\n🗑️  Deleting {len(workflows)} workflow(s)...")
    
    deleted_count = 0
    failed_count = 0
    s3_deleted = 0
    
    for workflow in workflows:
        user_id = workflow.get('user_id', 'unknown')
        workflow_id = workflow.get('workflow_id', 'unknown')
        
        try:
            # Delete S3 blobs first
            s3_count = delete_s3_blobs(user_id, workflow_id)
            s3_deleted += s3_count
            
            # Delete from DynamoDB
            table.delete_item(
                Key={
                    'user_id': user_id,
                    'workflow_id': workflow_id
                }
            )
            
            deleted_count += 1
            print(f"✅ Deleted workflow: {workflow_id} (user: {user_id})")
            
        except ClientError as e:
            failed_count += 1
            print(f"❌ Failed to delete workflow {workflow_id}: {e}")
        except Exception as e:
            failed_count += 1
            print(f"❌ Error deleting workflow {workflow_id}: {e}")
    
    print(f"\n📊 Deletion Summary:")
    print(f"   ✅ Successfully deleted: {deleted_count}")
    print(f"   ❌ Failed: {failed_count}")
    print(f"   🗑️  S3 blobs deleted: {s3_deleted}")
    
    # Verify deletion
    print(f"\n🔍 Verifying deletion...")
    remaining = scan_all_workflows()
    if len(remaining) == 0:
        print("✅ All workflows deleted successfully!")
    else:
        print(f"⚠️  Warning: {len(remaining)} workflow(s) still remain in the database")

if __name__ == '__main__':
    try:
        delete_all_workflows()
    except KeyboardInterrupt:
        print("\n\n❌ Deletion cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


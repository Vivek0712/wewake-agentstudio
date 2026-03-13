#!/usr/bin/env python3

"""
Script to fix the multvivek workflow by converting it to a proper multi-agent workflow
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

def fix_multvivek_workflow():
    """Fix the multvivek workflow to be a proper multi-agent workflow"""
    print("🔧 Fixing multvivek workflow to be a proper multi-agent workflow...")
    
    # Get DynamoDB resource to find multvivek workflow
    dynamodb = boto3.resource('dynamodb')
    workflows_table = dynamodb.Table('dev-agentic-workflows')
    
    try:
        # Scan for multvivek workflow
        response = workflows_table.scan()
        workflows = response.get('Items', [])
        
        multvivek_workflows = []
        for workflow in workflows:
            workflow_name = workflow.get('name', '').lower()
            if 'multvivek' in workflow_name:
                multvivek_workflows.append(workflow)
        
        if not multvivek_workflows:
            print("❌ No multvivek workflow found")
            return False
        
        # Get the most recent multvivek workflow
        multvivek_workflow = max(multvivek_workflows, key=lambda w: w.get('created_at', ''))
        user_id = multvivek_workflow.get('user_id')
        workflow_id = multvivek_workflow.get('workflow_id')
        
        print(f"✅ Found multvivek workflow: {multvivek_workflow.get('name')}")
        print(f"   Workflow ID: {workflow_id}")
        
        # Check current state
        current_type = multvivek_workflow.get('type')
        current_topology = multvivek_workflow.get('configuration', {}).get('topology')
        current_flow_type = multvivek_workflow.get('configuration', {}).get('flowType')
        
        print(f"📝 Current Type: {current_type}")
        print(f"📝 Current Topology: {current_topology}")
        print(f"📝 Current Flow Type: {current_flow_type}")
        
        # Check if it needs fixing
        if current_type == 'multi_agent' and current_topology == 'agent-as-tools':
            print("✅ Workflow is already correctly configured as multi-agent with agent-as-tools topology")
            return True
        
        # Prepare the fix
        print(f"\n🔧 Fixing workflow configuration...")
        
        # Update the workflow configuration
        updated_configuration = multvivek_workflow.get('configuration', {}).copy()
        updated_configuration['flowType'] = 'multi-agent'
        updated_configuration['topology'] = 'agent-as-tools'
        
        # Prepare the update data
        update_data = {
            'type': 'multi_agent',
            'configuration': updated_configuration
        }
        
        print(f"📤 Update data:")
        print(json.dumps(update_data, indent=2, default=str))
        
        # Update the workflow
        dynamodb_service = DynamoDBService()
        update_result = dynamodb_service.update_workflow(user_id, workflow_id, update_data)
        
        if update_result['success']:
            print(f"✅ Workflow updated successfully!")
            
            # Verify the update
            verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
            if verify_result['success']:
                updated_workflow = verify_result['data']
                new_type = updated_workflow.get('type')
                new_topology = updated_workflow.get('configuration', {}).get('topology')
                new_flow_type = updated_workflow.get('configuration', {}).get('flowType')
                
                print(f"\n📝 Verification:")
                print(f"   New Type: {new_type}")
                print(f"   New Topology: {new_topology}")
                print(f"   New Flow Type: {new_flow_type}")
                
                if new_type == 'multi_agent' and new_topology == 'agent-as-tools':
                    print(f"   ✅ Successfully converted to multi-agent workflow with agent-as-tools topology!")
                    return True
                else:
                    print(f"   ❌ Update verification failed")
                    return False
            else:
                print(f"❌ Failed to verify update: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to update workflow: {update_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error fixing multvivek workflow: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function to fix multvivek workflow"""
    print("🔧 Multvivek Workflow Fix")
    print("=" * 60)
    
    try:
        # Fix the multvivek workflow
        fix_success = fix_multvivek_workflow()
        
        print("\n📊 Summary:")
        print("=" * 60)
        if fix_success:
            print("✅ Multvivek workflow successfully converted to multi-agent with agent-as-tools topology")
            print("💡 The workflow should now appear as multi-agent in the UI")
        else:
            print("❌ Failed to fix multvivek workflow")
        
        print("\n🎯 Next Steps:")
        print("   1. The multvivek workflow should now appear as multi-agent in the UI")
        print("   2. You can add more agents to create a proper agent-as-tools setup")
        print("   3. The frontend fix should prevent this issue in future workflows")
        
        return fix_success
        
    except Exception as e:
        print(f"\n💥 Error during workflow fix: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

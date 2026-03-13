#!/usr/bin/env python3

"""
Script to fix the multi-tool1 workflow by converting it to a proper multi-agent workflow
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

def fix_multi_tool1_workflow():
    """Fix the multi-tool1 workflow to be a proper multi-agent workflow"""
    print("🔧 Fixing multi-tool1 workflow to be a proper multi-agent workflow...")
    
    # Known multi-tool1 workflow details
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "91ef838b-fae1-4edd-af47-37a2c3d37a23"
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Get the current workflow
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if not result['success']:
            print(f"❌ Failed to get workflow: {result.get('error')}")
            return False
        
        workflow = result['data']
        print(f"✅ Found workflow: {workflow.get('name')}")
        
        # Check current state
        current_type = workflow.get('type')
        current_topology = workflow.get('configuration', {}).get('topology')
        current_flow_type = workflow.get('configuration', {}).get('flowType')
        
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
        updated_configuration = workflow.get('configuration', {}).copy()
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
        print(f"❌ Error fixing workflow: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_proper_multi_agent_workflow():
    """Create a new proper multi-agent workflow as an example"""
    print("\n🔧 Creating a new proper multi-agent workflow as example...")
    
    dynamodb_service = DynamoDBService()
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    
    # Create a proper multi-agent workflow with agent-as-tools topology
    workflow_data = {
        'name': 'Proper Multi-Agent Agent as Tools',
        'description': 'A properly configured multi-agent workflow with agent-as-tools topology',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit type
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    print("📤 Creating workflow with data:")
    print(json.dumps(workflow_data, indent=2))
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Created proper multi-agent workflow!")
        print(f"   Workflow ID: {workflow_id}")
        print(f"   Name: {workflow_data['name']}")
        print(f"   Type: {workflow_data['type']}")
        print(f"   Topology: {workflow_data['configuration']['topology']}")
        
        return workflow_id
    else:
        print(f"❌ Failed to create workflow: {result.get('error')}")
        return None

def main():
    """Main function to fix the multi-tool1 workflow"""
    print("🔧 Multi-Tool1 Workflow Fix")
    print("=" * 60)
    
    try:
        # Fix the existing multi-tool1 workflow
        fix_success = fix_multi_tool1_workflow()
        
        # Create a new proper multi-agent workflow as example
        new_workflow_id = create_proper_multi_agent_workflow()
        
        print("\n📊 Summary:")
        print("=" * 60)
        if fix_success:
            print("✅ Multi-tool1 workflow successfully converted to multi-agent with agent-as-tools topology")
        else:
            print("❌ Failed to fix multi-tool1 workflow")
        
        if new_workflow_id:
            print(f"✅ Created new example multi-agent workflow: {new_workflow_id}")
        else:
            print("❌ Failed to create new example workflow")
        
        print("\n💡 Next Steps:")
        print("   1. The multi-tool1 workflow should now appear as multi-agent in the UI")
        print("   2. You can add more agents to create a proper agent-as-tools setup")
        print("   3. The workflow creation process should work correctly for future multi-agent workflows")
        
        return fix_success
        
    except Exception as e:
        print(f"\n💥 Error during workflow fix: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

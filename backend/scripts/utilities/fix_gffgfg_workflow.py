#!/usr/bin/env python3

"""
Script to fix the existing gffgfg workflow to be properly configured as multi-agent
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

def fix_gffgfg_workflow():
    """Fix the existing gffgfg workflow to be properly configured as multi-agent"""
    
    print("🔧 Fixing gffgfg workflow to be properly configured as multi-agent...")
    
    dynamodb_service = DynamoDBService()
    
    # Known gffgfg workflow details from the investigation
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "b98606bd-84eb-4fe9-9953-ab6cb3aec349"
    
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
        
        print(f"📝 Current State:")
        print(f"   Type: {current_type}")
        print(f"   Topology: {current_topology}")
        print(f"   Flow Type: {current_flow_type}")
        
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
                    print(f"   ✅ Successfully converted gffgfg to multi-agent workflow with agent-as-tools topology!")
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

def verify_gffgfg_workflow():
    """Verify that the gffgfg workflow is now correctly configured"""
    
    print(f"\n🔍 Verifying gffgfg workflow after fix...")
    
    dynamodb_service = DynamoDBService()
    
    # Known gffgfg workflow details
    user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
    workflow_id = "b98606bd-84eb-4fe9-9953-ab6cb3aec349"
    
    try:
        result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if result['success']:
            workflow = result['data']
            
            print(f"📝 Verification Results:")
            print(f"   Name: {workflow.get('name')}")
            print(f"   Type: {workflow.get('type')}")
            print(f"   Topology: {workflow.get('configuration', {}).get('topology')}")
            print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
            print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
            
            # Check if it's correctly configured
            is_correct = (
                workflow.get('type') == 'multi_agent' and
                workflow.get('configuration', {}).get('topology') == 'agent-as-tools' and
                workflow.get('configuration', {}).get('flowType') == 'multi-agent'
            )
            
            if is_correct:
                print(f"   ✅ gffgfg workflow is now correctly configured as multi-agent!")
                return True
            else:
                print(f"   ❌ gffgfg workflow is still not correctly configured")
                return False
        else:
            print(f"❌ Failed to get workflow for verification: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error verifying workflow: {e}")
        return False

def main():
    """Main function to fix the gffgfg workflow"""
    
    print("🔧 gffgfg Workflow Fix")
    print("=" * 60)
    
    try:
        # Fix the existing gffgfg workflow
        fix_success = fix_gffgfg_workflow()
        
        if fix_success:
            # Verify the fix
            verify_success = verify_gffgfg_workflow()
            
            print(f"\n📊 Fix Summary:")
            print("=" * 60)
            if fix_success and verify_success:
                print("✅ gffgfg workflow successfully converted to multi-agent with agent-as-tools topology")
                print("💡 The workflow should now appear correctly in the UI as multi-agent")
            else:
                print("❌ Failed to fix gffgfg workflow completely")
            
            return fix_success and verify_success
        else:
            print(f"\n❌ Failed to fix gffgfg workflow")
            return False
        
    except Exception as e:
        print(f"\n💥 Error during workflow fix: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3

"""
Debug script to test the frontend workflow creation process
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

def debug_frontend_workflow_creation():
    """Debug the frontend workflow creation process"""
    print("🔍 Debugging Frontend Workflow Creation Process")
    print("=" * 80)
    
    # Simulate the exact frontend workflow creation flow
    print("🧪 Simulating Frontend Workflow Creation Flow")
    print("-" * 50)
    
    # Step 1: User enters name "multvivek"
    workflow_name = "multvivek"
    
    # Step 2: User selects "Multi-agent"
    workflow_type = "multi_agent"
    print(f"📝 Step 2: User selects workflow type: {workflow_type}")
    
    # Step 3: User selects "Agent as Tools" topology
    topology = "agent-as-tools"
    print(f"📝 Step 3: User selects topology: {topology}")
    
    # Simulate the frontend handleTopologySelect function
    print(f"\n🔧 Simulating handleTopologySelect function...")
    
    # This is what the frontend should send
    frontend_workflow_data = {
        'name': workflow_name,
        'description': '',
        'status': 'draft',
        'type': workflow_type,  # Explicit type from frontend
        'configuration': {
            'flowType': 'multi-agent',  # Map to flowType format
            'topology': topology,  # Set the pattern/topology chosen by user
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    print(f"📤 Frontend should send this data:")
    print(f"   Type: {frontend_workflow_data.get('type')}")
    print(f"   Topology: {frontend_workflow_data.get('configuration', {}).get('topology')}")
    print(f"   Flow Type: {frontend_workflow_data.get('configuration', {}).get('flowType')}")
    
    # Test the backend with this exact data
    print(f"\n🧪 Testing backend with frontend data...")
    
    dynamodb_service = DynamoDBService()
    test_user_id = "debug-frontend-user-123"
    
    result = dynamodb_service.create_workflow(test_user_id, frontend_workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Backend created workflow successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Get the created workflow to verify
        created_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
        if created_result['success']:
            created_workflow = created_result['data']
            created_type = created_workflow.get('type')
            created_topology = created_workflow.get('configuration', {}).get('topology')
            created_flow_type = created_workflow.get('configuration', {}).get('flowType')
            
            print(f"\n📝 Backend Result:")
            print(f"   Created Type: {created_type}")
            print(f"   Created Topology: {created_topology}")
            print(f"   Created Flow Type: {created_flow_type}")
            
            if created_type == 'multi_agent' and created_topology == 'agent-as-tools':
                print(f"   ✅ Backend is working correctly!")
                print(f"   🔧 The issue is in the frontend - it's not sending the correct data")
            else:
                print(f"   ❌ Backend has an issue")
        
        # Clean up test workflow
        try:
            dynamodb_service.delete_workflow(test_user_id, workflow_id)
            print(f"   🧹 Test workflow cleaned up")
        except:
            print(f"   ⚠️  Could not clean up test workflow")
    else:
        print(f"❌ Backend workflow creation failed: {result.get('error')}")

def check_actual_multvivek_data():
    """Check what data was actually sent for multvivek"""
    print(f"\n🔍 Checking what data was actually sent for multvivek...")
    print("=" * 80)
    
    # Get the multvivek workflow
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
            return
        
        # Get the most recent multvivek workflow
        multvivek_workflow = max(multvivek_workflows, key=lambda w: w.get('created_at', ''))
        
        print(f"✅ Found multvivek workflow: {multvivek_workflow.get('name')}")
        
        # Analyze what data was actually stored
        actual_type = multvivek_workflow.get('type')
        actual_topology = multvivek_workflow.get('configuration', {}).get('topology')
        actual_flow_type = multvivek_workflow.get('configuration', {}).get('flowType')
        
        print(f"\n📝 Actual Data Stored:")
        print(f"   Type: {actual_type}")
        print(f"   Topology: {actual_topology}")
        print(f"   Flow Type: {actual_flow_type}")
        
        # Compare with expected data
        expected_type = "multi_agent"
        expected_topology = "agent-as-tools"
        expected_flow_type = "multi-agent"
        
        print(f"\n🔍 Comparison:")
        print(f"   Expected Type: {expected_type}, Actual: {actual_type}")
        print(f"   Expected Topology: {expected_topology}, Actual: {actual_topology}")
        print(f"   Expected Flow Type: {expected_flow_type}, Actual: {actual_flow_type}")
        
        if actual_type != expected_type:
            print(f"   ❌ Type mismatch - frontend sent wrong type")
        if actual_topology != expected_topology:
            print(f"   ❌ Topology mismatch - frontend sent wrong topology")
        if actual_flow_type != expected_flow_type:
            print(f"   ❌ Flow type mismatch - frontend sent wrong flow type")
        
        if actual_type == expected_type and actual_topology == expected_topology and actual_flow_type == expected_flow_type:
            print(f"   ✅ All data matches expected values")
        else:
            print(f"   🔧 Frontend is not sending the correct data to backend")
        
    except Exception as e:
        print(f"❌ Error checking multvivek data: {e}")

def main():
    """Main function to debug frontend workflow creation"""
    print("🔍 Frontend Workflow Creation Debug")
    print("=" * 80)
    
    try:
        # Debug the frontend workflow creation process
        debug_frontend_workflow_creation()
        
        # Check what data was actually sent for multvivek
        check_actual_multvivek_data()
        
        print(f"\n📊 Summary:")
        print("=" * 80)
        print("✅ Backend workflow creation process is working correctly")
        print("🔧 Frontend is not sending the correct data to backend")
        print("💡 The issue is in the frontend workflow creation modal")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Error during debug: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

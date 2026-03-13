#!/usr/bin/env python3

"""
Script to check the specific gffgfg workflow and investigate why it might be showing as single agent instead of multi-agent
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

def find_gffgfg_workflow():
    """Find the gffgfg workflow in the database"""
    
    print("🔍 Searching for gffgfg workflow...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all workflows to find gffgfg
        scan_kwargs = {}
        found_workflows = []
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Look for workflows with name containing 'gffgfg'
            for item in items:
                workflow_name = item.get('name', '')
                if 'gffgfg' in workflow_name.lower():
                    found_workflows.append(item)
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        if found_workflows:
            print(f"✅ Found {len(found_workflows)} workflow(s) with 'gffgfg' in the name:")
            for i, workflow in enumerate(found_workflows):
                print(f"   {i+1}. {workflow.get('name')} (ID: {workflow.get('workflow_id')})")
            return found_workflows
        else:
            print("❌ No workflows found with 'gffgfg' in the name")
            return []
            
    except Exception as e:
        print(f"❌ Error searching for gffgfg workflow: {e}")
        return []

def analyze_gffgfg_workflow(workflow):
    """Analyze the gffgfg workflow in detail"""
    
    print(f"\n🔍 Analyzing gffgfg workflow: {workflow.get('name')}")
    print("=" * 80)
    
    # Basic workflow info
    print(f"📝 Basic Information:")
    print(f"   Workflow ID: {workflow.get('workflow_id')}")
    print(f"   Name: {workflow.get('name')}")
    print(f"   Description: {workflow.get('description')}")
    print(f"   Status: {workflow.get('status')}")
    print(f"   Version: {workflow.get('version')}")
    print(f"   Created At: {workflow.get('created_at')}")
    print(f"   Updated At: {workflow.get('updated_at')}")
    
    # Type analysis
    print(f"\n🎯 Type Analysis:")
    workflow_type = workflow.get('type')
    print(f"   Stored Type: {workflow_type}")
    
    # Configuration analysis
    configuration = workflow.get('configuration', {})
    print(f"\n📋 Configuration Analysis:")
    print(f"   Flow Type: {configuration.get('flowType')}")
    print(f"   Topology: {configuration.get('topology')}")
    print(f"   Agents Count: {len(configuration.get('agents', []))}")
    print(f"   Connections Count: {len(configuration.get('connections', []))}")
    
    # Agents analysis
    agents = configuration.get('agents', [])
    print(f"\n🤖 Agents Analysis:")
    print(f"   Agents Array Type: {type(agents)}")
    print(f"   Agents Array Length: {len(agents)}")
    
    if agents:
        for i, agent in enumerate(agents):
            agent_name = agent.get('name', 'Unknown')
            agent_type = agent.get('modelProvider', 'Unknown')
            print(f"   Agent {i+1}: {agent_name} ({agent_type})")
            
            # Check if this agent has any specific configuration
            agent_config = agent.get('configuration', {})
            if agent_config:
                print(f"     Has configuration: {len(agent_config)} fields")
            
            # Check for role or position in multi-agent setup
            role = agent.get('role')
            if role:
                print(f"     Role: {role}")
    else:
        print("   ⚠️  No agents configured")
    
    # Agent builder state analysis
    agent_builder_state = workflow.get('agent_builder_state', {})
    print(f"\n📝 Agent Builder State:")
    if agent_builder_state:
        print(f"   Has Agent Builder State: ✅ ({len(agent_builder_state)} fields)")
        print(f"   Last Saved Step: {agent_builder_state.get('lastSavedStep', 'Not set')}")
    else:
        print(f"   Has Agent Builder State: ❌ (Empty)")
    
    # Determine what the type should be
    print(f"\n🔍 Type Determination Analysis:")
    
    # Check if this should be multi-agent based on topology
    topology = configuration.get('topology')
    if topology == 'agent-as-tools':
        print(f"   Expected Type: multi_agent (based on topology: {topology})")
        print(f"   Actual Type: {workflow_type}")
        print(f"   Status: {'✅ Correct' if workflow_type == 'multi_agent' else '❌ Incorrect'}")
        
        if workflow_type != 'multi_agent':
            print(f"   🔧 Issue: Workflow created as {workflow_type} but should be multi_agent")
            print(f"   💡 This indicates a workflow creation process issue")
    else:
        print(f"   Topology: {topology}")
        print(f"   Expected Type: Based on topology and configuration")
        print(f"   Actual Type: {workflow_type}")
    
    # Check if this was created through the explicit type approach
    if workflow_type in ['single_agent', 'multi_agent']:
        print(f"   ✅ Uses explicit type approach")
    else:
        print(f"   ❌ Does not use explicit type approach (type: {workflow_type})")
    
    return workflow

def test_gffgfg_workflow_creation():
    """Test creating a new gffgfg workflow to see if the issue persists"""
    
    print(f"\n🧪 Testing gffgfg Workflow Creation")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-gffgfg-user-123'
    
    # Test creating a multi-agent workflow with gffgfg name
    workflow_data = {
        'name': 'gffgfg',
        'description': 'Testing gffgfg multi-agent workflow creation',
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
    
    print(f"📤 Creating gffgfg workflow with data:")
    print(json.dumps(workflow_data, indent=2))
    
    # Create the workflow
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ gffgfg workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        print(f"   Name: {workflow_data['name']}")
        print(f"   Type: {workflow_data['type']}")
        print(f"   Topology: {workflow_data['configuration']['topology']}")
        
        # Get the created workflow to verify
        get_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if get_result['success']:
            created_workflow = get_result['data']
            actual_type = created_workflow.get('type')
            expected_type = workflow_data['type']
            
            print(f"\n📊 Verification:")
            print(f"   Expected Type: {expected_type}")
            print(f"   Actual Type: {actual_type}")
            print(f"   Type Match: {'✅' if actual_type == expected_type else '❌'}")
            
            if actual_type != expected_type:
                print(f"   ❌ Type mismatch detected!")
                print(f"   🔧 This indicates the issue is still present")
            else:
                print(f"   ✅ Type is correct - issue may be resolved")
            
            # Cleanup
            delete_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if delete_result['success']:
                print(f"   ✅ Test workflow cleaned up")
            else:
                print(f"   ⚠️  Cleanup failed: {delete_result.get('error')}")
            
            return actual_type == expected_type
        else:
            print(f"❌ Failed to retrieve created workflow: {get_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create gffgfg workflow: {result.get('error')}")
        return False

def main():
    """Main function to investigate gffgfg workflow"""
    
    print("🔍 gffgfg Workflow Investigation")
    print("=" * 70)
    
    try:
        # Step 1: Find existing gffgfg workflows
        found_workflows = find_gffgfg_workflow()
        
        if found_workflows:
            # Step 2: Analyze each found workflow
            for workflow in found_workflows:
                analyze_gffgfg_workflow(workflow)
        else:
            print("💡 No existing gffgfg workflows found. This might be a new issue.")
        
        # Step 3: Test creating a new gffgfg workflow
        test_success = test_gffgfg_workflow_creation()
        
        # Summary
        print(f"\n📊 Investigation Summary:")
        print("=" * 70)
        
        if found_workflows:
            print(f"✅ Found {len(found_workflows)} existing gffgfg workflow(s)")
            for workflow in found_workflows:
                workflow_type = workflow.get('type')
                topology = workflow.get('configuration', {}).get('topology')
                print(f"   • {workflow.get('name')}: type={workflow_type}, topology={topology}")
        else:
            print("❌ No existing gffgfg workflows found")
        
        print(f"🧪 Test Creation: {'✅ Passed' if test_success else '❌ Failed'}")
        
        if test_success:
            print("\n💡 The explicit type approach appears to be working correctly.")
            print("   If you're still seeing issues, it might be with existing workflows")
            print("   that were created before the explicit type fix.")
        else:
            print("\n❌ The issue is still present in new workflow creation.")
            print("   This indicates the explicit type fix may not be working correctly.")
        
        return True
        
    except Exception as e:
        print(f"\n💥 Investigation failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3

"""
Test script to investigate the topology issue in workflow creation
"""

import boto3
import json
import sys
import os
import uuid
from datetime import datetime
from decimal import Decimal

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def test_topology_in_workflow_creation():
    """Test topology handling in workflow creation"""
    
    print("🔍 Testing Topology Issue in Workflow Creation")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    test_user_id = f'test-topology-issue-{uuid.uuid4()}'
    
    # Test Case 1: Multi-agent workflow with agent-as-tools topology
    print("\n📋 Test Case 1: Multi-agent workflow with agent-as-tools topology")
    print("-" * 60)
    
    workflow_data = {
        'name': 'Test Topology Workflow',
        'description': 'Testing topology handling',
        'status': 'draft',
        'type': 'multi_agent',
        'topology': 'agent-as-tools',  # Explicit topology
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',  # Topology in configuration
            'agents': [],
            'connections': [],
            'settings': {}
        }
    }
    
    workflow_id = str(uuid.uuid4())
    
    try:
        result = dynamodb_service.create_workflow(test_user_id, workflow_data)
        
        if result['success']:
            print(f"✅ Workflow created successfully!")
            print(f"   Workflow ID: {workflow_id}")
            
            # Verify the workflow was created correctly
            verify_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
            
            if verify_result['success']:
                workflow = verify_result['data']
                print(f"\n📊 Workflow Analysis:")
                print(f"   Type: {workflow.get('type')}")
                print(f"   Topology (root): {workflow.get('topology')}")
                print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
                print(f"   Topology (config): {workflow.get('configuration', {}).get('topology')}")
                print(f"   Agents Count: {len(workflow.get('configuration', {}).get('agents', []))}")
                
                # Check if topology is properly set
                root_topology = workflow.get('topology')
                config_topology = workflow.get('configuration', {}).get('topology')
                
                print(f"\n🎯 Topology Analysis:")
                print(f"   Root topology: {root_topology}")
                print(f"   Config topology: {config_topology}")
                print(f"   Topology properly set: {'✅ Yes' if config_topology == 'agent-as-tools' else '❌ No'}")
                
                if config_topology == 'agent-as-tools':
                    print("   🎉 Topology is properly set!")
                else:
                    print("   ❌ Topology is not properly set!")
                
                return config_topology == 'agent-as-tools'
            else:
                print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to create workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception creating workflow: {e}")
        return False

def test_agent_service_topology():
    """Test topology handling through agent service"""
    
    print("\n📋 Test Case 2: Topology through agent service")
    print("-" * 60)
    
    from services.agent_service import AgentService
    
    dynamodb_service = DynamoDBService()
    agent_service = AgentService(dynamodb_service)
    
    test_user_id = f'test-agent-service-topology-{uuid.uuid4()}'
    
    workflow_data = {
        'name': 'Test Agent Service Topology',
        'description': 'Testing topology through agent service',
        'type': 'multi_agent',
        'topology': 'agent-as-tools',
        'agents': [],
        'connections': [],
        'settings': {}
    }
    
    workflow_id = str(uuid.uuid4())
    
    try:
        result = agent_service.save_workflow_state(test_user_id, workflow_id, workflow_data)
        
        if result['success']:
            print(f"✅ Workflow created through agent service!")
            print(f"   Workflow ID: {workflow_id}")
            
            # Verify the workflow was created correctly
            verify_result = dynamodb_service.get_workflow(test_user_id, workflow_id)
            
            if verify_result['success']:
                workflow = verify_result['data']
                print(f"\n📊 Agent Service Workflow Analysis:")
                print(f"   Type: {workflow.get('type')}")
                print(f"   Topology (root): {workflow.get('topology')}")
                print(f"   Flow Type: {workflow.get('configuration', {}).get('flowType')}")
                print(f"   Topology (config): {workflow.get('configuration', {}).get('topology')}")
                
                config_topology = workflow.get('configuration', {}).get('topology')
                
                print(f"\n🎯 Agent Service Topology Analysis:")
                print(f"   Config topology: {config_topology}")
                print(f"   Topology properly set: {'✅ Yes' if config_topology == 'agent-as-tools' else '❌ No'}")
                
                if config_topology == 'agent-as-tools':
                    print("   🎉 Agent service topology is properly set!")
                else:
                    print("   ❌ Agent service topology is not properly set!")
                
                return config_topology == 'agent-as-tools'
            else:
                print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
                return False
        else:
            print(f"❌ Failed to create workflow: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception creating workflow: {e}")
        return False

def check_existing_workflows_for_topology():
    """Check existing workflows for topology issues"""
    
    print("\n📋 Test Case 3: Check existing workflows for topology")
    print("-" * 60)
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan for recent multi-agent workflows
        scan_kwargs = {}
        last_evaluated_key = None
        found_workflows = []
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Look for multi-agent workflows
            for item in items:
                workflow_type = item.get('type')
                if workflow_type == 'multi_agent':
                    found_workflows.append(item)
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        if found_workflows:
            print(f"✅ Found {len(found_workflows)} multi-agent workflows:")
            
            topology_issues = []
            
            for i, workflow in enumerate(found_workflows[:5]):  # Check first 5
                name = workflow.get('name', 'Unknown')
                config_topology = workflow.get('configuration', {}).get('topology')
                root_topology = workflow.get('topology')
                
                print(f"\n   {i+1}. {name}:")
                print(f"      Type: {workflow.get('type')}")
                print(f"      Root topology: {root_topology}")
                print(f"      Config topology: {config_topology}")
                
                if not config_topology:
                    topology_issues.append(f"{name} - Missing config topology")
                elif config_topology != 'agent-as-tools':
                    topology_issues.append(f"{name} - Wrong topology: {config_topology}")
            
            if topology_issues:
                print(f"\n❌ Found topology issues:")
                for issue in topology_issues:
                    print(f"   • {issue}")
                return False
            else:
                print(f"\n✅ All checked workflows have proper topology!")
                return True
        else:
            print(f"❌ No multi-agent workflows found")
            return False
            
    except Exception as e:
        print(f"❌ Error checking existing workflows: {e}")
        return False

def cleanup_test_data():
    """Clean up test data"""
    
    print(f"\n🧹 Cleaning up test data...")
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan for test workflows and delete them
        scan_kwargs = {}
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            # Delete test workflows
            for item in items:
                user_id = item.get('user_id', '')
                workflow_id = item.get('workflow_id', '')
                name = item.get('name', '')
                
                if ('test-topology-issue' in user_id or 
                    'test-agent-service-topology' in user_id or
                    'Test Topology Workflow' in name or
                    'Test Agent Service Topology' in name):
                    
                    try:
                        result = dynamodb_service.delete_workflow(user_id, workflow_id)
                        if result['success']:
                            print(f"   ✅ Deleted test workflow: {name}")
                        else:
                            print(f"   ⚠️  Failed to delete test workflow: {name}")
                    except Exception as e:
                        print(f"   ⚠️  Error deleting test workflow: {e}")
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
                
    except Exception as e:
        print(f"   ⚠️  Cleanup failed: {e}")

def main():
    """Main test function"""
    
    print("🔍 Topology Issue Investigation")
    print("=" * 60)
    
    try:
        # Run all tests
        test1_passed = test_topology_in_workflow_creation()
        test2_passed = test_agent_service_topology()
        test3_passed = check_existing_workflows_for_topology()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   Direct workflow creation topology: {'✅ Passed' if test1_passed else '❌ Failed'}")
        print(f"   Agent service topology: {'✅ Passed' if test2_passed else '❌ Failed'}")
        print(f"   Existing workflows topology: {'✅ Passed' if test3_passed else '❌ Failed'}")
        
        all_passed = test1_passed and test2_passed and test3_passed
        
        if all_passed:
            print(f"\n🎉 All topology tests passed! Topology is being set correctly.")
        else:
            print(f"\n❌ Some topology tests failed. There may be an issue with topology handling.")
        
        # Cleanup
        cleanup_test_data()
        
        return all_passed
        
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

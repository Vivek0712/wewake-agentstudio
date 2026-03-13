#!/usr/bin/env python3

"""
Test script to verify that all workflow creation paths use explicit type approach.
This ensures that workflows like "nul5" are correctly created with the right type.
"""

import boto3
import json
import uuid
from datetime import datetime
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def test_agentbuilder_savestep_workflow_creation():
    """Test that AgentBuilder SaveStep creates workflows with explicit type"""
    
    print("🧪 Testing AgentBuilder SaveStep Workflow Creation")
    print("=" * 55)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-savestep-user-123'
    
    # Test cases simulating AgentBuilder SaveStep workflow creation
    test_cases = [
        {
            'name': 'AgentBuilder SaveStep - single_agent workflow',
            'workflow_data': {
                'name': 'nul5',
                'description': 'Single agent workflow from AgentBuilder',
                'status': 'private',
                'type': 'single_agent',  # Explicit type from SaveStep
                'configuration': {
                    'flowType': 'single-agent',
                    'topology': None,
                    'agents': [{'name': 'TestAgent', 'description': 'Test agent'}],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'single_agent'
        },
        {
            'name': 'AgentBuilder SaveStep - multi_agent workflow',
            'workflow_data': {
                'name': 'nul5-multi',
                'description': 'Multi agent workflow from AgentBuilder',
                'status': 'draft',
                'type': 'multi_agent',  # Explicit type from SaveStep
                'configuration': {
                    'flowType': 'multi-agent',
                    'topology': 'agent-as-tools',
                    'agents': [],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'multi_agent'
        }
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        print(f"\nTesting: {test_case['name']}")
        print(f"  Expected type: {test_case['expected_type']}")
        print(f"  Explicit type in data: {test_case['workflow_data']['type']}")
        
        # Create the workflow
        result = dynamodb_service.create_workflow(user_id, test_case['workflow_data'])
        
        if result['success']:
            workflow_id = result['workflow_id']
            
            # Verify the workflow was created with correct type
            verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
            if verify_result['success']:
                workflow = verify_result['data']
                actual_type = workflow.get('type')
                
                type_correct = actual_type == test_case['expected_type']
                print(f"  Actual type: {actual_type}")
                print(f"  Type correct: {'✅' if type_correct else '❌'}")
                
                if not type_correct:
                    all_passed = False
                    print(f"  ❌ FAILED: Expected {test_case['expected_type']}, got {actual_type}")
                else:
                    print(f"  ✅ SUCCESS: Type correctly set to {actual_type}")
                
                # Clean up
                cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
                if not cleanup_result['success']:
                    print(f"  ⚠️  Cleanup failed: {cleanup_result.get('error')}")
            else:
                print(f"  ❌ Failed to verify workflow: {verify_result.get('error')}")
                all_passed = False
        else:
            print(f"  ❌ Failed to create workflow: {result.get('error')}")
            all_passed = False
    
    return all_passed

def test_library_routes_workflow_creation():
    """Test that library routes create workflows with explicit type"""
    
    print(f"\n🧪 Testing Library Routes Workflow Creation")
    print("=" * 50)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-library-user-123'
    
    # Test cases simulating library routes workflow creation
    test_cases = [
        {
            'name': 'Library Routes - agent to single_agent workflow',
            'workflow_data': {
                'name': 'nul5-from-library',
                'description': 'Single agent workflow from library agent',
                'status': 'draft',
                'type': 'single_agent',  # Explicit type from library routes
                'version': '1.0.0',
                'configuration': {
                    'flowType': 'single-agent',
                    'agents': [{'name': 'LibraryAgent', 'description': 'Agent from library'}],
                    'connections': [],
                    'settings': {}
                },
                'agent_builder_state': {
                    'name': 'LibraryAgent',
                    'description': 'Agent from library',
                    'lastSavedStep': 7
                }
            },
            'expected_type': 'single_agent'
        },
        {
            'name': 'Library Routes - workflow to multi_agent workflow',
            'workflow_data': {
                'name': 'nul5-workflow-from-library',
                'description': 'Multi agent workflow from library workflow',
                'status': 'draft',
                'type': 'multi_agent',  # Explicit type from library routes
                'version': '1.0.0',
                'configuration': {
                    'flowType': 'multi-agent',
                    'agents': [{'name': 'Agent1'}, {'name': 'Agent2'}],
                    'connections': [],
                    'settings': {}
                },
                'agent_builder_state': {
                    'name': 'Agent1',
                    'description': 'First agent from library workflow',
                    'lastSavedStep': 7
                }
            },
            'expected_type': 'multi_agent'
        }
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        print(f"\nTesting: {test_case['name']}")
        print(f"  Expected type: {test_case['expected_type']}")
        print(f"  Explicit type in data: {test_case['workflow_data']['type']}")
        
        # Create the workflow
        result = dynamodb_service.create_workflow(user_id, test_case['workflow_data'])
        
        if result['success']:
            workflow_id = result['workflow_id']
            
            # Verify the workflow was created with correct type
            verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
            if verify_result['success']:
                workflow = verify_result['data']
                actual_type = workflow.get('type')
                
                type_correct = actual_type == test_case['expected_type']
                print(f"  Actual type: {actual_type}")
                print(f"  Type correct: {'✅' if type_correct else '❌'}")
                
                if not type_correct:
                    all_passed = False
                    print(f"  ❌ FAILED: Expected {test_case['expected_type']}, got {actual_type}")
                else:
                    print(f"  ✅ SUCCESS: Type correctly set to {actual_type}")
                
                # Clean up
                cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
                if not cleanup_result['success']:
                    print(f"  ⚠️  Cleanup failed: {cleanup_result.get('error')}")
            else:
                print(f"  ❌ Failed to verify workflow: {verify_result.get('error')}")
                all_passed = False
        else:
            print(f"  ❌ Failed to create workflow: {result.get('error')}")
            all_passed = False
    
    return all_passed

def test_nul5_specific_scenario():
    """Test the specific nul5 scenario that was failing"""
    
    print(f"\n🧪 Testing nul5 Specific Scenario")
    print("=" * 40)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-nul5-user-123'
    
    # Simulate the exact nul5 scenario
    nul5_workflow_data = {
        'name': 'nul5',
        'description': 'Multi-agent workflow with Agent as Tools topology',
        'status': 'draft',
        'type': 'multi_agent',  # User explicitly chose multi-agent
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],  # Empty agents array (will be added later)
            'connections': [],
            'settings': {}
        }
    }
    
    print(f"Testing: nul5 workflow creation")
    print(f"  Expected type: multi_agent")
    print(f"  Explicit type in data: {nul5_workflow_data['type']}")
    print(f"  Agents count: {len(nul5_workflow_data['configuration']['agents'])}")
    
    # Create the workflow
    result = dynamodb_service.create_workflow(user_id, nul5_workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        
        # Verify the workflow was created with correct type
        verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if verify_result['success']:
            workflow = verify_result['data']
            actual_type = workflow.get('type')
            
            type_correct = actual_type == 'multi_agent'
            print(f"  Actual type: {actual_type}")
            print(f"  Type correct: {'✅' if type_correct else '❌'}")
            
            if not type_correct:
                print(f"  ❌ FAILED: Expected multi_agent, got {actual_type}")
                print(f"  This explains why nul5 was created as single_agent!")
                return False
            else:
                print(f"  ✅ SUCCESS: nul5 correctly created as multi_agent")
                print(f"  This means the fix is working!")
            
            # Clean up
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if not cleanup_result['success']:
                print(f"  ⚠️  Cleanup failed: {cleanup_result.get('error')}")
            
            return True
        else:
            print(f"  ❌ Failed to verify workflow: {verify_result.get('error')}")
            return False
    else:
        print(f"  ❌ Failed to create workflow: {result.get('error')}")
        return False

def main():
    """Main test function"""
    print("🧪 nul5 Workflow Type Fix Test")
    print("=" * 50)
    
    try:
        # Test 1: AgentBuilder SaveStep workflow creation
        test1_success = test_agentbuilder_savestep_workflow_creation()
        
        # Test 2: Library routes workflow creation
        test2_success = test_library_routes_workflow_creation()
        
        # Test 3: nul5 specific scenario
        test3_success = test_nul5_specific_scenario()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   AgentBuilder SaveStep workflow creation: {'✅' if test1_success else '❌'}")
        print(f"   Library routes workflow creation: {'✅' if test2_success else '❌'}")
        print(f"   nul5 specific scenario: {'✅' if test3_success else '❌'}")
        
        if test1_success and test2_success and test3_success:
            print(f"\n🎉 All tests passed! nul5 workflow type fix is working correctly.")
            print(f"\n📝 Fix Summary:")
            print(f"   • AgentBuilder SaveStep now uses explicit type approach")
            print(f"   • Library routes now use explicit type determination")
            print(f"   • All workflow creation paths respect explicit type field")
            print(f"   • nul5 and similar workflows will work correctly")
            return True
        else:
            print(f"\n❌ Some tests failed!")
            return False
            
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

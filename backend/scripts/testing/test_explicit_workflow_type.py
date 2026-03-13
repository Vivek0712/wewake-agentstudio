#!/usr/bin/env python3

"""
Test script to verify the new explicit workflow type approach.
This tests that workflows are created with explicit type and pattern choices.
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

def test_explicit_single_agent_workflow():
    """Test creating a single-agent workflow with explicit type"""
    
    print("🧪 Testing Explicit Single-Agent Workflow Creation")
    print("=" * 55)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-explicit-single-user-123'
    
    # Create single-agent workflow with explicit type
    workflow_data = {
        'name': 'Test Single Agent Workflow',
        'description': 'Testing explicit single-agent workflow creation',
        'status': 'draft',
        'type': 'single_agent',  # Explicit user choice
        'configuration': {
            'flowType': 'single-agent',  # Mapped from type
            'topology': None,  # No topology for single-agent
            'agents': [],  # Will be populated when agent is created
            'connections': [],
            'settings': {}
        }
    }
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Single-agent workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Verify the workflow was created with correct type
        verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if verify_result['success']:
            workflow = verify_result['data']
            workflow_type = workflow.get('type')
            flow_type = workflow.get('configuration', {}).get('flowType')
            topology = workflow.get('configuration', {}).get('topology')
            
            print(f"\n🔍 Verification Results:")
            print(f"   Workflow type: {workflow_type}")
            print(f"   Flow type: {flow_type}")
            print(f"   Topology: {topology}")
            
            # Check if type is correct
            type_correct = workflow_type == 'single_agent'
            flow_type_correct = flow_type == 'single-agent'
            topology_correct = topology is None
            
            print(f"\n✅ Type verification:")
            print(f"   Workflow type correct: {'✅' if type_correct else '❌'}")
            print(f"   Flow type correct: {'✅' if flow_type_correct else '❌'}")
            print(f"   Topology correct: {'✅' if topology_correct else '❌'}")
            
            # Clean up
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if cleanup_result['success']:
                print(f"   Cleanup: ✅")
            else:
                print(f"   Cleanup: ❌ {cleanup_result.get('error')}")
            
            return type_correct and flow_type_correct and topology_correct
        else:
            print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create single-agent workflow: {result.get('error')}")
        return False

def test_explicit_multi_agent_workflow():
    """Test creating a multi-agent workflow with explicit type and pattern"""
    
    print(f"\n🧪 Testing Explicit Multi-Agent Workflow Creation")
    print("=" * 55)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-explicit-multi-user-123'
    
    # Create multi-agent workflow with explicit type and pattern
    workflow_data = {
        'name': 'Test Multi-Agent Workflow',
        'description': 'Testing explicit multi-agent workflow creation',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit user choice
        'configuration': {
            'flowType': 'multi-agent',  # Mapped from type
            'topology': 'agent-as-tools',  # Explicit pattern choice
            'agents': [],  # Will be populated when agents are added
            'connections': [],
            'settings': {}
        }
    }
    
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Multi-agent workflow created successfully!")
        print(f"   Workflow ID: {workflow_id}")
        
        # Verify the workflow was created with correct type and pattern
        verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
        if verify_result['success']:
            workflow = verify_result['data']
            workflow_type = workflow.get('type')
            flow_type = workflow.get('configuration', {}).get('flowType')
            topology = workflow.get('configuration', {}).get('topology')
            
            print(f"\n🔍 Verification Results:")
            print(f"   Workflow type: {workflow_type}")
            print(f"   Flow type: {flow_type}")
            print(f"   Topology: {topology}")
            
            # Check if type and pattern are correct
            type_correct = workflow_type == 'multi_agent'
            flow_type_correct = flow_type == 'multi-agent'
            topology_correct = topology == 'agent-as-tools'
            
            print(f"\n✅ Type and Pattern verification:")
            print(f"   Workflow type correct: {'✅' if type_correct else '❌'}")
            print(f"   Flow type correct: {'✅' if flow_type_correct else '❌'}")
            print(f"   Topology correct: {'✅' if topology_correct else '❌'}")
            
            # Clean up
            cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if cleanup_result['success']:
                print(f"   Cleanup: ✅")
            else:
                print(f"   Cleanup: ❌ {cleanup_result.get('error')}")
            
            return type_correct and flow_type_correct and topology_correct
        else:
            print(f"❌ Failed to verify workflow: {verify_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create multi-agent workflow: {result.get('error')}")
        return False

def test_explicit_pattern_selection():
    """Test different pattern selections for multi-agent workflows"""
    
    print(f"\n🧪 Testing Explicit Pattern Selection")
    print("=" * 45)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-explicit-pattern-user-123'
    
    # Test different patterns
    patterns = [
        {'topology': 'agent-as-tools', 'name': 'Agent as Tools'},
        {'topology': 'swarm', 'name': 'Swarm'},
        {'topology': 'graph', 'name': 'Graph'},
        {'topology': 'workflow', 'name': 'Workflow'}
    ]
    
    all_passed = True
    
    for pattern in patterns:
        print(f"\nTesting {pattern['name']} pattern...")
        
        workflow_data = {
            'name': f"Test {pattern['name']} Workflow",
            'description': f'Testing {pattern["name"].lower()} pattern',
            'status': 'draft',
            'type': 'multi_agent',  # Explicit user choice
            'configuration': {
                'flowType': 'multi-agent',  # Mapped from type
                'topology': pattern['topology'],  # Explicit pattern choice
                'agents': [],
                'connections': [],
                'settings': {}
            }
        }
        
        result = dynamodb_service.create_workflow(user_id, workflow_data)
        
        if result['success']:
            workflow_id = result['workflow_id']
            
            # Verify the pattern
            verify_result = dynamodb_service.get_workflow(user_id, workflow_id)
            if verify_result['success']:
                workflow = verify_result['data']
                actual_topology = workflow.get('configuration', {}).get('topology')
                actual_type = workflow.get('type')
                
                pattern_correct = actual_topology == pattern['topology']
                type_correct = actual_type == 'multi_agent'
                
                print(f"   {pattern['name']}: {'✅' if pattern_correct and type_correct else '❌'}")
                
                if not (pattern_correct and type_correct):
                    all_passed = False
                
                # Clean up
                cleanup_result = dynamodb_service.delete_workflow(user_id, workflow_id)
                if not cleanup_result['success']:
                    print(f"   ⚠️  Cleanup failed: {cleanup_result.get('error')}")
            else:
                print(f"   ❌ Verification failed: {verify_result.get('error')}")
                all_passed = False
        else:
            print(f"   ❌ Creation failed: {result.get('error')}")
            all_passed = False
    
    return all_passed

def test_backend_type_respect():
    """Test that backend respects explicit type field"""
    
    print(f"\n🧪 Testing Backend Type Respect")
    print("=" * 40)
    
    dynamodb_service = DynamoDBService()
    
    # Test cases where explicit type should override computed type
    test_cases = [
        {
            'name': 'Explicit single_agent with empty agents',
            'data': {
                'type': 'single_agent',  # Explicit choice
                'configuration': {
                    'flowType': 'single-agent',
                    'agents': []  # Empty agents
                }
            },
            'expected_type': 'single_agent'
        },
        {
            'name': 'Explicit multi_agent with empty agents',
            'data': {
                'type': 'multi_agent',  # Explicit choice
                'configuration': {
                    'flowType': 'multi-agent',
                    'agents': []  # Empty agents
                }
            },
            'expected_type': 'multi_agent'
        },
        {
            'name': 'Explicit single_agent with multiple agents',
            'data': {
                'type': 'single_agent',  # Explicit choice
                'configuration': {
                    'flowType': 'single-agent',
                    'agents': [{'name': 'Agent1'}, {'name': 'Agent2'}]  # Multiple agents
                }
            },
            'expected_type': 'single_agent'  # Should respect explicit choice
        }
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        computed_type = dynamodb_service._compute_effective_type(test_case['data'])
        passed = computed_type == test_case['expected_type']
        
        print(f"   {test_case['name']}: {'✅' if passed else '❌'} (got: {computed_type}, expected: {test_case['expected_type']})")
        
        if not passed:
            all_passed = False
    
    return all_passed

def main():
    """Main test function"""
    print("🧪 Explicit Workflow Type and Pattern Test")
    print("=" * 60)
    
    try:
        # Test 1: Explicit single-agent workflow
        test1_success = test_explicit_single_agent_workflow()
        
        # Test 2: Explicit multi-agent workflow
        test2_success = test_explicit_multi_agent_workflow()
        
        # Test 3: Explicit pattern selection
        test3_success = test_explicit_pattern_selection()
        
        # Test 4: Backend type respect
        test4_success = test_backend_type_respect()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   Explicit single-agent workflow: {'✅' if test1_success else '❌'}")
        print(f"   Explicit multi-agent workflow: {'✅' if test2_success else '❌'}")
        print(f"   Explicit pattern selection: {'✅' if test3_success else '❌'}")
        print(f"   Backend type respect: {'✅' if test4_success else '❌'}")
        
        if test1_success and test2_success and test3_success and test4_success:
            print(f"\n🎉 All tests passed! Explicit workflow type and pattern approach is working correctly.")
            print(f"\n📝 Implementation Summary:")
            print(f"   • Frontend now uses explicit 'workflowType' field ('single_agent' or 'multi_agent')")
            print(f"   • User choices are directly mapped to workflow configuration")
            print(f"   • No more computed type determination - explicit user choices are respected")
            print(f"   • Pattern selection (topology) is explicitly set during workflow creation")
            print(f"   • Backend respects explicit type field over computed type")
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

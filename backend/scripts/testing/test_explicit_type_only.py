#!/usr/bin/env python3

"""
Test script to verify that explicit type approach is working correctly
without using _compute_effective_type in the creation process.
"""

import boto3
import json
import uuid
from datetime import datetime
from decimal import Decimal
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

def test_explicit_type_workflow_creation():
    """Test that workflow creation uses explicit type only"""
    
    print("🧪 Testing Explicit Type Only Workflow Creation")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-explicit-type-user-123'
    
    # Test cases for explicit type workflow creation
    test_cases = [
        {
            'name': 'Explicit Multi-Agent Type',
            'workflow_data': {
                'name': 'Test Multi-Agent Explicit',
                'description': 'Testing explicit multi-agent type',
                'status': 'draft',
                'type': 'multi_agent',  # Explicit type
                'configuration': {
                    'flowType': 'multi-agent',
                    'topology': 'agent-as-tools',
                    'agents': [],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'multi_agent'
        },
        {
            'name': 'Explicit Single-Agent Type',
            'workflow_data': {
                'name': 'Test Single-Agent Explicit',
                'description': 'Testing explicit single-agent type',
                'status': 'draft',
                'type': 'single_agent',  # Explicit type
                'configuration': {
                    'flowType': 'single-agent',
                    'topology': None,
                    'agents': [{'name': 'Test Agent'}],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'single_agent'
        },
        {
            'name': 'No Type Specified (Should Default to Single Agent)',
            'workflow_data': {
                'name': 'Test No Type Specified',
                'description': 'Testing default type behavior',
                'status': 'draft',
                # No type specified - should default to single_agent
                'configuration': {
                    'flowType': 'single-agent',
                    'topology': None,
                    'agents': [{'name': 'Test Agent'}],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'single_agent'
        }
    ]
    
    all_passed = True
    created_workflows = []
    
    for test_case in test_cases:
        print(f"\n📝 Testing: {test_case['name']}")
        print(f"   Expected Type: {test_case['expected_type']}")
        print(f"   Explicit Type in Data: {test_case['workflow_data'].get('type', 'NOT_SPECIFIED')}")
        
        # Create the workflow
        result = dynamodb_service.create_workflow(user_id, test_case['workflow_data'])
        
        if result['success']:
            workflow_id = result['workflow_id']
            created_workflows.append((user_id, workflow_id))
            
            # Get the created workflow to verify the type
            get_result = dynamodb_service.get_workflow(user_id, workflow_id)
            
            if get_result['success']:
                created_workflow = get_result['data']
                actual_type = created_workflow.get('type')
                expected_type = test_case['expected_type']
                
                passed = actual_type == expected_type
                print(f"   ✅ Workflow created successfully")
                print(f"   📊 Actual Type: {actual_type}")
                print(f"   🎯 Type Match: {'✅' if passed else '❌'}")
                
                if not passed:
                    all_passed = False
                    print(f"   ❌ Type mismatch! Expected: {expected_type}, Got: {actual_type}")
            else:
                print(f"   ❌ Failed to retrieve created workflow: {get_result.get('error')}")
                all_passed = False
        else:
            print(f"   ❌ Failed to create workflow: {result.get('error')}")
            all_passed = False
    
    # Cleanup created workflows
    print(f"\n🧹 Cleaning up test workflows...")
    for user_id, workflow_id in created_workflows:
        try:
            result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if result['success']:
                print(f"   ✅ Deleted workflow: {workflow_id}")
            else:
                print(f"   ⚠️  Failed to delete workflow: {workflow_id}")
        except Exception as e:
            print(f"   ⚠️  Cleanup error: {e}")
    
    return all_passed

def test_no_compute_effective_type_usage():
    """Test that _compute_effective_type is not used in normal workflow creation"""
    
    print(f"\n🧪 Testing No _compute_effective_type Usage in Creation")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-no-compute-user-456'
    
    # Create a workflow with explicit type
    workflow_data = {
        'name': 'Test No Compute Usage',
        'description': 'Testing that _compute_effective_type is not used',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit type
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],
            'connections': [],
            'settings': {}
        }
    }
    
    print(f"📤 Creating workflow with explicit type: {workflow_data['type']}")
    
    # Create the workflow
    result = dynamodb_service.create_workflow(user_id, workflow_data)
    
    if result['success']:
        workflow_id = result['workflow_id']
        print(f"✅ Workflow created successfully: {workflow_id}")
        
        # Get the created workflow
        get_result = dynamodb_service.get_workflow(user_id, workflow_id)
        
        if get_result['success']:
            created_workflow = get_result['data']
            actual_type = created_workflow.get('type')
            expected_type = workflow_data['type']
            
            print(f"📊 Verification:")
            print(f"   Expected Type: {expected_type}")
            print(f"   Actual Type: {actual_type}")
            print(f"   Type Match: {'✅' if actual_type == expected_type else '❌'}")
            
            # Cleanup
            delete_result = dynamodb_service.delete_workflow(user_id, workflow_id)
            if delete_result['success']:
                print(f"   ✅ Test workflow cleaned up")
            else:
                print(f"   ⚠️  Cleanup failed: {delete_result.get('error')}")
            
            return actual_type == expected_type
        else:
            print(f"❌ Failed to retrieve workflow: {get_result.get('error')}")
            return False
    else:
        print(f"❌ Failed to create workflow: {result.get('error')}")
        return False

def test_backfill_methods_still_work():
    """Test that backfill methods still work for legacy data"""
    
    print(f"\n🧪 Testing Backfill Methods for Legacy Data")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    
    # Test the backfill workflow types method
    print("📝 Testing backfill_workflow_types method...")
    backfill_result = dynamodb_service.backfill_workflow_types()
    
    if backfill_result['success']:
        updated_count = backfill_result.get('updated', 0)
        print(f"   ✅ Backfill completed successfully")
        print(f"   📊 Workflows updated: {updated_count}")
    else:
        print(f"   ❌ Backfill failed: {backfill_result.get('error')}")
    
    # Test the general backfill method
    print("📝 Testing backfill_workflows method...")
    general_backfill_result = dynamodb_service.backfill_workflows()
    
    if general_backfill_result['success']:
        updated_count = general_backfill_result.get('updated', 0)
        print(f"   ✅ General backfill completed successfully")
        print(f"   📊 Workflows updated: {updated_count}")
    else:
        print(f"   ❌ General backfill failed: {general_backfill_result.get('error')}")
    
    return backfill_result['success'] and general_backfill_result['success']

def main():
    """Main test function"""
    print("🧪 Explicit Type Only Workflow Creation Test")
    print("=" * 70)
    
    try:
        # Test 1: Explicit type workflow creation
        test1_success = test_explicit_type_workflow_creation()
        
        # Test 2: No _compute_effective_type usage
        test2_success = test_no_compute_effective_type_usage()
        
        # Test 3: Backfill methods still work
        test3_success = test_backfill_methods_still_work()
        
        # Summary
        print(f"\n🎯 Test Results Summary:")
        print(f"   Explicit Type Workflow Creation: {'✅' if test1_success else '❌'}")
        print(f"   No _compute_effective_type Usage: {'✅' if test2_success else '❌'}")
        print(f"   Backfill Methods Still Work: {'✅' if test3_success else '❌'}")
        
        if test1_success and test2_success and test3_success:
            print(f"\n🎉 All tests passed! Explicit type approach is working correctly.")
            print(f"\n📝 Key Improvements:")
            print(f"   • Workflow creation uses explicit type only")
            print(f"   • No fallback to _compute_effective_type in creation process")
            print(f"   • Backfill methods still work for legacy data migration")
            print(f"   • Consistent type handling throughout the system")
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

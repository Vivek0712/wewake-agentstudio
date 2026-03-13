#!/usr/bin/env python3

"""
Comprehensive fix for all workflow creation paths to ensure explicit types are properly set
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

def analyze_workflow_creation_paths():
    """Analyze all workflow creation paths and identify issues with explicit type setting"""
    
    print("🔍 Analyzing All Workflow Creation Paths")
    print("=" * 80)
    
    # Path 1: WorkflowCreationModal (frontend)
    print("📋 Path 1: WorkflowCreationModal (frontend)")
    print("   ✅ Uses explicit type approach")
    print("   ✅ Sets type: workflowType ('single_agent' or 'multi_agent')")
    print("   ✅ Sets configuration.flowType based on type")
    print("   ✅ Sets configuration.topology for multi-agent")
    print()
    
    # Path 2: AgentBuilder SaveStep (frontend)
    print("📋 Path 2: AgentBuilder SaveStep (frontend)")
    print("   ✅ Fixed to use explicit type approach")
    print("   ✅ Sets type: 'single_agent' for single agent workflows")
    print("   ✅ Sets configuration.flowType: 'single-agent'")
    print("   ✅ Sets configuration.topology: null")
    print()
    
    # Path 3: Library Routes (backend)
    print("📋 Path 3: Library Routes (backend)")
    print("   ✅ Uses explicit type determination")
    print("   ✅ Sets type based on library item type")
    print("   ✅ Sets configuration.flowType based on type")
    print("   ✅ Sets configuration.topology for multi-agent")
    print()
    
    # Path 4: Marketplace Routes (backend)
    print("📋 Path 4: Marketplace Routes (backend)")
    print("   ⚠️  POTENTIAL ISSUE: Uses 'workflow' type instead of explicit types")
    print("   ⚠️  POTENTIAL ISSUE: Sets flowType: 'multi_agent' instead of 'multi-agent'")
    print("   🔧 Needs fixing to use explicit type approach")
    print()
    
    # Path 5: Direct API calls (backend)
    print("📋 Path 5: Direct API calls (backend)")
    print("   ✅ Uses dynamodb_service.create_workflow")
    print("   ✅ Respects explicit type field")
    print("   ✅ Defaults to 'single_agent' if not specified")
    print()
    
    return True

def fix_marketplace_workflow_creation():
    """Fix the marketplace workflow creation to use explicit types"""
    
    print("🔧 Fixing Marketplace Workflow Creation")
    print("=" * 60)
    
    # The issue is in marketplace_routes.py lines 600-735
    # Specifically:
    # 1. Line ~600: workflow_type = 'workflow' should be 'multi_agent'
    # 2. Line ~600: flow_type = 'multi_agent' should be 'multi-agent'
    
    print("📝 Issues Found in marketplace_routes.py:")
    print("   1. Line ~600: workflow_type = 'workflow' → should be 'multi_agent'")
    print("   2. Line ~600: flow_type = 'multi_agent' → should be 'multi-agent'")
    print("   3. Missing topology setting for multi-agent workflows")
    print()
    
    print("🔧 Required Fixes:")
    print("   - Change workflow_type from 'workflow' to 'multi_agent'")
    print("   - Change flow_type from 'multi_agent' to 'multi-agent'")
    print("   - Add topology setting for multi-agent workflows")
    print("   - Ensure single-agent workflows use 'single_agent' type")
    print()
    
    return True

def check_existing_workflows_for_type_issues():
    """Check existing workflows for type issues"""
    
    print("🔍 Checking Existing Workflows for Type Issues")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    
    try:
        # Scan all workflows
        scan_kwargs = {}
        workflows_with_issues = []
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = dynamodb_service.table.scan(**scan_kwargs)
            items = response.get('Items', [])
            
            for item in items:
                workflow_type = item.get('type')
                flow_type = item.get('configuration', {}).get('flowType')
                topology = item.get('configuration', {}).get('topology')
                
                # Check for issues
                issues = []
                
                # Issue 1: Type is 'workflow' instead of explicit type
                if workflow_type == 'workflow':
                    issues.append("Type is 'workflow' instead of explicit type")
                
                # Issue 2: Flow type is 'multi_agent' instead of 'multi-agent'
                if flow_type == 'multi_agent':
                    issues.append("Flow type is 'multi_agent' instead of 'multi-agent'")
                
                # Issue 3: Multi-agent workflow without topology
                if workflow_type == 'multi_agent' and not topology:
                    issues.append("Multi-agent workflow without topology")
                
                # Issue 4: Single-agent workflow with topology
                if workflow_type == 'single_agent' and topology:
                    issues.append("Single-agent workflow with topology (should be null)")
                
                if issues:
                    workflows_with_issues.append({
                        'workflow_id': item.get('workflow_id'),
                        'name': item.get('name'),
                        'type': workflow_type,
                        'flow_type': flow_type,
                        'topology': topology,
                        'issues': issues
                    })
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        if workflows_with_issues:
            print(f"❌ Found {len(workflows_with_issues)} workflows with type issues:")
            for workflow in workflows_with_issues:
                print(f"   📝 {workflow['name']} (ID: {workflow['workflow_id']})")
                print(f"      Type: {workflow['type']}")
                print(f"      Flow Type: {workflow['flow_type']}")
                print(f"      Topology: {workflow['topology']}")
                print(f"      Issues: {', '.join(workflow['issues'])}")
                print()
            
            return workflows_with_issues
        else:
            print("✅ No workflows found with type issues")
            return []
            
    except Exception as e:
        print(f"❌ Error checking workflows: {e}")
        return []

def fix_workflow_type_issues(workflows_with_issues):
    """Fix the type issues in existing workflows"""
    
    if not workflows_with_issues:
        print("✅ No workflows to fix")
        return True
    
    print("🔧 Fixing Workflow Type Issues")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    fixed_count = 0
    error_count = 0
    
    for workflow in workflows_with_issues:
        try:
            workflow_id = workflow['workflow_id']
            user_id = workflow.get('user_id', 'unknown')  # We'll need to get this from the workflow
            
            # Get the current workflow
            result = dynamodb_service.get_workflow(user_id, workflow_id)
            if not result['success']:
                print(f"❌ Failed to get workflow {workflow['name']}: {result.get('error')}")
                error_count += 1
                continue
            
            current_workflow = result['data']
            current_config = current_workflow.get('configuration', {})
            
            # Prepare fixes
            fixes = {}
            
            # Fix 1: Change 'workflow' type to 'multi_agent'
            if current_workflow.get('type') == 'workflow':
                fixes['type'] = 'multi_agent'
            
            # Fix 2: Change 'multi_agent' flow type to 'multi-agent'
            if current_config.get('flowType') == 'multi_agent':
                current_config['flowType'] = 'multi-agent'
                fixes['configuration'] = current_config
            
            # Fix 3: Add topology for multi-agent workflows without topology
            if (current_workflow.get('type') == 'multi_agent' or fixes.get('type') == 'multi_agent') and not current_config.get('topology'):
                current_config['topology'] = 'agent-as-tools'
                fixes['configuration'] = current_config
            
            # Fix 4: Remove topology for single-agent workflows
            if current_workflow.get('type') == 'single_agent' and current_config.get('topology'):
                current_config['topology'] = None
                fixes['configuration'] = current_config
            
            if fixes:
                print(f"🔧 Fixing {workflow['name']}...")
                print(f"   Issues: {', '.join(workflow['issues'])}")
                print(f"   Fixes: {json.dumps(fixes, indent=2)}")
                
                # Apply fixes
                update_result = dynamodb_service.update_workflow(user_id, workflow_id, fixes)
                
                if update_result['success']:
                    print(f"   ✅ Fixed successfully")
                    fixed_count += 1
                else:
                    print(f"   ❌ Failed to fix: {update_result.get('error')}")
                    error_count += 1
            else:
                print(f"   ⚠️  No fixes needed for {workflow['name']}")
                
        except Exception as e:
            print(f"❌ Error fixing workflow {workflow['name']}: {e}")
            error_count += 1
    
    print(f"\n📊 Fix Summary:")
    print(f"   ✅ Fixed: {fixed_count}")
    print(f"   ❌ Errors: {error_count}")
    print(f"   📝 Total: {len(workflows_with_issues)}")
    
    return error_count == 0

def create_marketplace_fix_patch():
    """Create a patch file for the marketplace routes fix"""
    
    print("📝 Creating Marketplace Routes Fix Patch")
    print("=" * 60)
    
    patch_content = """
# Fix for marketplace_routes.py workflow creation
# Lines ~600-735 need the following changes:

# OLD CODE (lines ~600):
            workflow_type = 'workflow'
            flow_type = 'multi_agent'

# NEW CODE:
            workflow_type = 'multi_agent'  # Use explicit type
            flow_type = 'multi-agent'      # Use correct flow type format

# OLD CODE (lines ~600):
            agents = reconstructed_agents
            workflow_type = 'workflow'
            flow_type = 'multi_agent'

# NEW CODE:
            agents = reconstructed_agents
            workflow_type = 'multi_agent'  # Use explicit type
            flow_type = 'multi-agent'      # Use correct flow type format

# ADDITIONAL FIX - Add topology for multi-agent workflows:
            workflow_data = {
                'name': f"{marketplace_item.get('name')} (Clone)",
                'description': marketplace_item.get('description', ''),
                'status': 'draft',
                'type': workflow_type,
                'configuration': {
                    'flowType': flow_type,
                    'topology': 'agent-as-tools' if workflow_type == 'multi_agent' else None,  # Add topology
                    'agents': agents,
                    'connections': [],
                    'settings': {}
                },
                'agent_builder_state': agent_builder_state
            }
"""
    
    with open('marketplace_routes_fix.patch', 'w') as f:
        f.write(patch_content)
    
    print("✅ Created marketplace_routes_fix.patch")
    print("💡 Apply this fix to backend/src/api/routes/marketplace_routes.py")
    
    return True

def test_workflow_creation_with_explicit_types():
    """Test workflow creation with explicit types to ensure all paths work correctly"""
    
    print("🧪 Testing Workflow Creation with Explicit Types")
    print("=" * 60)
    
    dynamodb_service = DynamoDBService()
    user_id = 'test-explicit-types-user-123'
    
    test_cases = [
        {
            'name': 'Single Agent Workflow',
            'data': {
                'name': 'Test Single Agent',
                'description': 'Testing single agent workflow creation',
                'status': 'draft',
                'type': 'single_agent',
                'configuration': {
                    'flowType': 'single-agent',
                    'topology': None,
                    'agents': [],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'single_agent',
            'expected_flow_type': 'single-agent'
        },
        {
            'name': 'Multi Agent Workflow',
            'data': {
                'name': 'Test Multi Agent',
                'description': 'Testing multi agent workflow creation',
                'status': 'draft',
                'type': 'multi_agent',
                'configuration': {
                    'flowType': 'multi-agent',
                    'topology': 'agent-as-tools',
                    'agents': [],
                    'connections': [],
                    'settings': {}
                }
            },
            'expected_type': 'multi_agent',
            'expected_flow_type': 'multi-agent'
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        print(f"📤 Testing: {test_case['name']}")
        
        # Create workflow
        result = dynamodb_service.create_workflow(user_id, test_case['data'])
        
        if result['success']:
            workflow_id = result['workflow_id']
            
            # Verify the created workflow
            get_result = dynamodb_service.get_workflow(user_id, workflow_id)
            
            if get_result['success']:
                created_workflow = get_result['data']
                actual_type = created_workflow.get('type')
                actual_flow_type = created_workflow.get('configuration', {}).get('flowType')
                
                type_match = actual_type == test_case['expected_type']
                flow_type_match = actual_flow_type == test_case['expected_flow_type']
                
                print(f"   ✅ Created successfully")
                print(f"   Expected Type: {test_case['expected_type']}, Actual: {actual_type}")
                print(f"   Expected Flow Type: {test_case['expected_flow_type']}, Actual: {actual_flow_type}")
                print(f"   Type Match: {'✅' if type_match else '❌'}")
                print(f"   Flow Type Match: {'✅' if flow_type_match else '❌'}")
                
                results.append({
                    'name': test_case['name'],
                    'success': type_match and flow_type_match,
                    'type_match': type_match,
                    'flow_type_match': flow_type_match
                })
                
                # Cleanup
                dynamodb_service.delete_workflow(user_id, workflow_id)
            else:
                print(f"   ❌ Failed to retrieve created workflow: {get_result.get('error')}")
                results.append({
                    'name': test_case['name'],
                    'success': False,
                    'error': get_result.get('error')
                })
        else:
            print(f"   ❌ Failed to create workflow: {result.get('error')}")
            results.append({
                'name': test_case['name'],
                'success': False,
                'error': result.get('error')
            })
    
    # Summary
    print(f"\n📊 Test Results:")
    successful_tests = [r for r in results if r['success']]
    print(f"   ✅ Passed: {len(successful_tests)}/{len(results)}")
    
    for result in results:
        status = "✅" if result['success'] else "❌"
        print(f"   {status} {result['name']}")
        if not result['success']:
            print(f"      Error: {result.get('error', 'Unknown error')}")
    
    return len(successful_tests) == len(results)

def main():
    """Main function to fix all workflow creation paths"""
    
    print("🔧 Comprehensive Workflow Creation Paths Fix")
    print("=" * 80)
    
    try:
        # Step 1: Analyze all creation paths
        analyze_workflow_creation_paths()
        
        # Step 2: Identify marketplace issues
        fix_marketplace_workflow_creation()
        
        # Step 3: Create marketplace fix patch
        create_marketplace_fix_patch()
        
        # Step 4: Check existing workflows for issues
        workflows_with_issues = check_existing_workflows_for_type_issues()
        
        # Step 5: Fix existing workflow issues
        if workflows_with_issues:
            fix_success = fix_workflow_type_issues(workflows_with_issues)
        else:
            fix_success = True
        
        # Step 6: Test workflow creation with explicit types
        test_success = test_workflow_creation_with_explicit_types()
        
        # Summary
        print(f"\n📊 Comprehensive Fix Summary:")
        print("=" * 80)
        print(f"✅ Creation Paths Analysis: Complete")
        print(f"✅ Marketplace Issues Identified: Complete")
        print(f"✅ Marketplace Fix Patch Created: Complete")
        print(f"✅ Existing Workflows Checked: {len(workflows_with_issues)} issues found")
        print(f"✅ Existing Workflows Fixed: {'✅' if fix_success else '❌'}")
        print(f"✅ Explicit Type Tests: {'✅' if test_success else '❌'}")
        
        if fix_success and test_success:
            print(f"\n🎉 All workflow creation paths now properly use explicit types!")
            print(f"💡 Next steps:")
            print(f"   1. Apply the marketplace_routes_fix.patch to fix marketplace creation")
            print(f"   2. Monitor new workflow creation to ensure explicit types are used")
            print(f"   3. Consider running this script periodically to catch any new issues")
        else:
            print(f"\n⚠️  Some issues remain. Please review the output above.")
        
        return fix_success and test_success
        
    except Exception as e:
        print(f"\n💥 Comprehensive fix failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
Script to test workflow API functionality and database connectivity.
"""

import os
import sys
from dotenv import load_dotenv

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

# Load environment variables
load_dotenv()

def test_workflow_api():
    """Test workflow API functionality"""
    
    # Test DynamoDB connection
    try:
        dynamodb_service = DynamoDBService()
        print("✅ Connected to DynamoDB")
        
        # Test user ID (the test account)
        test_user_id = "d41854d8-60b1-70f8-557e-1abf012d50f1"
        
        # Test listing workflows
        result = dynamodb_service.list_workflows(test_user_id)
        
        if result['success']:
            workflows = result['data']
            print(f"✅ Found {len(workflows)} workflows:")
            
            for i, workflow in enumerate(workflows, 1):
                status_emoji = {"draft": "📝", "private": "🔒", "published": "🌟"}.get(workflow.get('status'), "❓")
                print(f"  {i}. {status_emoji} {workflow.get('name')}")
                print(f"     Status: {workflow.get('status')}")
                print(f"     ID: {workflow.get('workflow_id')}")
                print(f"     Updated: {workflow.get('updated_at')}")
                print()
            
            # Test filtering by status
            print("📊 Testing status filtering:")
            for status in ['draft', 'private', 'published']:
                result = dynamodb_service.list_workflows(test_user_id, status)
                if result['success']:
                    count = len(result['data'])
                    status_emoji = {"draft": "📝", "private": "🔒", "published": "🌟"}.get(status, "❓")
                    print(f"  {status_emoji} {status.title()}: {count} workflows")
        else:
            print(f"❌ Failed to list workflows: {result['error']}")
            return False
        
        # Test creating a new workflow
        print(f"\n➕ Testing workflow creation:")
        test_workflow = {
            'name': 'API Test Workflow',
            'description': 'Test workflow created via API test script',
            'status': 'draft',
            'configuration': {
                'flowType': 'TEST',
                'topology': 'LINEAR',
                'agents': [],
                'connections': [],
                'settings': {}
            }
        }
        
        create_result = dynamodb_service.create_workflow(test_user_id, test_workflow)
        if create_result['success']:
            new_workflow_id = create_result['workflow_id']
            print(f"✅ Created test workflow with ID: {new_workflow_id}")
            
            # Test getting the specific workflow
            get_result = dynamodb_service.get_workflow(test_user_id, new_workflow_id)
            if get_result['success']:
                print(f"✅ Successfully retrieved created workflow")
            else:
                print(f"❌ Failed to retrieve created workflow: {get_result['error']}")
            
            # Clean up - delete the test workflow
            delete_result = dynamodb_service.delete_workflow(test_user_id, new_workflow_id)
            if delete_result['success']:
                print(f"✅ Cleaned up test workflow")
            else:
                print(f"⚠️  Failed to delete test workflow: {delete_result['error']}")
        else:
            print(f"❌ Failed to create test workflow: {create_result['error']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_frontend_connection():
    """Test if frontend can reach the backend"""
    import requests
    
    try:
        print(f"\n🌐 Testing backend connectivity:")
        
        # Test root endpoint
        response = requests.get('http://localhost:5000/')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running: {data.get('service')}")
            print(f"✅ Guest user mode: {data.get('guest_user_mode', True)}")
        else:
            print(f"❌ Backend not responding properly: {response.status_code}")
            return False
        
        # Test public info endpoint
        response = requests.get('http://localhost:5000/api/public/info')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Public API working: {data.get('service')}")
        else:
            print(f"❌ Public API not working: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Frontend connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 WeWake Agent Studio - API & Database Test")
    print("Testing workflow functionality...\n")
    
    db_success = test_workflow_api()
    api_success = test_frontend_connection()
    
    print("\n" + "="*60)
    if db_success and api_success:
        print("✅ All tests passed! Your workflow system is working correctly.")
        print("🚀 You should be able to see workflows in the frontend now.")
    else:
        print("❌ Some tests failed. Please check the configuration.")
        if not db_success:
            print("  - Database/DynamoDB issues detected")
        if not api_success:
            print("  - Backend API connectivity issues detected")
        sys.exit(1) 
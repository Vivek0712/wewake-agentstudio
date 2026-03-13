#!/usr/bin/env python3
"""
Marketplace Test Script
Tests all marketplace functionality including publishing, listing, searching, and forking.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000/api"
TEST_USER_ID = "test-user-123"

def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_result(test_name, success, response=None, error=None):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {test_name}")
    if response:
        print(f"   Response: {json.dumps(response, indent=2)}")
    if error:
        print(f"   Error: {error}")

def test_marketplace_stats():
    """Test marketplace statistics endpoint"""
    print_section("Testing Marketplace Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/marketplace/stats")
        success = response.status_code == 200
        data = response.json() if success else None
        
        print_result("Get Marketplace Stats", success, data, 
                    f"Status: {response.status_code}" if not success else None)
        
        if success and data.get('success'):
            stats = data.get('stats', {})
            print(f"   📊 Stats: {stats.get('total_items', 0)} total items")
            print(f"   🤖 Agents: {stats.get('agents_count', 0)}")
            print(f"   🔧 Tools: {stats.get('tools_count', 0)}")
            print(f"   🔄 Flows: {stats.get('flows_count', 0)}")
        
        return success
    except Exception as e:
        print_result("Get Marketplace Stats", False, error=str(e))
        return False

def test_marketplace_categories():
    """Test marketplace categories endpoint"""
    print_section("Testing Marketplace Categories")
    
    try:
        response = requests.get(f"{BASE_URL}/marketplace/categories")
        success = response.status_code == 200
        data = response.json() if success else None
        
        print_result("Get Marketplace Categories", success, data,
                    f"Status: {response.status_code}" if not success else None)
        
        if success and data.get('success'):
            categories = data.get('categories', [])
            print(f"   📂 Categories: {len(categories)} available")
            print(f"   Sample: {categories[:5]}")
        
        return success
    except Exception as e:
        print_result("Get Marketplace Categories", False, error=str(e))
        return False

def test_list_marketplace_items():
    """Test listing marketplace items"""
    print_section("Testing List Marketplace Items")
    
    try:
        # Test without filters
        response = requests.get(f"{BASE_URL}/marketplace/items")
        success = response.status_code == 200
        data = response.json() if success else None
        
        print_result("List All Items", success, data,
                    f"Status: {response.status_code}" if not success else None)
        
        if success and data.get('success'):
            items = data.get('items', [])
            print(f"   📦 Found {len(items)} items")
            
            # Test with type filter
            response = requests.get(f"{BASE_URL}/marketplace/items?type=agent")
            success2 = response.status_code == 200
            data2 = response.json() if success2 else None
            
            print_result("List Agents Only", success2, data2,
                        f"Status: {response.status_code}" if not success2 else None)
            
            if success2 and data2.get('success'):
                agents = data2.get('items', [])
                print(f"   🤖 Found {len(agents)} agents")
        
        return success
    except Exception as e:
        print_result("List Marketplace Items", False, error=str(e))
        return False

def test_publish_to_marketplace():
    """Test publishing items to marketplace"""
    print_section("Testing Publish to Marketplace")
    
    # Test data for different item types
    test_items = [
        {
            "name": "Test Agent",
            "description": "A test agent for marketplace testing",
            "type": "agent",
            "content": {
                "name": "Test Agent",
                "description": "A test agent",
                "modelProvider": "bedrock",
                "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                "temperature": 0.7,
                "selectedTools": ["file_read", "file_write"],
                "systemPrompt": "You are a helpful test agent."
            },
            "tags": ["test", "agent", "demo"],
            "category": "general",
            "visibility": "public",
            "license": "MIT",
            "documentation": "This is a test agent for marketplace functionality testing.",
            "compatibility": ["strands>=0.1.0"],
            "requirements": ["strands>=0.1.0", "boto3>=1.26.0"]
        },
        {
            "name": "Test Tool",
            "description": "A test tool for marketplace testing",
            "type": "tool",
            "content": {
                "name": "test_tool",
                "description": "A test tool",
                "code": "def test_tool(): return 'Hello from test tool'",
                "parameters": []
            },
            "tags": ["test", "tool", "demo"],
            "category": "development",
            "visibility": "public",
            "license": "MIT"
        },
        {
            "name": "Test Flow",
            "description": "A test workflow for marketplace testing",
            "type": "flow",
            "content": {
                "name": "Test Flow",
                "description": "A test workflow",
                "agents": ["agent1", "agent2"],
                "steps": [
                    {"step": 1, "agent": "agent1", "action": "process"},
                    {"step": 2, "agent": "agent2", "action": "validate"}
                ]
            },
            "tags": ["test", "flow", "workflow"],
            "category": "automation",
            "visibility": "public",
            "license": "MIT"
        }
    ]
    
    published_items = []
    
    for i, item in enumerate(test_items):
        try:
            print(f"\n   Publishing {item['type']}: {item['name']}")
            
            # Note: In a real test, you'd need authentication
            # For now, we'll simulate the request structure
            response = requests.post(
                f"{BASE_URL}/marketplace/publish",
                json=item,
                headers={"Content-Type": "application/json"}
            )
            
            success = response.status_code in [200, 201]
            data = response.json() if success else None
            
            print_result(f"Publish {item['type']}", success, data,
                        f"Status: {response.status_code}" if not success else None)
            
            if success and data.get('success'):
                published_items.append({
                    'item_id': data.get('item_id'),
                    'type': item['type'],
                    'name': item['name']
                })
                print(f"   ✅ Published successfully")
            
        except Exception as e:
            print_result(f"Publish {item['type']}", False, error=str(e))
    
    return len(published_items) > 0, published_items

def test_search_marketplace():
    """Test marketplace search functionality"""
    print_section("Testing Marketplace Search")
    
    try:
        # Test search for "test"
        response = requests.get(f"{BASE_URL}/marketplace/search?q=test")
        success = response.status_code == 200
        data = response.json() if success else None
        
        print_result("Search for 'test'", success, data,
                    f"Status: {response.status_code}" if not success else None)
        
        if success and data.get('success'):
            items = data.get('items', [])
            print(f"   🔍 Found {len(items)} items matching 'test'")
            
            # Test search with type filter
            response = requests.get(f"{BASE_URL}/marketplace/search?q=test&type=agent")
            success2 = response.status_code == 200
            data2 = response.json() if success2 else None
            
            print_result("Search 'test' agents only", success2, data2,
                        f"Status: {response.status_code}" if not success2 else None)
            
            if success2 and data2.get('success'):
                agents = data2.get('items', [])
                print(f"   🤖 Found {len(agents)} agents matching 'test'")
        
        return success
    except Exception as e:
        print_result("Search Marketplace", False, error=str(e))
        return False

def test_get_marketplace_item():
    """Test getting a specific marketplace item"""
    print_section("Testing Get Marketplace Item")
    
    try:
        # First, try to get a list of items to find an ID
        response = requests.get(f"{BASE_URL}/marketplace/items")
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                item_id = items[0].get('item_id')
                
                # Test getting the specific item
                response = requests.get(f"{BASE_URL}/marketplace/items/{item_id}")
                success = response.status_code == 200
                data = response.json() if success else None
                
                print_result(f"Get Item {item_id}", success, data,
                            f"Status: {response.status_code}" if not success else None)
                
                if success and data.get('success'):
                    item = data.get('item', {})
                    print(f"   📦 Item: {item.get('name')} ({item.get('type')})")
                    print(f"   👤 Author: {item.get('metadata', {}).get('author', 'Unknown')}")
                    print(f"   📅 Created: {item.get('created_at')}")
                
                return success
            else:
                print_result("Get Marketplace Item", False, error="No items available to test")
                return False
        else:
            print_result("Get Marketplace Item", False, error="Could not list items")
            return False
            
    except Exception as e:
        print_result("Get Marketplace Item", False, error=str(e))
        return False

def test_fork_marketplace_item():
    """Test forking a marketplace item"""
    print_section("Testing Fork Marketplace Item")
    
    try:
        # First, try to get a list of items to find an ID
        response = requests.get(f"{BASE_URL}/marketplace/items")
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                item_id = items[0].get('item_id')
                item_name = items[0].get('name')
                
                # Test forking the item
                fork_data = {"new_name": f"{item_name} (Forked Test)"}
                response = requests.post(
                    f"{BASE_URL}/marketplace/items/{item_id}/fork",
                    json=fork_data,
                    headers={"Content-Type": "application/json"}
                )
                
                success = response.status_code in [200, 201]
                data = response.json() if success else None
                
                print_result(f"Fork Item {item_id}", success, data,
                            f"Status: {response.status_code}" if not success else None)
                
                if success and data.get('success'):
                    print(f"   🔄 Forked to: {data.get('item_id')}")
                    print(f"   📝 New name: {fork_data['new_name']}")
                
                return success
            else:
                print_result("Fork Marketplace Item", False, error="No items available to test")
                return False
        else:
            print_result("Fork Marketplace Item", False, error="Could not list items")
            return False
            
    except Exception as e:
        print_result("Fork Marketplace Item", False, error=str(e))
        return False

def test_user_items():
    """Test getting user's items"""
    print_section("Testing User Items")
    
    try:
        # Test getting user's items
        response = requests.get(f"{BASE_URL}/marketplace/my-items")
        success = response.status_code == 200
        data = response.json() if success else None
        
        print_result("Get User Items", success, data,
                    f"Status: {response.status_code}" if not success else None)
        
        if success and data.get('success'):
            items = data.get('items', [])
            print(f"   👤 User has {len(items)} items")
            
            # Test with visibility filter
            response = requests.get(f"{BASE_URL}/marketplace/my-items?visibility=private")
            success2 = response.status_code == 200
            data2 = response.json() if success2 else None
            
            print_result("Get User Private Items", success2, data2,
                        f"Status: {response.status_code}" if not success2 else None)
            
            if success2 and data2.get('success'):
                private_items = data2.get('items', [])
                print(f"   🔒 User has {len(private_items)} private items")
        
        return success
    except Exception as e:
        print_result("Get User Items", False, error=str(e))
        return False

def test_like_marketplace_item():
    """Test liking a marketplace item"""
    print_section("Testing Like Marketplace Item")
    
    try:
        # First, try to get a list of items to find an ID
        response = requests.get(f"{BASE_URL}/marketplace/items")
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                item_id = items[0].get('item_id')
                
                # Test liking the item
                response = requests.post(
                    f"{BASE_URL}/marketplace/items/{item_id}/like",
                    headers={"Content-Type": "application/json"}
                )
                
                success = response.status_code == 200
                data = response.json() if success else None
                
                print_result(f"Like Item {item_id}", success, data,
                            f"Status: {response.status_code}" if not success else None)
                
                if success and data.get('success'):
                    print(f"   ❤️ Item liked successfully")
                
                return success
            else:
                print_result("Like Marketplace Item", False, error="No items available to test")
                return False
        else:
            print_result("Like Marketplace Item", False, error="Could not list items")
            return False
            
    except Exception as e:
        print_result("Like Marketplace Item", False, error=str(e))
        return False

def run_all_tests():
    """Run all marketplace tests"""
    print_section("MARKETPLACE FUNCTIONALITY TESTS")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Base URL: {BASE_URL}")
    
    test_results = []
    
    # Run all tests
    tests = [
        ("Marketplace Stats", test_marketplace_stats),
        ("Marketplace Categories", test_marketplace_categories),
        ("List Items", test_list_marketplace_items),
        ("Search Items", test_search_marketplace),
        ("Get Item", test_get_marketplace_item),
        ("User Items", test_user_items),
        ("Like Item", test_like_marketplace_item),
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            print(f"❌ ERROR - {test_name}: {str(e)}")
            test_results.append((test_name, False))
    
    # Test publishing (this might fail without auth, but we'll try)
    try:
        publish_success, published_items = test_publish_to_marketplace()
        test_results.append(("Publish Items", publish_success))
        if published_items:
            print(f"\n   📦 Published {len(published_items)} test items")
    except Exception as e:
        print(f"❌ ERROR - Publish Items: {str(e)}")
        test_results.append(("Publish Items", False))
    
    # Test forking (this might fail without auth, but we'll try)
    try:
        fork_success = test_fork_marketplace_item()
        test_results.append(("Fork Items", fork_success))
    except Exception as e:
        print(f"❌ ERROR - Fork Items: {str(e)}")
        test_results.append(("Fork Items", False))
    
    # Summary
    print_section("TEST SUMMARY")
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    print(f"📊 Results: {passed}/{total} tests passed")
    print(f"📈 Success Rate: {(passed/total)*100:.1f}%")
    
    print("\n📋 Detailed Results:")
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} - {test_name}")
    
    if passed == total:
        print("\n🎉 All tests passed! Marketplace functionality is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Check the implementation.")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = run_all_tests()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        exit(1) 
#!/usr/bin/env python3
"""
Test CORS for workflow publish-library endpoint
"""

import requests
import json

def test_workflow_cors():
    """Test the specific workflow endpoint that's failing"""
    
    base_url = "http://localhost:5001"
    workflow_id = "test-workflow-id"
    endpoint = f"/api/workflows/{workflow_id}/publish-library"
    url = f"{base_url}{endpoint}"
    
    print(f"🔍 Testing CORS for workflow publish-library endpoint")
    print(f"URL: {url}")
    print("=" * 60)
    
    # Test OPTIONS request (CORS preflight)
    print("\n📡 Testing OPTIONS request (CORS preflight):")
    try:
        response = requests.options(
            url,
            headers={
                'Origin': 'http://localhost:3000',
                'Access-Control-Request-Method': 'POST',
                'Access-Control-Request-Headers': 'authorization,content-type'
            },
            timeout=5
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("   ✅ OPTIONS request successful")
        else:
            print(f"   ❌ OPTIONS request failed with status {response.status_code}")
            print(f"   Response body: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection failed - Is the backend running on port 5001?")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test POST request without auth (should get 401)
    print("\n📡 Testing POST request without auth:")
    try:
        response = requests.post(
            url,
            json={},
            headers={
                'Origin': 'http://localhost:3000',
                'Content-Type': 'application/json'
            },
            timeout=5
        )
        
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   ✅ Correctly requires authentication")
        elif response.status_code == 404:
            print("   ⚠️  Workflow not found (expected for test ID)")
        else:
            print(f"   ❓ Unexpected status: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 CORS test completed!")
    
    return True

if __name__ == '__main__':
    test_workflow_cors()

#!/usr/bin/env python3
"""
Test script to verify library API authentication
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_library_endpoints():
    """Test library endpoints with and without authentication"""
    
    base_url = "http://localhost:5001/api"
    
    # Test endpoints
    endpoints = [
        ('GET', '/library/items'),
        ('GET', '/library/stats'),
        ('POST', '/library/publish')
    ]
    
    print("🔍 Testing Library API endpoints...")
    print(f"Base URL: {base_url}")
    print("=" * 50)
    
    for method, endpoint in endpoints:
        url = f"{base_url}{endpoint}"
        
        print(f"\n📡 Testing {method} {endpoint}")
        
        # Test without authentication
        print("   Without auth:", end=" ")
        try:
            if method == 'GET':
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, json={}, timeout=5)
            
            print(f"Status: {response.status_code}")
            if response.status_code == 401:
                print("   ✅ Correctly requires authentication")
            elif response.status_code == 200:
                print("   ⚠️  Endpoint allows unauthenticated access")
            else:
                print(f"   ❓ Unexpected status: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed - Is the backend running on port 5001?")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Authentication test completed!")
    print("\nTo test with valid authentication:")
    print("1. Start the backend server: python app.py")
    print("2. Login through the frontend")
    print("3. Check browser developer tools for the authTokens in localStorage")
    print("4. Use those tokens to test authenticated requests")
    
    return True

if __name__ == '__main__':
    test_library_endpoints()

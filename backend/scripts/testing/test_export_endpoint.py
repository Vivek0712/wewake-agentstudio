#!/usr/bin/env python3
"""
Test script to verify the export endpoint is working correctly
"""

import requests
import json

def test_export_endpoint():
    """Test the workflow export endpoint"""
    
    # Test URL (adjust as needed)
    base_url = "http://localhost:5001"
    
    # Test workflow ID (you'll need to replace this with a real workflow ID)
    workflow_id = "8165e179-ad20-457c-8f95-bb74330c26e8"
    
    # Test the export endpoint
    url = f"{base_url}/api/agents/workflows/{workflow_id}/export"
    
    print(f"Testing export endpoint: {url}")
    
    try:
        # Make the request
        response = requests.get(url)
        
        print(f"Status Code: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("✅ Export endpoint is working!")
            print(f"Content-Type: {response.headers.get('content-type')}")
            print(f"Content-Length: {response.headers.get('content-length')}")
        else:
            print(f"❌ Export endpoint failed with status {response.status_code}")
            try:
                error_data = response.json()
                print(f"Error: {error_data}")
            except:
                print(f"Response text: {response.text}")
                
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - make sure the backend server is running on localhost:5001")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_export_endpoint()

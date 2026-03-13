#!/usr/bin/env python3
"""
Test script to verify homepage metrics are correctly fetching data from the database.
This script tests the /api/public/metrics endpoint.
"""

import requests
import json
import sys

def test_homepage_metrics():
    """Test the homepage metrics endpoint"""
    
    # Use localhost for testing
    API_URL = "http://localhost:5001"
    
    print("=" * 80)
    print("Testing Homepage Metrics Endpoint")
    print("=" * 80)
    
    try:
        # Make request to public metrics endpoint
        response = requests.get(f"{API_URL}/api/public/metrics")
        
        print(f"\n✅ Response Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ ERROR: Expected status 200, got {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
        # Parse JSON response
        data = response.json()
        print(f"\n📊 Response Data:")
        print(json.dumps(data, indent=2))
        
        # Verify response structure
        if not data.get('success'):
            print(f"\n❌ ERROR: Response success is False")
            return False
        
        metrics = data.get('metrics', {})
        
        # Verify all required fields are present
        required_fields = [
            'total_users',
            'total_agents', 
            'total_workflows',
            'published_agents',
            'published_workflows'
        ]
        
        print("\n✅ Verifying Required Fields:")
        for field in required_fields:
            if field in metrics:
                print(f"   ✓ {field}: {metrics[field]}")
            else:
                print(f"   ✗ {field}: MISSING")
                return False
        
        # Verify data types
        print("\n✅ Verifying Data Types:")
        for field in required_fields:
            value = metrics[field]
            if isinstance(value, (int, float)):
                print(f"   ✓ {field} is numeric: {type(value).__name__}")
            else:
                print(f"   ✗ {field} is not numeric: {type(value).__name__}")
                return False
        
        # Calculate and display summary
        print("\n" + "=" * 80)
        print("📈 HOMEPAGE METRICS SUMMARY")
        print("=" * 80)
        print(f"Active Users:         {metrics['total_users']}")
        print(f"Agents Created:       {metrics['total_agents']}")
        print(f"Workflows Created:    {metrics['total_workflows']}")
        print(f"Published Items:      {metrics['published_agents'] + metrics['published_workflows']}")
        print(f"  - Published Agents:    {metrics['published_agents']}")
        print(f"  - Published Workflows: {metrics['published_workflows']}")
        print("=" * 80)
        
        print("\n✅ All tests passed!")
        return True
        
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Could not connect to {API_URL}")
        print("Make sure the backend server is running on port 5001")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_homepage_metrics()
    sys.exit(0 if success else 1)


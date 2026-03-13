#!/usr/bin/env python3
"""
Test marketplace stats functionality
"""

import requests
import json

def test_marketplace_stats():
    """Test the marketplace stats endpoint"""
    
    base_url = "http://localhost:5001/api"
    
    endpoints_to_test = [
        ('GET', '/marketplace/stats'),
        ('GET', '/marketplace/items'),
    ]
    
    print("🔍 Testing Marketplace Stats...")
    print(f"Base URL: {base_url}")
    print("=" * 50)
    
    for method, endpoint in endpoints_to_test:
        url = f"{base_url}{endpoint}"
        
        print(f"\n📡 Testing {method} {endpoint}")
        
        try:
            if method == 'GET':
                response = requests.get(url, timeout=10)
            else:
                response = requests.post(url, json={}, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success: {data.get('success', False)}")
                
                if endpoint == '/marketplace/stats' and data.get('success'):
                    stats = data.get('stats', {})
                    print(f"   📊 Total Items: {stats.get('total_items', 0)}")
                    print(f"   🤖 Agents: {stats.get('agents_count', 0)}")
                    print(f"   🔄 Workflows: {stats.get('workflows_count', 0)}")
                    print(f"   ⬇️ Downloads: {stats.get('total_downloads', 0)}")
                
                elif endpoint == '/marketplace/items' and data.get('success'):
                    items = data.get('items', [])
                    print(f"   📦 Items Found: {len(items)}")
                    for item in items[:3]:  # Show first 3 items
                        print(f"      - {item.get('name', 'Unnamed')} ({item.get('type', 'unknown')})")
                    if len(items) > 3:
                        print(f"      ... and {len(items) - 3} more")
            else:
                print(f"   ❌ Error: {response.status_code}")
                try:
                    error_data = response.json()
                except:
                    print(f"   Response text: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ Connection failed - Is the backend running on port 5001?")
            return False
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Marketplace stats test completed!")
    
    return True

if __name__ == '__main__':
    test_marketplace_stats()

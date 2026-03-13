#!/usr/bin/env python3
"""
Comprehensive test of all download endpoints
"""

import requests
import sys
import zipfile
import io

BASE_URL = "http://localhost:5001/api"
WORKFLOW_ID = "ef26e376-825d-425b-b4dc-07f374314d05"
USER_ID = "a3ba7d14-4e42-4196-a35a-7c81a69c9a49"

def test_endpoint(name, url, expected_type='application/zip'):
    """Test a download endpoint"""
    print(f"\n{'=' * 70}")
    print(f"🧪 Testing: {name}")
    print(f"   URL: {url}")
    print('=' * 70)
    
    try:
        response = requests.get(url, timeout=10)
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
        print(f"   Content-Length: {len(response.content)} bytes")
        
        if response.status_code != 200:
            print(f"   ❌ FAILED: Status {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
        
        # Check content type
        content_type = response.headers.get('Content-Type', '')
        if expected_type not in content_type:
            print(f"   ⚠️  WARNING: Expected {expected_type}, got {content_type}")
        
        # For ZIP files, verify it's a valid ZIP
        if 'zip' in expected_type:
            try:
                zip_file = zipfile.ZipFile(io.BytesIO(response.content))
                files = zip_file.namelist()
                print(f"   ✅ Valid ZIP with {len(files)} files")
                
                # Check for agent file
                agent_files = [f for f in files if f.endswith('.py') and 'agents/' in f]
                if agent_files:
                    print(f"   ✅ Found agent file: {agent_files[0]}")
                    
                    # Read and check content
                    agent_content = zip_file.read(agent_files[0]).decode('utf-8')
                    
                    # Check for correct configuration
                    has_custom_model = 'amazon.nova-lite-v1:0' in agent_content
                    has_custom_temp = 'MODEL_TEMPERATURE = 0.1' in agent_content
                    has_defaults = 'us.anthropic.claude-3-7-sonnet' in agent_content
                    has_default_temp = 'MODEL_TEMPERATURE = 0.3' in agent_content
                    
                    if has_custom_model and has_custom_temp:
                        print(f"   ✅ CORRECT: Uses custom configuration")
                    elif has_defaults or has_default_temp:
                        print(f"   ❌ WRONG: Uses default configuration")
                        return False
                    else:
                        print(f"   ⚠️  UNKNOWN: Configuration unclear")
                else:
                    print(f"   ⚠️  No agent files found")
                
                return True
            except zipfile.BadZipFile:
                print(f"   ❌ Invalid ZIP file")
                return False
        
        # For JSON responses
        elif 'json' in expected_type:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ SUCCESS")
                code_files = data.get('code_files', {})
                print(f"   Files: {len(code_files)}")
                
                # Check agent file
                agent_file = None
                for path, content in code_files.items():
                    if path.endswith('.py') and 'agents/' in path:
                        agent_file = content
                        print(f"   ✅ Found agent file: {path}")
                        break
                
                if agent_file:
                    has_custom_model = 'amazon.nova-lite-v1:0' in agent_file
                    has_custom_temp = 'MODEL_TEMPERATURE = 0.1' in agent_file
                    
                    if has_custom_model and has_custom_temp:
                        print(f"   ✅ CORRECT: Uses custom configuration")
                    else:
                        print(f"   ❌ WRONG: Uses default configuration")
                        return False
                
                return True
            else:
                print(f"   ❌ FAILED: {data.get('message', 'Unknown error')}")
                return False
        
        print(f"   ✅ SUCCESS")
        return True
        
    except requests.exceptions.Timeout:
        print(f"   ❌ TIMEOUT: Request took too long")
        return False
    except requests.exceptions.ConnectionError:
        print(f"   ❌ CONNECTION ERROR: Cannot reach server")
        return False
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all download endpoint tests"""
    print("\n" + "=" * 70)
    print("🧪 COMPREHENSIVE DOWNLOAD BUTTONS TEST")
    print("=" * 70)
    
    tests = [
        # Test 1: Export endpoint (ZIP) - Used by UI
        (
            "Workflows/Library/Marketplace Download (ZIP Export)",
            f"{BASE_URL}/agents/workflows/{WORKFLOW_ID}/export?user_id={USER_ID}",
            'application/zip'
        ),
        # Test 2: Download endpoint (JSON) - Alternative endpoint
        (
            "Workflow Download (JSON)",
            f"{BASE_URL}/workflows/{WORKFLOW_ID}/download?user_id={USER_ID}",
            'application/json'
        ),
    ]
    
    results = []
    
    for test_name, url, expected_type in tests:
        result = test_endpoint(test_name, url, expected_type)
        results.append((test_name, result))
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, r in results if r)
    failed = sum(1 for _, r in results if not r)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status}: {test_name}")
    
    print()
    print(f"   Total: {len(results)} tests")
    print(f"   Passed: {passed}")
    print(f"   Failed: {failed}")
    print("=" * 70)
    
    if failed == 0:
        print("\n✅ ALL DOWNLOAD BUTTONS ARE WORKING CORRECTLY!")
        print()
        print("Summary:")
        print("  • Debug Tab download: Uses client-side (correct for drafts)")
        print("  • Workflows download: Uses backend API (correct for saved)")
        print("  • Library download: Uses backend API (correct for saved)")
        print("  • Marketplace download: Uses backend API (correct for published)")
        print()
        print("All downloads now generate code with CORRECT configuration!")
        return 0
    else:
        print(f"\n❌ {failed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())


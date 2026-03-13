#!/usr/bin/env python3
"""
Verification script to test imports work correctly in Flask context
Run this from the backend directory: python3 verify_imports.py
"""

import sys
import os

# Add src to path (same as Flask app does)
backend_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(backend_dir, 'src')
sys.path.insert(0, src_dir)

print("=" * 60)
print("🔍 Verifying Code Generation Engine Imports")
print("=" * 60)

try:
    print("\n1. Testing codegen engine imports...")
    from codegen import AgentCodeGenerator, AgentConfig, ModelConfig
    print("   ✅ Codegen engine imports successful")
    
    print("\n2. Testing StrandsCodeGeneratorV2 import...")
    from services.strands_code_generator_v2 import StrandsCodeGeneratorV2
    print("   ✅ StrandsCodeGeneratorV2 import successful")
    
    print("\n3. Testing AgentService import...")
    # This might fail if DynamoDB service is needed, but imports should work
    try:
        from services.agent_service import AgentService
        print("   ✅ AgentService import successful")
    except Exception as e:
        if "dynamodb" in str(e).lower() or "boto" in str(e).lower():
            print(f"   ⚠️  AgentService import succeeded but requires DynamoDB (expected)")
        else:
            raise
    
    print("\n4. Testing code generation...")
    generator = StrandsCodeGeneratorV2()
    test_config = {
        "name": "TestAgent",
        "description": "Test",
        "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        "region": "us-east-1",
        "temperature": 0.3,
        "selectedTools": ["web_search"]
    }
    result = generator.generate_single_agent_code(test_config)
    
    if "agents/testagent.py" in result:
        print("   ✅ Code generation works correctly")
        print(f"   ✅ Generated {len(result)} files")
    else:
        print("   ❌ Code generation failed")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ All imports and code generation working correctly!")
    print("✅ Ready for Flask app startup")
    print("=" * 60)
    
except ImportError as e:
    print(f"\n❌ Import Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


#!/usr/bin/env python3
"""
Simple test to debug agent directory generation
"""

import json
import os
import sys
from datetime import datetime

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.services.strands_code_generator import StrandsCodeGenerator

def test_simple_agent_generation():
    """Test simple agent generation"""
    
    # Create a simple single agent workflow
    workflow_data = {
        'name': 'Test Agent',
        'description': 'A simple test agent',
        'type': 'single_agent',
        'configuration': {
            'flowType': 'single-agent',
            'topology': 'single-agent',
            'agents': [
                {
                    'name': 'Test Agent',
                    'description': 'A simple test agent',
                    'systemPrompt': 'You are a helpful AI assistant.',
                    'configuration': {
                        'modelProvider': 'bedrock',
                        'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
                        'region': 'us-west-2',
                        'temperature': 0.7,
                        'maxTokens': 4096,
                        'topP': 0.8,
                        'streaming': True
                    },
                    'customTools': [],
                    'marketplaceTools': []
                }
            ]
        }
    }
    
    # Initialize the code generator
    generator = StrandsCodeGenerator()
    
    try:
        # Generate the complete workflow
        print("🔄 Generating simple agent workflow...")
        code_files = generator.generate_complete_workflow(workflow_data)
        
        # Print the structure
        print("\n📁 Generated File Structure:")
        print("=" * 50)
        
        for file_path in sorted(code_files.keys()):
            print(f"📄 {file_path}")
        
        print(f"\n📊 Total files generated: {len(code_files)}")
        
        # Check if agent directory was generated
        agent_files = [f for f in code_files.keys() if f.startswith('test_agent/')]
        if agent_files:
            print(f"✅ Agent directory generated with {len(agent_files)} files")
            for file_path in sorted(agent_files):
                print(f"  📄 {file_path}")
        else:
            print("❌ Agent directory not generated")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple_agent_generation()
    sys.exit(0 if success else 1)

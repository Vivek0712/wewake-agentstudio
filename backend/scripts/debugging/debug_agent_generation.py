#!/usr/bin/env python3
"""
Debug script to see what's happening in agent directory generation
"""

import json
import os
import sys
from datetime import datetime

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.services.strands_code_generator import StrandsCodeGenerator

def debug_agent_generation():
    """Debug agent generation"""
    
    # Create a simple workflow
    workflow_data = {
        'name': 'Test Workflow',
        'description': 'A test workflow',
        'type': 'multi_agent',
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [
                {
                    'name': 'Test Agent 1',
                    'description': 'Test agent 1',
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
        print("🔄 Testing agent directory generation...")
        
        # Test the method directly
        agent_directories = generator._generate_complete_agent_directories(workflow_data)
        
        print(f"📊 Agent directories generated: {len(agent_directories)}")
        
        for file_path in sorted(agent_directories.keys()):
            print(f"📄 {file_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Debug failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = debug_agent_generation()
    sys.exit(0 if success else 1)

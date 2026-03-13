#!/usr/bin/env python3

"""
Test script to debug workflow creation process
"""

import requests
import json
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_workflow_creation():
    """Test creating a multi-agent workflow with Agent as Tools topology"""
    
    print("🧪 Testing Workflow Creation Debug")
    print("=" * 50)
    
    # Test data that should be sent from frontend
    workflow_data = {
        'name': 'Test Multi-Agent Workflow',
        'description': 'Testing multi-agent workflow creation',
        'status': 'draft',
        'type': 'multi_agent',  # Explicit type from frontend
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools',
            'agents': [],  # Empty agents array (will be populated later)
            'connections': [],
            'settings': {}
        }
    }
    
    print("📤 Sending workflow data:")
    print(json.dumps(workflow_data, indent=2))
    
    # This would be the actual API call
    # For now, just simulate what should happen
    print("\n🔍 Expected behavior:")
    print("   • Frontend sends explicit 'type': 'multi_agent'")
    print("   • Backend respects explicit type field")
    print("   • Workflow created as 'multi_agent' type")
    print("   • UI shows two-section layout for Agent as Tools")
    
    print("\n✅ Test completed - check if this matches your workflow creation flow")

if __name__ == "__main__":
    test_workflow_creation()

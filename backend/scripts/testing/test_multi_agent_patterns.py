#!/usr/bin/env python3
"""
Test script for multi-agent patterns
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_agent_as_tools_pattern():
    """Test Agent as Tools pattern"""
    print("🧪 Testing Agent as Tools pattern...")
    
    workflow_data = {
        "name": "Research and Writing Workflow",
        "configuration": {
            "topology": "agent-as-tools"
        },
        "agents": [
            {
                "name": "Orchestrator",
                "description": "Main orchestrator that coordinates other agents",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            },
            {
                "name": "Research Agent",
                "description": "Specialized research agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            },
            {
                "name": "Writing Agent",
                "description": "Specialized writing agent",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            }
        ]
    }
    
    generator = StrandsCodeGenerator()
    files = generator.generate_complete_workflow(workflow_data)
    
    # Check structure
    expected_files = [
        "main.py",
        ".env",
        "requirements.txt",
        "README.md",
        "agents/__init__.py",
        "agents/orchestrator.py",
        "tools/__init__.py",
        "tools/tools.py",
        "utils/__init__.py",
        "utils/mcp_utils.py",
        "utils/memory_utils.py",
        "utils/iam.py",
        "utils/auth_utils.py",
        "research_agent/main.py",
        "research_agent/agents/__init__.py",
        "research_agent/agents/research_agent.py",
        "research_agent/tools/__init__.py",
        "research_agent/tools/tools.py",
        "research_agent/utils/__init__.py",
        "research_agent/utils/mcp_utils.py",
        "research_agent/utils/memory_utils.py",
        "research_agent/utils/iam.py",
        "research_agent/utils/auth_utils.py",
        "research_agent/requirements.txt",
        "research_agent/.env",
        "research_agent/README.md",
        "writing_agent/main.py",
        "writing_agent/agents/__init__.py",
        "writing_agent/agents/writing_agent.py",
        "writing_agent/tools/__init__.py",
        "writing_agent/tools/tools.py",
        "writing_agent/utils/__init__.py",
        "writing_agent/utils/mcp_utils.py",
        "writing_agent/utils/memory_utils.py",
        "writing_agent/utils/iam.py",
        "writing_agent/utils/auth_utils.py",
        "writing_agent/requirements.txt",
        "writing_agent/.env",
        "writing_agent/README.md"
    ]
    
    missing_files = []
    for expected_file in expected_files:
        if expected_file not in files:
            missing_files.append(expected_file)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ Agent as Tools pattern structure is correct!")
        return True

def test_swarm_pattern():
    """Test Swarm pattern"""
    print("\n🧪 Testing Swarm pattern...")
    
    workflow_data = {
        "name": "Swarm Research Workflow",
        "configuration": {
            "topology": "swarm"
        },
        "agents": [
            {
                "name": "Researcher",
                "description": "Research specialist",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            },
            {
                "name": "Coder",
                "description": "Coding specialist",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            },
            {
                "name": "Reviewer",
                "description": "Code review specialist",
                "configuration": {
                    "modelProvider": "bedrock",
                    "modelId": "anthropic.claude-3-sonnet-20240229-v1:0",
                    "region": "us-east-1"
                },
                "customTools": [],
                "marketplaceTools": []
            }
        ]
    }
    
    generator = StrandsCodeGenerator()
    files = generator.generate_complete_workflow(workflow_data)
    
    # Check structure
    expected_files = [
        "main.py",
        "agents/__init__.py",
        "agents/agents.py",
        "tools/__init__.py",
        "tools/tools.py",
        "utils/__init__.py",
        "utils/mcp_utils.py",
        "utils/memory_utils.py",
        "utils/iam.py",
        "utils/auth_utils.py",
        "requirements.txt",
        ".env",
        "README.md",
        "researcher/main.py",
        "researcher/agents/__init__.py",
        "researcher/agents/researcher.py",
        "researcher/tools/__init__.py",
        "researcher/tools/tools.py",
        "researcher/utils/__init__.py",
        "researcher/utils/mcp_utils.py",
        "researcher/utils/memory_utils.py",
        "researcher/utils/iam.py",
        "researcher/utils/auth_utils.py",
        "researcher/requirements.txt",
        "researcher/.env",
        "researcher/README.md",
        "coder/main.py",
        "coder/agents/__init__.py",
        "coder/agents/coder.py",
        "coder/tools/__init__.py",
        "coder/tools/tools.py",
        "coder/utils/__init__.py",
        "coder/utils/mcp_utils.py",
        "coder/utils/memory_utils.py",
        "coder/utils/iam.py",
        "coder/utils/auth_utils.py",
        "coder/requirements.txt",
        "coder/.env",
        "coder/README.md",
        "reviewer/main.py",
        "reviewer/agents/__init__.py",
        "reviewer/agents/reviewer.py",
        "reviewer/tools/__init__.py",
        "reviewer/tools/tools.py",
        "reviewer/utils/__init__.py",
        "reviewer/utils/mcp_utils.py",
        "reviewer/utils/memory_utils.py",
        "reviewer/utils/iam.py",
        "reviewer/utils/auth_utils.py",
        "reviewer/requirements.txt",
        "reviewer/.env",
        "reviewer/README.md"
    ]
    
    missing_files = []
    for expected_file in expected_files:
        if expected_file not in files:
            missing_files.append(expected_file)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ Swarm pattern structure is correct!")
        return True

def main():
    """Run all tests"""
    print("🚀 Testing Multi-Agent Patterns")
    print("=" * 50)
    
    success = True
    
    # Test Agent as Tools pattern
    if not test_agent_as_tools_pattern():
        success = False
    
    # Test Swarm pattern
    if not test_swarm_pattern():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All multi-agent pattern tests passed!")
    else:
        print("❌ Some tests failed!")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

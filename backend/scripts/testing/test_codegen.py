#!/usr/bin/env python3
"""
Test script for code generation engine
Tests the new config-driven code generator
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from codegen import AgentCodeGenerator, AgentConfig, ModelConfig

def test_basic_agent_generation():
    """Test basic single agent code generation"""
    print("🧪 Testing basic agent generation...")
    
    # Create a simple agent configuration
    config = AgentConfig(
        name="TestAgent",
        description="Test AI Assistant",
        model=ModelConfig(
            model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
            region="us-east-1",
            temperature=0.3,
            max_tokens=4096,
            top_p=0.8,
            streaming=True
        ),
        selected_tools=["web_search", "calculator"],
        system_prompt="You are a helpful test assistant."
    )
    
    # Generate code
    generator = AgentCodeGenerator()
    project = generator.generate(config)
    
    # Verify structure
    files = project.to_dict()
    
    required_files = [
        "agents/testagent.py",
        "tools/tools.py",
        "main.py",
        "requirements.txt",
        ".env",
        "utils/mcp_utils.py",
        "utils/memory_utils.py",
        "utils/iam.py",
        "utils/auth_utils.py",
        "README.md"
    ]
    
    print(f"✅ Generated {len(files)} files")
    
    for file_path in required_files:
        if file_path in files:
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ Missing: {file_path}")
            return False
    
    # Verify agent.py content
    agent_file = files["agents/testagent.py"]
    
    # Check for model constants
    assert "MODEL_ID" in agent_file, "Missing MODEL_ID constant"
    assert "MODEL_REGION" in agent_file, "Missing MODEL_REGION constant"
    assert "MODEL_TEMPERATURE" in agent_file, "Missing MODEL_TEMPERATURE constant"
    assert "us-east-1" in agent_file, "Missing correct region"
    assert "0.3" in agent_file, "Missing correct temperature"
    
    # Check for create_agent function
    assert "def create_agent" in agent_file, "Missing create_agent function"
    
    # Check for tool imports
    assert "from strands_tools import web_search, calculator" in agent_file, "Missing tool imports"
    
    print("✅ All checks passed!")
    return True


def test_from_dict():
    """Test generation from dictionary (API format)"""
    print("\n🧪 Testing generation from dictionary...")
    
    agent_data = {
        "name": "DictAgent",
        "description": "Generated from dict",
        "modelProvider": "bedrock",
        "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        "region": "us-east-1",
        "temperature": 0.5,
        "maxTokens": 2048,
        "topP": 0.9,
        "streaming": True,
        "selectedTools": ["web_search"],
        "systemPrompt": "You are a test agent."
    }
    
    generator = AgentCodeGenerator()
    project = generator.generate_from_dict(agent_data)
    
    files = project.to_dict()
    agent_file = files["agents/dictagent.py"]
    
    # Verify configuration is applied
    assert "us-east-1" in agent_file, "Region not applied"
    assert "0.5" in agent_file, "Temperature not applied"
    assert "2048" in agent_file, "Max tokens not applied"
    assert "0.9" in agent_file, "Top P not applied"
    
    print("✅ Dictionary generation works!")
    return True


def test_with_mcp():
    """Test generation with MCP configuration"""
    print("\n🧪 Testing MCP configuration...")
    
    from codegen import MCPConfig, MCPClient
    
    config = AgentConfig(
        name="MCPAgent",
        description="Agent with MCP",
        mcp=MCPConfig(
            enabled=True,
            clients=[
                MCPClient(
                    name="AWS Docs",
                    enabled=True,
                    transport_type="stdio",
                    command="uvx",
                    args="awslabs.aws-documentation-mcp-server@latest"
                )
            ]
        )
    )
    
    generator = AgentCodeGenerator()
    project = generator.generate(config)
    
    files = project.to_dict()
    tools_file = files["tools/tools.py"]
    
    # Verify MCP setup
    assert "MCP Client Setup" in tools_file, "Missing MCP setup"
    assert "aws_docs" in tools_file.lower() or "mcp_client" in tools_file.lower(), "Missing MCP client"
    assert "from mcp import" in tools_file, "Missing MCP imports"
    
    print("✅ MCP configuration works!")
    return True


def test_with_memory():
    """Test generation with memory configuration"""
    print("\n🧪 Testing memory configuration...")
    
    from codegen import MemoryConfig
    
    config = AgentConfig(
        name="MemoryAgent",
        description="Agent with memory",
        memory=MemoryConfig(
            enabled=True,
            provider="agentcore",
            memory_id="test-memory",
            actor_id_config={"mode": "runtime_dynamic", "value": ""},
            session_id_config={"mode": "runtime_dynamic", "value": ""}
        )
    )
    
    generator = AgentCodeGenerator()
    project = generator.generate(config)
    
    files = project.to_dict()
    agent_file = files["agents/memoryagent.py"]
    
    # Verify memory setup
    assert "AgentCore Memory Setup" in agent_file, "Missing memory setup"
    assert "memory_provider" in agent_file, "Missing memory provider"
    assert "memory_hooks" in agent_file, "Missing memory hooks"
    assert "hooks=[memory_hooks]" in agent_file, "Missing hooks in agent"
    
    print("✅ Memory configuration works!")
    return True


def test_backward_compatibility():
    """Test backward compatibility with StrandsCodeGeneratorV2"""
    print("\n🧪 Testing backward compatibility...")
    
    from src.services.strands_code_generator_v2 import StrandsCodeGeneratorV2
    
    generator = StrandsCodeGeneratorV2()
    
    agent_data = {
        "name": "CompatAgent",
        "description": "Backward compatible",
        "modelId": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        "region": "us-east-1",
        "temperature": 0.3,
        "selectedTools": ["web_search"]
    }
    
    code_files = generator.generate_single_agent_code(agent_data)
    
    # Verify old API still works
    assert "agents/compatagent.py" in code_files, "Missing agent file"
    assert "tools/tools.py" in code_files, "Missing tools file"
    assert "main.py" in code_files, "Missing main.py"
    
    agent_file = code_files["agents/compatagent.py"]
    assert "MODEL_ID" in agent_file, "Missing model constants"
    assert "def create_agent" in agent_file, "Missing create_agent function"
    
    print("✅ Backward compatibility works!")
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Code Generation Engine Test Suite")
    print("=" * 60)
    
    tests = [
        test_basic_agent_generation,
        test_from_dict,
        test_with_mcp,
        test_with_memory,
        test_backward_compatibility
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
                print(f"❌ Test failed: {test.__name__}")
        except Exception as e:
            failed += 1
            print(f"❌ Test error in {test.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1


if __name__ == "__main__":
    exit(main())


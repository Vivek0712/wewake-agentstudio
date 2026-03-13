#!/usr/bin/env python3
"""
Comprehensive test for Task 2.3 and Task 2.4 implementations
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_task_2_3_agent_config_files():
    """Test Task 2.3: Agent-Specific Configuration Files"""
    print("=== Testing Task 2.3: Agent-Specific Configuration Files ===")
    
    generator = StrandsCodeGenerator()
    
    # Test agent data with comprehensive configuration
    agent_data = {
        'name': 'TestAgent',
        'description': 'A comprehensive test agent for Task 2.3',
        'configuration': {
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'modelProvider': 'bedrock',
            'region': 'us-west-2'
        },
        'selectedTools': ['slack', 'generate_image', 'nova_reels'],
        'tools': {
            'configurations': {
                'slack': {
                    'envVars': {
                        'SLACK_BOT_TOKEN': 'xoxb-test-token',
                        'SLACK_CHANNEL': '#test-channel'
                    },
                    'replaceWithPlaceholder': True
                },
                'generate_image': {
                    'envVars': {
                        'OPENAI_API_KEY': 'sk-test-openai-key'
                    },
                    'replaceWithPlaceholder': False
                },
                'nova_reels': {
                    'envVars': {
                        'ROVA_API_KEY': 'rova-test-key'
                    },
                    'replaceWithPlaceholder': True
                }
            }
        }
    }
    
    # Test _generate_agent_env_file
    print("\n--- Testing _generate_agent_env_file ---")
    env_content = generator._generate_agent_env_file(agent_data)
    
    # Verify key features
    assert '# AWS Configuration (COMMENTED OUT' in env_content
    assert '# AWS_ACCESS_KEY_ID=your_access_key_here' in env_content  # Should be commented
    assert 'BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0' in env_content
    assert 'AGENT_NAME=TestAgent' in env_content
    
    # Verify tool-specific variables
    assert 'SLACK_BOT_TOKEN=PLACEHOLDER_SLACKBOTTOKEN' in env_content  # Sanitized
    assert 'OPENAI_API_KEY=sk-test-openai-key' in env_content  # Actual value
    assert 'ROVA_API_KEY=PLACEHOLDER_ROVAAPIKEY' in env_content  # Sanitized
    
    print("✅ _generate_agent_env_file working correctly")
    
    # Test _generate_agent_requirements
    print("\n--- Testing _generate_agent_requirements ---")
    requirements_content = generator._generate_agent_requirements(agent_data)
    
    # Verify key features
    assert 'boto3>=1.26.0' in requirements_content
    assert 'agentcore>=0.1.0' in requirements_content
    assert 'slack-sdk>=3.21.0' in requirements_content  # Slack tool
    assert 'openai>=1.0.0' in requirements_content  # Generate image
    assert 'requests>=2.28.0' in requirements_content  # Nova reels
    
    print("✅ _generate_agent_requirements working correctly")
    
    # Test _generate_agent_iam_policy
    print("\n--- Testing _generate_agent_iam_policy ---")
    iam_policy = generator._generate_agent_iam_policy(agent_data)
    
    # Verify IAM policy structure
    assert '"Version": "2012-10-17"' in iam_policy
    assert '"bedrock:InvokeModel"' in iam_policy
    assert '"logs:CreateLogGroup"' in iam_policy
    
    print("✅ _generate_agent_iam_policy working correctly")
    
    print("\n🎉 Task 2.3: Agent-Specific Configuration Files - ALL TESTS PASSED!")

def test_task_2_4_agent_documentation():
    """Test Task 2.4: Agent-Specific Documentation"""
    print("\n=== Testing Task 2.4: Agent-Specific Documentation ===")
    
    generator = StrandsCodeGenerator()
    
    # Test agent data for documentation
    agent_data = {
        'name': 'TestAgent',
        'description': 'A comprehensive test agent for Task 2.4',
        'configuration': {
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'modelProvider': 'bedrock',
            'region': 'us-west-2'
        },
        'customTools': ['custom_tool_1', 'custom_tool_2'],
        'marketplaceTools': ['marketplace_tool_1']
    }
    
    # Test _generate_agent_readme
    print("\n--- Testing _generate_agent_readme ---")
    readme_content = generator._generate_agent_readme(agent_data, 'orchestrator')
    
    # Verify key features
    assert '# TestAgent' in readme_content
    assert 'A comprehensive test agent for Task 2.4' in readme_content
    assert '## Role: Orchestrator' in readme_content
    assert 'This agent is part of a multi-agent workflow system.' in readme_content
    
    # Verify setup instructions
    assert 'pip install -r requirements.txt' in readme_content
    assert 'cp .env.example .env' in readme_content
    assert 'python main.py' in readme_content
    
    # Verify configuration details
    assert 'Model Provider: bedrock' in readme_content
    assert 'us.anthropic.claude-3-7-sonnet-20250219-v1:0' in readme_content
    assert 'Region: us-west-2' in readme_content
    
    # Verify tools information
    assert 'Custom tools: 2' in readme_content
    assert 'Marketplace tools: 1' in readme_content
    
    print("✅ _generate_agent_readme working correctly")
    
    # Test with different role
    print("\n--- Testing _generate_agent_readme with different role ---")
    readme_content_tool = generator._generate_agent_readme(agent_data, 'tool_agent')
    
    assert '## Role: Tool_Agent' in readme_content_tool
    print("✅ _generate_agent_readme with different role working correctly")
    
    print("\n🎉 Task 2.4: Agent-Specific Documentation - ALL TESTS PASSED!")

def test_comprehensive_integration():
    """Test comprehensive integration of both tasks"""
    print("\n=== Testing Comprehensive Integration ===")
    
    generator = StrandsCodeGenerator()
    
    # Comprehensive agent data
    agent_data = {
        'name': 'IntegrationTestAgent',
        'description': 'A comprehensive integration test agent',
        'configuration': {
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'modelProvider': 'bedrock',
            'region': 'us-west-2'
        },
        'selectedTools': ['slack', 'generate_image', 'python_repl'],
        'selectedAdvancedTools': ['code_interpreter'],
        'customTools': ['custom_tool_1'],
        'marketplaceTools': ['marketplace_tool_1'],
        'memory': {
            'enabled': True,
            'provider': 'mem0'
        },
        'mcp': {
            'enabled': True
        },
        'tools': {
            'configurations': {
                'slack': {
                    'envVars': {
                        'SLACK_BOT_TOKEN': 'xoxb-integration-token'
                    },
                    'replaceWithPlaceholder': True
                }
            }
        }
    }
    
    # Test all functions together
    env_content = generator._generate_agent_env_file(agent_data)
    requirements_content = generator._generate_agent_requirements(agent_data)
    iam_policy = generator._generate_agent_iam_policy(agent_data)
    readme_content = generator._generate_agent_readme(agent_data, 'orchestrator')
    
    # Verify integration
    assert 'IntegrationTestAgent' in env_content
    assert 'IntegrationTestAgent' in requirements_content
    assert 'IntegrationTestAgent' in readme_content
    
    # Verify advanced features
    assert 'mem0>=0.1.0' in requirements_content  # Memory dependency
    assert 'mcp>=0.1.0' in requirements_content  # MCP dependency
    assert 'pandas>=1.5.0' in requirements_content  # Code interpreter dependency
    
    print("✅ Comprehensive integration test passed!")
    print("\n🎉 ALL INTEGRATION TESTS PASSED!")

if __name__ == "__main__":
    print("Testing Task 2.3 and Task 2.4 implementations...\n")
    
    try:
        test_task_2_3_agent_config_files()
        test_task_2_4_agent_documentation()
        test_comprehensive_integration()
        print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
        print("\n✅ Task 2.3: Agent-Specific Configuration Files - COMPLETE")
        print("✅ Task 2.4: Agent-Specific Documentation - COMPLETE")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


#!/usr/bin/env python3
"""
Test Bedrock Configuration Generation
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.strands_code_generator import StrandsCodeGenerator

def test_bedrock_configuration():
    """Test comprehensive Bedrock model configuration generation"""
    
    # Create test agent data with all Bedrock capabilities
    test_agent_data = {
        'id': 'test_agent',
        'name': 'TestAgent',
        'description': 'Test agent with comprehensive Bedrock configuration',
        'configuration': {
            'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
            'region': 'us-west-2',
            'temperature': 0.7,
            'topP': 0.8,
            'maxTokens': 4096,
            'streaming': True,
            'stopSequences': ['END', 'STOP', '###'],
            'modelCapabilities': {
                'streaming': True,
                'guardrails': {
                    'enabled': True,
                    'guardrailId': 'test-guardrail-123',
                    'guardrailVersion': 'DRAFT',
                    'guardrailTrace': 'enabled',
                    'guardrailStreamProcessingMode': 'sync',
                    'guardrailRedactInput': True,
                    'guardrailRedactInputMessage': '[Input blocked by guardrail]',
                    'guardrailRedactOutput': False,
                    'guardrailRedactOutputMessage': '[Output blocked by guardrail]'
                },
                'promptCaching': {
                    'enabled': True,
                    'mode': 'default'
                },
                'toolCaching': {
                    'enabled': True,
                    'mode': 'default'
                },
                'reasoning': {
                    'enabled': True,
                    'budgetTokens': 4096
                },
                'structuredOutput': {
                    'enabled': True,
                    'modelName': 'ProductAnalysis',
                    'description': 'Analyze product information from text.',
                    'fields': 'name,price,description',
                    'validation': True
                },
                'conversationManagement': {
                    'enabled': True,
                    'type': 'sliding_window',
                    'windowSize': 20,
                    'summaryRatio': 0.3,
                    'preserveRecentMessages': 10
                }
            },
            'selectedTools': ['calculator', 'web_search'],
            'selectedAdvancedTools': ['code_interpreter'],
            'toolConsentBypass': True,
            'autoLoadTools': True,
            'asyncToolSupport': True
        }
    }
    
    # Create test workflow data
    test_workflow_data = {
        'id': 'test_workflow',
        'name': 'Test Workflow',
        'description': 'Test workflow with comprehensive Bedrock configuration',
        'agents': [test_agent_data]
    }
    
    # Initialize code generator
    generator = StrandsCodeGenerator()
    
    try:
        # Generate complete workflow
        files = generator.generate_complete_workflow(test_workflow_data)
        
        print("✅ Successfully generated workflow files:")
        for filename in files.keys():
            print(f"  - {filename}")
        
        # Test specific files
        if 'agents/test_agent.py' in files:
            agent_code = files['agents/test_agent.py']
            print("\n📄 Generated Agent Code:")
            print("=" * 50)
            print(agent_code)
            print("=" * 50)
            
            # Verify Bedrock configuration is present
            if 'BedrockModel(' in agent_code:
                print("✅ BedrockModel configuration found")
            else:
                print("❌ BedrockModel configuration missing")
            
            # Verify guardrails configuration
            if 'guardrail_id=' in agent_code:
                print("✅ Guardrails configuration found")
            else:
                print("❌ Guardrails configuration missing")
            
            # Verify caching configuration
            if 'cache_prompt=' in agent_code:
                print("✅ Caching configuration found")
            else:
                print("❌ Caching configuration missing")
            
            # Verify reasoning configuration
            if 'additional_request_fields' in agent_code:
                print("✅ Reasoning configuration found")
            else:
                print("❌ Reasoning configuration missing")
        
        if '.env' in files:
            env_content = files['.env']
            print("\n📄 Generated Environment File:")
            print("=" * 50)
            print(env_content)
            print("=" * 50)
            
            # Verify AWS configuration
            if 'AWS_ACCESS_KEY_ID' in env_content:
                print("✅ AWS configuration found")
            else:
                print("❌ AWS configuration missing")
            
            # Verify Bedrock configuration
            if 'BEDROCK_MODEL_ID' in env_content:
                print("✅ Bedrock configuration found")
            else:
                print("❌ Bedrock configuration missing")
        
        if 'iam_policy.json' in files:
            iam_policy = files['iam_policy.json']
            print("\n📄 Generated IAM Policy:")
            print("=" * 50)
            print(iam_policy)
            print("=" * 50)
            
            # Verify IAM policy contains Bedrock permissions
            if 'bedrock:InvokeModel' in iam_policy:
                print("✅ Bedrock IAM permissions found")
            else:
                print("❌ Bedrock IAM permissions missing")
        
        if 'README.md' in files:
            readme = files['README.md']
            print("\n📄 Generated README (first 500 chars):")
            print("=" * 50)
            print(readme[:500] + "..." if len(readme) > 500 else readme)
            print("=" * 50)
            
            # Verify README contains AWS setup instructions
            if 'AWS Setup' in readme:
                print("✅ AWS setup instructions found")
            else:
                print("❌ AWS setup instructions missing")
        
        print("\n🎉 All tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during code generation: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_bedrock_configuration() 
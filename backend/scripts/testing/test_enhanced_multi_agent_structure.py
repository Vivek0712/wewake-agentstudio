#!/usr/bin/env python3
"""
Test script to verify enhanced multi-agent structure generation
"""

import json
import os
import sys
from datetime import datetime

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.services.strands_code_generator import StrandsCodeGenerator

def test_enhanced_multi_agent_structure():
    """Test the enhanced multi-agent structure generation"""
    
    # Create a sample multi-agent workflow
    workflow_data = {
        'name': 'Customer Support Multi-Agent Workflow',
        'description': 'A multi-agent workflow for customer support using Agent as Tools pattern',
        'type': 'multi_agent',
        'configuration': {
            'flowType': 'multi-agent',
            'topology': 'agent-as-tools'
        },
        'agents': [
                {
                    'name': 'Customer Support Orchestrator',
                    'description': 'Main orchestrator that coordinates customer support tasks',
                    'systemPrompt': 'You are a customer support orchestrator that coordinates specialized agents.',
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
                },
                {
                    'name': 'Billing Support Specialist',
                    'description': 'Specialized agent for billing and payment issues',
                    'systemPrompt': 'You are a billing support specialist. Help customers with billing questions.',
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
                },
                {
                    'name': 'Technical Support Specialist',
                    'description': 'Specialized agent for technical issues and troubleshooting',
                    'systemPrompt': 'You are a technical support specialist. Help customers with technical issues.',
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
    
    # Initialize the code generator
    generator = StrandsCodeGenerator()
    
    try:
        # Generate the complete workflow
        print("🔄 Generating enhanced multi-agent workflow structure...")
        code_files = generator.generate_complete_workflow(workflow_data)
        
        # Print the structure
        print("\n📁 Generated File Structure:")
        print("=" * 50)
        
        # Group files by directory
        directories = {}
        for file_path in sorted(code_files.keys()):
            parts = file_path.split('/')
            if len(parts) > 1:
                dir_name = parts[0]
                if dir_name not in directories:
                    directories[dir_name] = []
                directories[dir_name].append('/'.join(parts[1:]))
            else:
                if 'root' not in directories:
                    directories['root'] = []
                directories['root'].append(file_path)
        
        # Print root files
        if 'root' in directories:
            print("📂 Root Directory:")
            for file_name in directories['root']:
                print(f"  📄 {file_name}")
            print()
        
        # Print agent directories
        for dir_name in sorted(directories.keys()):
            if dir_name != 'root':
                print(f"📂 {dir_name}/ (Agent Directory):")
                for file_name in sorted(directories[dir_name]):
                    print(f"  📄 {file_name}")
                print()
        
        # Print config directory
        if 'config' in directories:
            print("📂 config/ (Configuration):")
            for file_name in sorted(directories['config']):
                print(f"  📄 {file_name}")
            print()
        
        # Print deployment directory
        if 'deployment' in directories:
            print("📂 deployment/ (Deployment):")
            for file_name in sorted(directories['deployment']):
                print(f"  📄 {file_name}")
            print()
        
        # Verify key files exist
        print("✅ Verification:")
        print("=" * 50)
        
        required_files = [
            'main.py',
            '.env',
            'requirements.txt',
            'README.md',
            'config/workflow_config.json',
            'config/agent_registry.json',
            'config/deployment_config.json',
            'customer_support_orchestrator/main.py',
            'customer_support_orchestrator/agents/customer_support_orchestrator.py',
            'customer_support_orchestrator/tools/tools.py',
            'customer_support_orchestrator/utils/mcp_utils.py',
            'customer_support_orchestrator/utils/memory_utils.py',
            'customer_support_orchestrator/utils/iam.py',
            'customer_support_orchestrator/utils/auth_utils.py',
            'customer_support_orchestrator/requirements.txt',
            'customer_support_orchestrator/.env',
            'customer_support_orchestrator/iam.json',
            'customer_support_orchestrator/README.md',
            'billing_support_specialist/main.py',
            'billing_support_specialist/agents/billing_support_specialist.py',
            'billing_support_specialist/tools/tools.py',
            'technical_support_specialist/main.py',
            'technical_support_specialist/agents/technical_support_specialist.py',
            'technical_support_specialist/tools/tools.py'
        ]
        
        missing_files = []
        for required_file in required_files:
            if required_file in code_files:
                print(f"✅ {required_file}")
            else:
                print(f"❌ {required_file} - MISSING")
                missing_files.append(required_file)
        
        if missing_files:
            print(f"\n❌ {len(missing_files)} files are missing!")
            return False
        else:
            print(f"\n🎉 All {len(required_files)} required files are present!")
        
        # Check orchestrator tools.py content
        orchestrator_tools = code_files.get('customer_support_orchestrator/tools/tools.py', '')
        if '@tool' in orchestrator_tools and 'billing_support_specialist_tool' in orchestrator_tools:
            print("✅ Orchestrator tools.py correctly wraps other agents as tools")
        else:
            print("❌ Orchestrator tools.py missing agent tool wrappers")
            return False
        
        # Check main.py content
        main_py = code_files.get('main.py', '')
        if 'CustomerSupportMultiAgentWorkflow' in main_py and 'agent-as-tools' in main_py:
            print("✅ Main workflow file correctly imports agents from directories")
        else:
            print("❌ Main workflow file missing proper agent imports")
            return False
        
        print(f"\n🎉 Enhanced multi-agent structure generation test PASSED!")
        print(f"📊 Total files generated: {len(code_files)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_enhanced_multi_agent_structure()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from codegen import AgentCodeGenerator

agent_data = {
    'name': 'DictAgent',
    'description': 'Generated from dict',
    'modelProvider': 'bedrock',
    'modelId': 'us.anthropic.claude-3-7-sonnet-20250219-v1:0',
    'region': 'us-east-1',
    'temperature': 0.5,
    'maxTokens': 2048,
    'topP': 0.9,
    'streaming': True,
    'selectedTools': ['web_search'],
    'systemPrompt': 'You are a test agent.'
}

generator = AgentCodeGenerator()
project = generator.generate_from_dict(agent_data)
agent_file = project.to_dict()['agents/dictagent.py']

print('Temperature found:', '0.5' in agent_file)
print('\nTemperature line:')
for line in agent_file.split('\n'):
    if 'TEMPERATURE' in line:
        print(line)


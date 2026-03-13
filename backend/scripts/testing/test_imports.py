#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from services.agent_service import AgentService
print('✅ AgentService imports successfully')

from services.strands_code_generator_v2 import StrandsCodeGeneratorV2
print('✅ StrandsCodeGeneratorV2 imports successfully')

from codegen import AgentCodeGenerator, AgentConfig
print('✅ Codegen engine imports successfully')

print('✅ All backend modules ready!')


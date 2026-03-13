#!/usr/bin/env python3
"""
Test script for the unified placeholder system
"""

import json
from src.services.library_service import LibraryService

def test_placeholder_replacements():
    """Test the unified placeholder replacement system"""
    print("📋 Testing placeholder system...")
    
    library_service = LibraryService()
    
    # Test configuration with various placeholder scenarios
    test_config = {
        "name": "Test Agent",
        "description": "Test agent for placeholder system",
        
        # Tool configurations with envVarsPlaceholders
        "toolConfigurations": {
            "slack": {
                "envVars": {
                    "SLACK_BOT_TOKEN": "real_token_value_123",
                    "SLACK_CHANNEL": "#general"
                },
                "envVarsPlaceholders": {
                    "SLACK_BOT_TOKEN": True,  # Should be replaced
                    "SLACK_CHANNEL": False    # Should NOT be replaced
                }
            },
            "email": {
                "envVars": {
                    "EMAIL_PASSWORD": "secret_password",
                    "EMAIL_SERVER": "smtp.gmail.com"
                },
                "envVarsPlaceholders": {
                    "EMAIL_PASSWORD": True,   # Should be replaced
                    "EMAIL_SERVER": False     # Should NOT be replaced
                }
            }
        },
        
        # MCP configurations with placeholderConfig
        "mcp": {
            "enabled": True,
            "clients": [
                {
                    "id": "mcp_client_1",
                    "name": "Test MCP Client",
                    "url": "https://api.example.com",
                    "token": "secret_token_123",
                    "command": "run_command"
                }
            ],
            "placeholderConfig": {
                "mcp_client_1": {
                    "url": True,      # Should be replaced
                    "token": True,    # Should be replaced
                    "command": False  # Should NOT be replaced
                }
            }
        },
        
        # Custom tools with placeholderConfig
        "customTools": [
            {
                "id": "custom_tool_1",
                "name": "Custom Tool",
                "api_key": "real_api_key_456",
                "endpoint": "https://tool.example.com",
                "placeholderConfig": {
                    "api_key": True,    # Should be replaced
                    "endpoint": False   # Should NOT be replaced
                }
            }
        ],
        
        # Memory configuration with placeholderConfig
        "memory": {
            "enabled": True,
            "provider": "mem0",
            "api_key": "mem0_api_key_789",
            "memory_id": "user_memory_123",
            "placeholderConfig": {
                "api_key": True,     # Should be replaced
                "memory_id": False   # Should NOT be replaced
            }
        },
        
        # Environment variables with placeholderConfig
        "environmentVariables": {
            "GLOBAL_API_KEY": "global_secret_key",
            "APP_NAME": "MyApp"
        },
        "environmentVariablesPlaceholders": {
            "GLOBAL_API_KEY": True,  # Should be replaced
            "APP_NAME": False        # Should NOT be replaced
        }
    }
    
    # Apply placeholder replacements
    sanitized_config = library_service._sanitize_config_for_public(test_config)
    
    print("\n🔒 Sanitization completed successfully")
    
    # Verify replacements
    print("\n✅ Verification Results:")
    
    # Should be replaced
    expected_replacements = [
        ("toolConfigurations.slack.envVars.SLACK_BOT_TOKEN", "your_slack_bot_token_here"),
        ("toolConfigurations.email.envVars.EMAIL_PASSWORD", "your_email_password_here"),
        ("mcp.clients[0].url", "your_url_here"),
        ("mcp.clients[0].token", "your_token_here"),
        ("customTools[0].api_key", "your_api_key_here"),
        ("memory.api_key", "your_api_key_here"),
        ("environmentVariables.GLOBAL_API_KEY", "your_global_api_key_here")
    ]
    
    # Should NOT be replaced
    expected_preserved = [
        ("toolConfigurations.slack.envVars.SLACK_CHANNEL", "#general"),
        ("toolConfigurations.email.envVars.EMAIL_SERVER", "smtp.gmail.com"),
        ("mcp.clients[0].command", "run_command"),
        ("customTools[0].endpoint", "https://tool.example.com"),
        ("memory.memory_id", "user_memory_123"),
        ("environmentVariables.APP_NAME", "MyApp")
    ]
    
    all_passed = True
    
    for path, expected in expected_replacements:
        actual = get_nested_value(sanitized_config, path)
        if actual == expected:
            print(f"  ✅ {path}: REPLACED correctly")
        else:
            print(f"  ❌ {path}: Expected '{expected}', got '{actual}'")
            all_passed = False
    
    for path, expected in expected_preserved:
        actual = get_nested_value(sanitized_config, path)
        if actual == expected:
            print(f"  ✅ {path}: PRESERVED correctly")
        else:
            print(f"  ❌ {path}: Expected '{expected}', got '{actual}'")
            all_passed = False
    
    print(f"\n🎯 Overall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    
    if all_passed:
        print("\n📝 Summary:")
        print("  • Unified placeholder system working correctly")
        print("  • Values marked as placeholders are replaced")
        print("  • Values NOT marked as placeholders are preserved")
        print("  • Consistent placeholder format: your_{field}_here")
    
    return all_passed

def get_nested_value(config, path):
    """Get a nested value from config using dot notation path"""
    keys = path.split('.')
    value = config
    
    for key in keys:
        if '[' in key and ']' in key:
            # Handle array access like "clients[0]"
            array_key = key.split('[')[0]
            index = int(key.split('[')[1].split(']')[0])
            value = value[array_key][index]
        else:
            value = value[key]
    
    return value

if __name__ == "__main__":
    test_placeholder_replacements()

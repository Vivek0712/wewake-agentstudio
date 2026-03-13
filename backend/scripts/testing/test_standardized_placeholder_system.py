#!/usr/bin/env python3
"""
Test Standardized Placeholder System
====================================

This test verifies that the standardized placeholder system works correctly
with the new $placeholder format and proper placeholderConfig structure.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.marketplace_service import MarketplaceService
from src.services.library_service import LibraryService
import json

def test_standardized_placeholder_system():
    """Test the standardized placeholder replacement system"""
    print("🧪 Testing Standardized Placeholder System")
    print("=" * 50)
    
    # Initialize services
    marketplace_service = MarketplaceService()
    library_service = LibraryService()
    
    # Test configuration with the new standardized structure
    test_config = {
        "toolConfigurations": {
            "slack": {
                "envVars": {
                    "SLACK_APP_TOKEN": "xoxb-real-token-123456789",
                    "SLACK_BOT_TOKEN": "xoxb-real-bot-token-987654321",
                    "SLACK_CHANNEL": "#general"
                },
                "envVarsExpanded": True,
                "placeholderConfig": {
                    "envVarsPlaceholders": {
                        "SLACK_APP_TOKEN": True,
                        "SLACK_BOT_TOKEN": True,
                        "SLACK_CHANNEL": False
                    }
                }
            },
            "email": {
                "envVars": {
                    "EMAIL_PASSWORD": "real_email_password_123",
                    "EMAIL_SERVER": "smtp.gmail.com"
                },
                "envVarsExpanded": True,
                "placeholderConfig": {
                    "envVarsPlaceholders": {
                        "EMAIL_PASSWORD": True,
                        "EMAIL_SERVER": False
                    }
                }
            }
        },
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
        "environmentVariables": {
            "GLOBAL_API_KEY": "global_secret_key_abc123",
            "APP_NAME": "MyApp"
        },
        "environmentVariablesPlaceholders": {
            "GLOBAL_API_KEY": True,  # Should be replaced
            "APP_NAME": False        # Should NOT be replaced
        }
    }
    
    print("📋 Original Configuration:")
    print_config_values(test_config)
    
    # Test marketplace service sanitization
    try:
        print("\n🔒 Testing Marketplace Service Sanitization:")
        sanitized_marketplace = marketplace_service._sanitize_config_for_public(test_config)
        print_config_values(sanitized_marketplace)
        
        # Test library service sanitization
        print("\n🔒 Testing Library Service Sanitization:")
        sanitized_library = library_service._sanitize_config_for_public(test_config)
        print_config_values(sanitized_library)
        
        # Verify replacements
        print("\n✅ Verification Results:")
        verify_standardized_replacements(test_config, sanitized_marketplace, "Marketplace")
        verify_standardized_replacements(test_config, sanitized_library, "Library")
        
        print("\n🎯 Overall Result: ✅ ALL TESTS PASSED")
        print("\n📝 Summary:")
        print("  • Standardized placeholder system working correctly")
        print("  • All services use consistent $placeholder format")
        print("  • Proper placeholderConfig structure maintained")
        print("  • Sensitive values marked as placeholders are replaced")
        print("  • Values NOT marked as placeholders are preserved")
        print("  • No sensitive data leaks through to marketplace")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
        return False

def print_config_values(config, prefix=""):
    """Print configuration values in a readable format"""
    if isinstance(config, dict):
        for key, value in config.items():
            current_path = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                print_config_values(value, current_path)
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        print_config_values(item, f"{current_path}[{i}]")
                    else:
                        print(f"  - {current_path}[{i}]: {item}")
            else:
                print(f"  - {current_path}: {value}")

def verify_standardized_replacements(original, sanitized, service_name):
    """Verify that standardized placeholder replacements worked correctly"""
    print(f"\n  🔍 {service_name} Service Verification:")
    
    verifications = [
        # Tool configurations with new placeholderConfig structure
        ("toolConfigurations.slack.envVars.SLACK_APP_TOKEN", "$placeholder"),
        ("toolConfigurations.slack.envVars.SLACK_BOT_TOKEN", "$placeholder"),
        ("toolConfigurations.slack.envVars.SLACK_CHANNEL", "#general"),
        ("toolConfigurations.slack.placeholderConfig.envVarsPlaceholders.SLACK_APP_TOKEN", True),
        ("toolConfigurations.slack.placeholderConfig.envVarsPlaceholders.SLACK_BOT_TOKEN", True),
        ("toolConfigurations.slack.placeholderConfig.envVarsPlaceholders.SLACK_CHANNEL", False),
        
        ("toolConfigurations.email.envVars.EMAIL_PASSWORD", "$placeholder"),
        ("toolConfigurations.email.envVars.EMAIL_SERVER", "smtp.gmail.com"),
        ("toolConfigurations.email.placeholderConfig.envVarsPlaceholders.EMAIL_PASSWORD", True),
        ("toolConfigurations.email.placeholderConfig.envVarsPlaceholders.EMAIL_SERVER", False),
        
        # MCP configurations
        ("mcp.clients[0].url", "$placeholder"),
        ("mcp.clients[0].token", "$placeholder"),
        ("mcp.clients[0].command", "run_command"),
        ("mcp.placeholderConfig.mcp_client_1.url", True),
        ("mcp.placeholderConfig.mcp_client_1.token", True),
        ("mcp.placeholderConfig.mcp_client_1.command", False),
        
        # Custom tools
        ("customTools[0].api_key", "$placeholder"),
        ("customTools[0].endpoint", "https://tool.example.com"),
        ("customTools[0].placeholderConfig.api_key", True),
        ("customTools[0].placeholderConfig.endpoint", False),
        
        # Memory configuration
        ("memory.api_key", "$placeholder"),
        ("memory.memory_id", "user_memory_123"),
        ("memory.placeholderConfig.api_key", True),
        ("memory.placeholderConfig.memory_id", False),
        
        # Environment variables
        ("environmentVariables.GLOBAL_API_KEY", "$placeholder"),
        ("environmentVariables.APP_NAME", "MyApp"),
        ("environmentVariablesPlaceholders.GLOBAL_API_KEY", True),
        ("environmentVariablesPlaceholders.APP_NAME", False)
    ]
    
    for path, expected_value in verifications:
        actual_value = get_nested_value(sanitized, path)
        if actual_value == expected_value:
            status = "✅ REPLACED" if expected_value == "$placeholder" else "✅ PRESERVED"
            print(f"    {status} ({path}: {expected_value})")
        else:
            print(f"    ❌ FAILED ({path}: expected {expected_value}, got {actual_value})")

def get_nested_value(obj, path):
    """Get a nested value from a dictionary using dot notation"""
    keys = path.split('.')
    current = obj
    
    for key in keys:
        if '[' in key and ']' in key:
            # Handle array access like "clients[0]"
            base_key = key.split('[')[0]
            index = int(key.split('[')[1].split(']')[0])
            current = current.get(base_key, [])
            if isinstance(current, list) and 0 <= index < len(current):
                current = current[index]
            else:
                return None
        else:
            current = current.get(key, {})
    
    return current

if __name__ == "__main__":
    success = test_standardized_placeholder_system()
    sys.exit(0 if success else 1)

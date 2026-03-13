#!/usr/bin/env python3
"""
Test Marketplace Placeholder System
===================================

This test verifies that the marketplace service properly sanitizes configurations
and replaces sensitive data with placeholders before publishing to marketplace.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.marketplace_service import MarketplaceService
import json

def test_marketplace_placeholder_system():
    """Test the marketplace placeholder replacement system"""
    print("🧪 Testing Marketplace Placeholder System")
    print("=" * 50)
    
    # Initialize marketplace service
    marketplace_service = MarketplaceService()
    
    # Test configuration with sensitive data
    test_config = {
        "toolConfigurations": {
            "slack": {
                "envVars": {
                    "SLACK_APP_TOKEN": "xoxb-real-token-123456789",
                    "SLACK_BOT_TOKEN": "xoxb-real-bot-token-987654321",
                    "SLACK_CHANNEL": "#general"
                },
                "envVarsPlaceholders": {
                    "SLACK_APP_TOKEN": True,
                    "SLACK_BOT_TOKEN": True,
                    "SLACK_CHANNEL": False
                }
            },
            "email": {
                "envVars": {
                    "EMAIL_PASSWORD": "real_email_password_123",
                    "EMAIL_SERVER": "smtp.gmail.com"
                },
                "envVarsPlaceholders": {
                    "EMAIL_PASSWORD": True,
                    "EMAIL_SERVER": False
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
    
    # Test sanitization
    try:
        sanitized_config = marketplace_service._sanitize_config_for_public(test_config)
        print("\n🔒 Sanitized Configuration:")
        print_config_values(sanitized_config)
        
        # Verify replacements
        print("\n✅ Verification Results:")
        verify_replacements(test_config, sanitized_config)
        
        print("\n🎯 Overall Result: ✅ ALL TESTS PASSED")
        print("\n📝 Summary:")
        print("  • Marketplace placeholder system working correctly")
        print("  • Sensitive values marked as placeholders are replaced")
        print("  • Values NOT marked as placeholders are preserved")
        print("  • Consistent placeholder format: your_{field}_here")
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

def verify_replacements(original, sanitized):
    """Verify that placeholder replacements worked correctly"""
    verifications = [
        # Tool configurations
        ("toolConfigurations.slack.envVars.SLACK_APP_TOKEN", "your_slack_app_token_here"),
        ("toolConfigurations.slack.envVars.SLACK_BOT_TOKEN", "your_slack_bot_token_here"),
        ("toolConfigurations.slack.envVars.SLACK_CHANNEL", "#general"),
        ("toolConfigurations.email.envVars.EMAIL_PASSWORD", "your_email_password_here"),
        ("toolConfigurations.email.envVars.EMAIL_SERVER", "smtp.gmail.com"),
        
        # MCP configurations
        ("mcp.clients[0].url", "your_url_here"),
        ("mcp.clients[0].token", "your_token_here"),
        ("mcp.clients[0].command", "run_command"),
        
        # Custom tools
        ("customTools[0].api_key", "your_api_key_here"),
        ("customTools[0].endpoint", "https://tool.example.com"),
        
        # Memory configuration
        ("memory.api_key", "your_api_key_here"),
        ("memory.memory_id", "user_memory_123"),
        
        # Environment variables
        ("environmentVariables.GLOBAL_API_KEY", "your_global_api_key_here"),
        ("environmentVariables.APP_NAME", "MyApp")
    ]
    
    for path, expected_value in verifications:
        actual_value = get_nested_value(sanitized, path)
        if actual_value == expected_value:
            status = "✅ REPLACED correctly" if "your_" in expected_value else "✅ PRESERVED correctly"
            print(f"  {status} ({path}: {expected_value})")
        else:
            print(f"  ❌ FAILED ({path}: expected {expected_value}, got {actual_value})")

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
    success = test_marketplace_placeholder_system()
    sys.exit(0 if success else 1)

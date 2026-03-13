#!/usr/bin/env python3

"""
Test script to verify the sanitization fix for sensitive configuration data.
This script tests that sensitive environment variables and tokens are properly
replaced with placeholders when publishing to marketplace.
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.services.marketplace_service import MarketplaceService
from src.services.library_service import LibraryService

def test_sanitization_fix():
    """Test the sanitization fix for sensitive configuration data"""
    
    print("🔒 Testing Configuration Sanitization Fix")
    print("=" * 60)
    
    # Initialize services
    marketplace_service = MarketplaceService()
    library_service = LibraryService()
    
    # Test configuration with Slack environment variables
    test_config = {
        "toolConfigurations": {
            "slack": {
                "envVars": {
                    "SLACK_APP_TOKEN": "xoxb-real-token-123456789",
                    "SLACK_BOT_TOKEN": "xoxb-real-bot-token-987654321",
                    "SLACK_CHANNEL": "#general"
                },
                "envVarsExpanded": True,
                "envVarsPlaceholders": {
                    "SLACK_APP_TOKEN": True,
                    "SLACK_BOT_TOKEN": True,
                    "SLACK_CHANNEL": False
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
                    "token": "secret_token_123"
                }
            ],
            "placeholderConfig": {
                "mcp_client_1": {
                    "url": True,
                    "token": True
                }
            }
        }
    }
    
    print("📋 Testing configuration sanitization...")
    
    # Test marketplace service sanitization
    print("\n🔒 Testing Marketplace Service Sanitization:")
    try:
        sanitized_marketplace = marketplace_service._sanitize_config_for_public(test_config)
        
        print("\n📊 Sanitization completed successfully")
        
        # Check specific values
        slack_config = sanitized_marketplace.get('toolConfigurations', {}).get('slack', {})
        slack_env_vars = slack_config.get('envVars', {})
        
        print("\n✅ Verification Results:")
        
        # Check MCP values
        mcp_config = sanitized_marketplace.get('mcp', {})
        mcp_clients = mcp_config.get('clients', [])
        if mcp_clients:
            client = mcp_clients[0]
            print(f"  MCP URL: {client.get('url')} (should be $placeholder)")
            print(f"  MCP Token: {client.get('token')} (should be $placeholder)")
        
        # Verify results
        success = True
        if slack_env_vars.get('SLACK_APP_TOKEN') != "$placeholder":
            print("  ❌ SLACK_APP_TOKEN not sanitized correctly")
            success = False
        if slack_env_vars.get('SLACK_BOT_TOKEN') != "$placeholder":
            print("  ❌ SLACK_BOT_TOKEN not sanitized correctly")
            success = False
        if slack_env_vars.get('SLACK_CHANNEL') != "#general":
            print("  ❌ SLACK_CHANNEL should not be sanitized")
            success = False
        if mcp_clients and client.get('url') != "$placeholder":
            print("  ❌ MCP URL not sanitized correctly")
            success = False
        if mcp_clients and client.get('token') != "$placeholder":
            print("  ❌ MCP Token not sanitized correctly")
            success = False
        
        if success:
            print("\n🎯 All tests passed! Sanitization fix is working correctly.")
        else:
            print("\n❌ Some tests failed. Sanitization fix needs more work.")
        
        return success
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_sanitization_fix()
    sys.exit(0 if success else 1)

"""
Configuration settings for WeWake Agent Studio Backend

This module contains all configuration settings for the application,
including AWS, database, and application-specific settings.
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    
    # Guest User Configuration (Name and Email only - no authentication)
    GUEST_USER_MODE = True
    
    # Database Configuration
    DATABASE_ENV = os.getenv('DATABASE_ENV', 'development')
    DYNAMODB_TABLE_PREFIX = f"{DATABASE_ENV}-"
    
    # Application Configuration
    APP_NAME = "WeWake Agent Studio"
    APP_VERSION = "2.0.0"
    API_VERSION = "v1"
    
    # CORS Configuration
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:3001",
        "https://your-domain.com"  # Add your production domain
    ]
    
    # Rate Limiting Configuration
    RATE_LIMIT_ENABLED = True
    RATE_LIMIT_DEFAULT = "100 per hour"
    
    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """Validate configuration and return status"""
        issues = []
        
        # Check AWS credentials (if not using IAM roles)
        if not cls.AWS_ACCESS_KEY_ID and not cls.AWS_SECRET_ACCESS_KEY:
            issues.append("AWS credentials not configured (consider using IAM roles or setting AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY)")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "config": {
                "app_name": cls.APP_NAME,
                "app_version": cls.APP_VERSION,
                "flask_env": cls.FLASK_ENV,
                "aws_region": cls.AWS_REGION,
                "database_env": cls.DATABASE_ENV,
                "guest_user_mode": cls.GUEST_USER_MODE
            }
        }

class DevelopmentConfig(Config):
    """Development configuration"""
    FLASK_DEBUG = True
    DYNAMODB_TABLE_PREFIX = "dev-"

class ProductionConfig(Config):
    """Production configuration"""
    FLASK_DEBUG = False
    RATE_LIMIT_DEFAULT = "1000 per hour"
    DYNAMODB_TABLE_PREFIX = "prod-"
    
    # Override CORS origins for production
    CORS_ORIGINS = [
        "https://your-production-domain.com"
    ]

class TestingConfig(Config):
    """Testing configuration"""
    FLASK_DEBUG = True
    TESTING = True
    DYNAMODB_TABLE_PREFIX = "test-"

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name: str = None) -> Config:
    """Get configuration based on environment"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    return config.get(config_name, DevelopmentConfig) 
#!/usr/bin/env python3
"""
Script to create sample workflows for testing the WeWake Agent Studio dashboard.
This helps test different workflow statuses and user scenarios.
"""

import os
import sys
import boto3
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.dynamodb_service import DynamoDBService

# Load environment variables
load_dotenv()

def create_sample_workflows():
    """Create sample workflows for testing"""
    
    # Initialize DynamoDB service
    try:
        dynamodb_service = DynamoDBService()
        print("✅ Connected to DynamoDB")
    except Exception as e:
        print(f"❌ Failed to connect to DynamoDB: {e}")
        return False
    
    # Sample user ID (you can get this from user-leads table or use a test ID)
    sample_user_id = "test-user-123"  # Replace with actual user ID if needed
    
    # Sample workflows data
    sample_workflows = [
        {
            'name': 'Customer Support Chatbot',
            'description': 'AI-powered chatbot for handling customer inquiries and support tickets',
            'status': 'published',
            'configuration': {
                'flowType': 'CHATBOT',
                'topology': 'LINEAR',
                'agents': [
                    {
                        'id': 'agent-1',
                        'name': 'Intent Classifier',
                        'type': 'classification',
                        'model': 'claude-3-haiku'
                    },
                    {
                        'id': 'agent-2', 
                        'name': 'Response Generator',
                        'type': 'generation',
                        'model': 'claude-3-sonnet'
                    }
                ],
                'connections': [
                    {'from': 'agent-1', 'to': 'agent-2'}
                ],
                'settings': {
                    'timeout': 30,
                    'retries': 3
                }
            }
        },
        {
            'name': 'Data Analysis Pipeline',
            'description': 'Automated data processing and analysis workflow for business insights',
            'status': 'draft',
            'configuration': {
                'flowType': 'DATA_PROCESSING',
                'topology': 'SEQUENTIAL',
                'agents': [
                    {
                        'id': 'agent-1',
                        'name': 'Data Ingestion',
                        'type': 'data_ingestion'
                    },
                    {
                        'id': 'agent-2',
                        'name': 'Data Cleaning',
                        'type': 'data_cleaning'
                    }
                ],
                'connections': [
                    {'from': 'agent-1', 'to': 'agent-2'}
                ],
                'settings': {}
            }
        },
        {
            'name': 'Content Moderation System',
            'description': 'Multi-agent system for moderating user-generated content',
            'status': 'private',
            'configuration': {
                'flowType': 'CONTENT_MODERATION',
                'topology': 'PARALLEL',
                'agents': [
                    {
                        'id': 'agent-1',
                        'name': 'Text Analyzer',
                        'type': 'text_analysis'
                    },
                    {
                        'id': 'agent-2',
                        'name': 'Image Analyzer',
                        'type': 'image_analysis'
                    },
                    {
                        'id': 'agent-3',
                        'name': 'Decision Engine',
                        'type': 'decision_making'
                    }
                ],
                'connections': [
                    {'from': 'agent-1', 'to': 'agent-3'},
                    {'from': 'agent-2', 'to': 'agent-3'}
                ],
                'settings': {
                    'confidence_threshold': 0.8
                }
            }
        },
        {
            'name': 'E-commerce Recommendation Engine',
            'description': 'Personalized product recommendations based on user behavior and preferences',
            'status': 'published',
            'configuration': {
                'flowType': 'RECOMMENDATION',
                'topology': 'HIERARCHICAL',
                'agents': [
                    {
                        'id': 'agent-1',
                        'name': 'User Profiler',
                        'type': 'user_analysis'
                    },
                    {
                        'id': 'agent-2',
                        'name': 'Product Matcher',
                        'type': 'matching'
                    }
                ],
                'connections': [
                    {'from': 'agent-1', 'to': 'agent-2'}
                ],
                'settings': {
                    'max_recommendations': 10
                }
            }
        },
        {
            'name': 'Social Media Analytics',
            'description': 'Automated sentiment analysis and trend detection for social media posts',
            'status': 'draft',
            'configuration': {
                'flowType': 'ANALYTICS',
                'topology': 'LINEAR',
                'agents': [
                    {
                        'id': 'agent-1',
                        'name': 'Data Collector',
                        'type': 'data_collection'
                    },
                    {
                        'id': 'agent-2',
                        'name': 'Sentiment Analyzer',
                        'type': 'sentiment_analysis'
                    }
                ],
                'connections': [
                    {'from': 'agent-1', 'to': 'agent-2'}
                ],
                'settings': {}
            }
        }
    ]
    
    created_count = 0
    
    print("=" * 60)
    
    for workflow_data in sample_workflows:
        try:
            result = dynamodb_service.create_workflow(sample_user_id, workflow_data)
            if result['success']:
                created_count += 1
                status_emoji = {"draft": "📝", "private": "🔒", "published": "🌟"}.get(workflow_data['status'], "❓")
                print(f"✅ {status_emoji} {workflow_data['name']} ({workflow_data['status']})")
            else:
                print(f"❌ Failed to create {workflow_data['name']}: {result['error']}")
        except Exception as e:
            print(f"❌ Error creating {workflow_data['name']}: {e}")
    
    print("=" * 60)
    print(f"🎉 Successfully created {created_count}/{len(sample_workflows)} sample workflows!")
    
    # List created workflows to verify
    try:
        result = dynamodb_service.list_workflows(sample_user_id)
        if result['success']:
            workflows = result['data']
            print(f"Found {len(workflows)} workflows:")
            for wf in workflows:
                status_emoji = {"draft": "📝", "private": "🔒", "published": "🌟"}.get(wf.get('status'), "❓")
                print(f"  {status_emoji} {wf.get('name')} - {wf.get('status')} - {wf.get('workflow_id')}")
        else:
            print(f"❌ Failed to list workflows: {result['error']}")
    except Exception as e:
        print(f"❌ Error listing workflows: {e}")
    
    return created_count > 0

if __name__ == "__main__":
    print("🚀 WeWake Agent Studio - Sample Workflow Creator")
    print("Creating sample workflows for testing the dashboard...")
    
    success = create_sample_workflows()
    
    if success:
        print(f"\n✅ Setup complete! You can now test the workflow dashboard.")
        print(f"    for testing with real authentication.")
    else:
        print(f"\n❌ Setup failed. Please check your DynamoDB configuration.")
        sys.exit(1) 
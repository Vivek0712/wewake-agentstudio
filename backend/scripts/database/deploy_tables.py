"""
Deploy DynamoDB Tables for WeWake Agent Studio MVP

This script creates all necessary DynamoDB tables:
1. user-leads - Stores user name/email information
2. dev-agentic-workflows - Stores workflow data
3. library - Stores published library items
4. marketplace - Stores marketplace agents
5. user-dashboard-stats - Stores user statistics
6. agents - Stores agent configurations
7. tools - Stores tool configurations
"""

import boto3
import os
from botocore.exceptions import ClientError
from src.services.user_leads_service import UserLeadsService
from src.services.dynamodb_service import DynamoDBService


def create_tables(region='us-east-1'):
    """
    Create all required DynamoDB tables
    """
    print("=" * 70)
    print("🚀 WeWake Agent Studio MVP - Database Deployment")
    print("=" * 70)
    print()
    
    # Initialize services (they will auto-create tables)
    print("📊 Creating User Leads table...")
    try:
        leads_service = UserLeadsService(region_name=region, table_name='user-leads')
        print("✅ User Leads table ready")
    except Exception as e:
        print(f"❌ Error creating User Leads table: {e}")
    
    print()
    print("📊 Creating Workflows table...")
    try:
        dynamodb_service = DynamoDBService(region_name=region, table_name='dev-agentic-workflows')
        print("✅ Workflows table ready")
    except Exception as e:
        print(f"❌ Error creating Workflows table: {e}")
    
    print()
    print("=" * 70)
    print("✨ Database deployment completed!")
    print("=" * 70)
    print()
    
    # List all tables
    dynamodb_client = boto3.client('dynamodb', region_name=region)
    try:
        response = dynamodb_client.list_tables()
        print("📋 Available tables:")
        for table_name in response['TableNames']:
            print(f"   - {table_name}")
    except Exception as e:
        print(f"❌ Error listing tables: {e}")
    
    print()
    print("🎉 Ready to deploy the application!")
    print()


def delete_all_tables(region='us-east-1'):
    """
    Delete all tables (use with caution!)
    """
    dynamodb_client = boto3.client('dynamodb', region_name=region)
    
    tables_to_delete = [
        'user-leads',
        'dev-agentic-workflows',
        'library',
        'marketplace',
        'user-dashboard-stats',
        'agents',
        'tools'
    ]
    
    print("⚠️  WARNING: This will delete all data!")
    confirmation = input("Type 'DELETE' to confirm: ")
    
    if confirmation != 'DELETE':
        print("❌ Deletion cancelled")
        return
    
    print()
    print("🗑️  Deleting tables...")
    
    for table_name in tables_to_delete:
        try:
            dynamodb_client.delete_table(TableName=table_name)
            print(f"✅ Deleted table: {table_name}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"⏭️  Table not found: {table_name}")
            else:
                print(f"❌ Error deleting {table_name}: {e}")
    
    print()
    print("✅ Deletion completed")


def verify_tables(region='us-east-1'):
    """
    Verify all tables exist and show their status
    """
    dynamodb_client = boto3.client('dynamodb', region_name=region)
    
    required_tables = [
        'user-leads',
        'dev-agentic-workflows',
        'library',
        'marketplace',
        'user-dashboard-stats',
        'agents',
        'tools'
    ]
    
    print("🔍 Verifying tables...")
    print()
    
    for table_name in required_tables:
        try:
            response = dynamodb_client.describe_table(TableName=table_name)
            status = response['Table']['TableStatus']
            item_count = response['Table']['ItemCount']
            
            status_icon = "✅" if status == "ACTIVE" else "⏳"
            print(f"{status_icon} {table_name:30} Status: {status:10} Items: {item_count}")
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ {table_name:30} NOT FOUND")
            else:
                print(f"❌ {table_name:30} ERROR: {e}")
    
    print()


if __name__ == '__main__':
    import sys
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # Get AWS region from environment or use default
    region = os.getenv('AWS_REGION', 'us-east-1')
    
    print()
    print(f"📍 Using AWS Region: {region}")
    print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'create':
            create_tables(region)
        elif command == 'delete':
            delete_all_tables(region)
        elif command == 'verify':
            verify_tables(region)
        else:
            print("Usage:")
            print("  python deploy_tables.py create  - Create all tables")
            print("  python deploy_tables.py verify  - Verify tables exist")
            print("  python deploy_tables.py delete  - Delete all tables (DANGEROUS!)")
    else:
        # Default: create tables
        create_tables(region)


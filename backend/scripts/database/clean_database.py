#!/usr/bin/env python3
"""
Clean DynamoDB tables for fresh start
"""

import boto3
import os
from dotenv import load_dotenv
from botocore.exceptions import ClientError

# Load environment variables
load_dotenv()

def clean_table(table_name):
    """Clean all items from a DynamoDB table"""
    dynamodb = boto3.resource('dynamodb')
    
    try:
        table = dynamodb.Table(table_name)
        
        # Check if table exists
        try:
            table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                return True
            else:
                raise
        
        
        # Get table key schema
        key_schema = table.key_schema
        key_names = [key['AttributeName'] for key in key_schema]
        
        # Scan and delete all items
        response = table.scan()
        items = response.get('Items', [])
        
        if not items:
            return True
        
        print(f"📊 Found {len(items)} items to delete...")
        
        # Delete items in batches
        with table.batch_writer() as batch:
            for item in items:
                # Create key dict with only key attributes
                key_dict = {key_name: item[key_name] for key_name in key_names}
                batch.delete_item(Key=key_dict)
        
        # Handle pagination if needed
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items = response.get('Items', [])
            
            if items:
                print(f"📊 Found {len(items)} more items to delete...")
                with table.batch_writer() as batch:
                    for item in items:
                        key_dict = {key_name: item[key_name] for key_name in key_names}
                        batch.delete_item(Key=key_dict)
        
        return True
        
    except Exception as e:
        return False

def clean_all_tables():
    """Clean all application tables"""
    tables_to_clean = [
        'user_library',
        'marketplace_tools', 
        'agents',
        'workflows',
        'dev-agentic-workflows',
        'user-dashboard-stats',
        'tools'
    ]
    
    success_count = 0
    
    for table_name in tables_to_clean:
        print(f"\n{'='*50}")
        if clean_table(table_name):
            success_count += 1
    
    print(f"\n{'='*50}")
    print(f"🎯 Cleaned {success_count}/{len(tables_to_clean)} tables successfully!")
    
    return success_count == len(tables_to_clean)

def reset_sample_data():
    """Reset sample data in marketplace"""
    try:
        from src.services.marketplace_service import MarketplaceService
        
        print(f"\n{'='*50}")
        print("🔄 Resetting sample marketplace data...")
        
        marketplace_service = MarketplaceService()
        marketplace_service._create_sample_tools()
        
        print("✅ Sample marketplace data created!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False

if __name__ == '__main__':
    print("🧹 Starting database cleanup...")
    
    # Clean all tables
    if clean_all_tables():
        print("\n🎉 Database cleanup completed successfully!")
        
        # Ask if user wants to reset sample data
        reset_samples = input("\n❓ Do you want to reset sample marketplace data? (y/N): ").lower().strip()
        if reset_samples in ['y', 'yes']:
            reset_sample_data()
    else:
        print("\n❌ Database cleanup completed with errors!")
        exit(1)
    
    print("\n✅ All done! Your database is now clean and ready to use.")

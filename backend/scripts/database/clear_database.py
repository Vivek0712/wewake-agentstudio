#!/usr/bin/env python3
"""
Script to clear all data from DynamoDB tables
"""

import boto3
from botocore.exceptions import ClientError

def clear_table(table_name, key_schema):
    """Clear all items from a DynamoDB table"""
    
    try:
        # Initialize DynamoDB client
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        table = dynamodb.Table(table_name)
        
        # Get the key attributes
        hash_key = None
        range_key = None
        for key in key_schema:
            if key['KeyType'] == 'HASH':
                hash_key = key['AttributeName']
            elif key['KeyType'] == 'RANGE':
                range_key = key['AttributeName']
        
        # Scan the table to get all items
        response = table.scan()
        items = response.get('Items', [])
        
        if not items:
            return True
        
        print(f"  📊 Found {len(items)} items to delete")
        
        # Delete items in batches
        deleted_count = 0
        with table.batch_writer() as batch:
            for item in items:
                # Prepare the key for deletion
                key = {hash_key: item[hash_key]}
                if range_key:
                    key[range_key] = item[range_key]
                
                batch.delete_item(Key=key)
                deleted_count += 1
        
        return True
        
    except ClientError as e:
        return False

def clear_all_tables():
    """Clear all tables in the database"""
    print("🧹 Starting database cleanup...")
    
    # Define tables and their key schemas
    tables = {
        'dev-agentic-workflows': [
            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
            {'AttributeName': 'workflow_id', 'KeyType': 'RANGE'}
        ],
        'user_library': [
            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
            {'AttributeName': 'item_id', 'KeyType': 'RANGE'}
        ],
        'user_marketplace': [
            {'AttributeName': 'user_id', 'KeyType': 'HASH'},
            {'AttributeName': 'item_id', 'KeyType': 'RANGE'}
        ],
        'user-dashboard-stats': [
            {'AttributeName': 'user_id', 'KeyType': 'HASH'}
        ],
        'agents': [
            {'AttributeName': 'id', 'KeyType': 'HASH'}
        ],
        'tools': [
            {'AttributeName': 'id', 'KeyType': 'HASH'}
        ]
    }
    
    success_count = 0
    total_tables = len(tables)
    
    for table_name, key_schema in tables.items():
        if clear_table(table_name, key_schema):
            success_count += 1
    
    print(f"\n📊 Database cleanup completed:")
    print(f"  ✅ Successfully cleared: {success_count}/{total_tables} tables")
    
    if success_count == total_tables:
        print("🎉 All tables cleared successfully!")
    else:
        print("⚠️ Some tables may not have been cleared completely")

if __name__ == "__main__":
    # Confirm before proceeding
    print("⚠️ WARNING: This will delete ALL data from the database!")
    print("This action cannot be undone.")
    
    response = input("Are you sure you want to continue? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        clear_all_tables()
    else:
        print("❌ Database cleanup cancelled.")

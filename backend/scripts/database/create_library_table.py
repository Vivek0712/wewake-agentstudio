#!/usr/bin/env python3
"""
Create DynamoDB table for user library functionality
"""

import boto3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_library_table():
    """Create the user library table"""
    dynamodb = boto3.resource('dynamodb')
    
    table_name = 'user_library'
    
    try:
        # Check if table already exists
        table = dynamodb.Table(table_name)
        table.load()
        return True
    except dynamodb.meta.client.exceptions.ResourceNotFoundException:
        pass  # Table doesn't exist, we'll create it
    
    try:
        # Create the table
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {
                    'AttributeName': 'user_id',
                    'KeyType': 'HASH'  # Partition key
                },
                {
                    'AttributeName': 'item_id',
                    'KeyType': 'RANGE'  # Sort key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'user_id',
                    'AttributeType': 'S'
                },
                {
                    'AttributeName': 'item_id',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        
        # Wait for the table to be created
        table.wait_until_exists()
        
        # Print table details
        print(f"📊 Table ARN: {table.table_arn}")
        print(f"📊 Table Status: {table.table_status}")
        
    except Exception as e:
        print(f"❌ Error creating table: {e}")
        return False
    
    return True

if __name__ == '__main__':
    print("🚀 Creating user library table...")
    success = create_library_table()
    if success:
        print("✅ Library table setup complete!")
    else:
        print("❌ Library table setup failed!")
        exit(1)

"""
User Leads Service for WeWake Agent Studio MVP
Collects and stores user information (name, email) without authentication
"""

import boto3
import uuid
from datetime import datetime, timezone
from botocore.exceptions import ClientError
from typing import Dict, Optional, List
from decimal import Decimal


class UserLeadsService:
    def __init__(self, region_name='us-east-1', table_name='user-leads'):
        """
        Initialize User Leads service for collecting user information
        """
        self.region_name = region_name
        self.table_name = table_name
        
        # Initialize boto3 clients
        self.dynamodb = boto3.resource('dynamodb', region_name=region_name)
        self.dynamodb_client = boto3.client('dynamodb', region_name=region_name)
        
        # Get or create table reference
        self.table = self.dynamodb.Table(table_name)
        
        # Ensure table exists
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """
        Create the DynamoDB table if it doesn't exist
        """
        try:
            # Check if table exists
            self.table.load()
            print(f"✅ User Leads table '{self.table_name}' found")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"📝 Creating User Leads table '{self.table_name}'...")
                self._create_table()
            else:
                raise e
    
    def _create_table(self):
        """
        Create the user leads table with proper schema
        
        Primary Key: user_id (UUID)
        GSI: email-index for quick email lookups
        """
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'user_id',
                        'KeyType': 'HASH'  # Partition key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'user_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'email',
                        'AttributeType': 'S'
                    }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'email-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'email',
                                'KeyType': 'HASH'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        },
                        'ProvisionedThroughput': {
                            'ReadCapacityUnits': 5,
                            'WriteCapacityUnits': 5
                        }
                    }
                ],
                ProvisionedThroughput={
                    'ReadCapacityUnits': 5,
                    'WriteCapacityUnits': 5
                },
                Tags=[
                    {
                        'Key': 'Environment',
                        'Value': 'MVP'
                    },
                    {
                        'Key': 'Purpose',
                        'Value': 'UserLeadsCollection'
                    }
                ]
            )
            
            # Wait for table to be created
            table.meta.client.get_waiter('table_exists').wait(TableName=self.table_name)
            print(f"✅ User Leads table '{self.table_name}' created successfully")
            
        except ClientError as e:
            print(f"❌ Error creating User Leads table: {e}")
            raise e
    
    def create_or_update_user(self, name: str, email: str) -> Dict:
        """
        Create a new user lead or update existing one
        
        Args:
            name: User's full name
            email: User's email address
        
        Returns:
            Dictionary with success status and user data
        """
        try:
            # Check if user with this email already exists
            existing_user = self.get_user_by_email(email)
            
            if existing_user:
                # Update existing user
                user_id = existing_user['user_id']
                timestamp = datetime.now(timezone.utc).isoformat()
                
                response = self.table.update_item(
                    Key={'user_id': user_id},
                    UpdateExpression='SET #name = :name, updated_at = :updated_at, visit_count = if_not_exists(visit_count, :zero) + :one',
                    ExpressionAttributeNames={
                        '#name': 'name'
                    },
                    ExpressionAttributeValues={
                        ':name': name,
                        ':updated_at': timestamp,
                        ':zero': 0,
                        ':one': 1
                    },
                    ReturnValues='ALL_NEW'
                )
                
                return {
                    'success': True,
                    'message': 'User updated successfully',
                    'user_id': user_id,
                    'data': response['Attributes']
                }
            else:
                # Create new user
                user_id = str(uuid.uuid4())
                timestamp = datetime.now(timezone.utc).isoformat()
                
                item = {
                    'user_id': user_id,
                    'name': name,
                    'email': email,
                    'created_at': timestamp,
                    'updated_at': timestamp,
                    'visit_count': 1,
                    'workflows_created': 0,
                    'status': 'lead'  # lead, registered, active
                }
                
                self.table.put_item(Item=item)
                
                return {
                    'success': True,
                    'message': 'User lead created successfully',
                    'user_id': user_id,
                    'data': item
                }
                
        except ClientError as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to create or update user lead'
            }
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """
        Get user by email address
        
        Args:
            email: User's email address
        
        Returns:
            User data if found, None otherwise
        """
        try:
            response = self.table.query(
                IndexName='email-index',
                KeyConditionExpression='email = :email',
                ExpressionAttributeValues={
                    ':email': email
                }
            )
            
            items = response.get('Items', [])
            return items[0] if items else None
            
        except ClientError as e:
            print(f"❌ Error querying user by email: {e}")
            return None
    
    def get_user_by_id(self, user_id: str) -> Dict:
        """
        Get user by user_id
        
        Args:
            user_id: User's unique identifier
        
        Returns:
            Dictionary with success status and user data
        """
        try:
            response = self.table.get_item(
                Key={'user_id': user_id}
            )
            
            if 'Item' in response:
                return {
                    'success': True,
                    'data': response['Item']
                }
            else:
                return {
                    'success': False,
                    'error': 'User not found'
                }
                
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def increment_workflow_count(self, user_id: str) -> Dict:
        """
        Increment the workflow count for a user
        
        Args:
            user_id: User's unique identifier
        
        Returns:
            Dictionary with success status
        """
        try:
            self.table.update_item(
                Key={'user_id': user_id},
                UpdateExpression='SET workflows_created = if_not_exists(workflows_created, :zero) + :one',
                ExpressionAttributeValues={
                    ':zero': 0,
                    ':one': 1
                }
            )
            
            return {
                'success': True,
                'message': 'Workflow count incremented'
            }
            
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_all_users(self, limit: int = 100) -> Dict:
        """
        List all user leads
        
        Args:
            limit: Maximum number of users to return
        
        Returns:
            Dictionary with success status and list of users
        """
        try:
            response = self.table.scan(Limit=limit)
            
            return {
                'success': True,
                'users': response.get('Items', []),
                'count': len(response.get('Items', []))
            }
            
        except ClientError as e:
            return {
                'success': False,
                'error': str(e),
                'users': [],
                'count': 0
            }
    
    def get_total_users(self) -> int:
        """
        Get total count of users in the system
        
        Returns:
            Total number of users
        """
        try:
            response = self.table.scan(Select='COUNT')
            return response.get('Count', 0)
        except ClientError as e:
            print(f"❌ Error getting total users: {e}")
            return 0


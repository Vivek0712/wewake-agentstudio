#!/usr/bin/env python3
"""
Script to fetch all email addresses from the user-leads DynamoDB table
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend', 'src'))

from services.user_leads_service import UserLeadsService

def fetch_all_emails():
    """Fetch all email addresses from user-leads table"""
    
    print("=" * 80)
    print("FETCHING ALL EMAIL ADDRESSES FROM USER-LEADS TABLE")
    print("=" * 80)
    print()
    
    # Initialize service
    leads_service = UserLeadsService()
    
    # Fetch all users
    try:
        response = leads_service.table.scan()
        users = response.get('Items', [])
        
        # Handle pagination
        while 'LastEvaluatedKey' in response:
            response = leads_service.table.scan(
                ExclusiveStartKey=response['LastEvaluatedKey']
            )
            users.extend(response.get('Items', []))
        
        print(f"Total users found: {len(users)}")
        print()
        
        if users:
            print("EMAIL ADDRESSES:")
            print("-" * 80)
            for idx, user in enumerate(users, 1):
                email = user.get('email', 'N/A')
                name = user.get('name', 'N/A')
                user_id = user.get('user_id', 'N/A')
                created_at = user.get('created_at', 'N/A')
                visit_count = user.get('visit_count', 0)
                workflows_created = user.get('workflows_created', 0)
                status = user.get('status', 'N/A')
                
                print(f"{idx}. {email}")
                print(f"   Name: {name}")
                print(f"   User ID: {user_id}")
                print(f"   Status: {status}")
                print(f"   Created: {created_at}")
                print(f"   Visits: {visit_count}, Workflows: {workflows_created}")
                print()
            
            # Also print just emails in a simple list
            print("\n" + "=" * 80)
            print("SIMPLE EMAIL LIST:")
            print("-" * 80)
            for user in users:
                print(user.get('email', 'N/A'))
        else:
            print("❌ No users found in the user-leads table")
            print("\nThis could mean:")
            print("  - The table exists but no users have registered yet")
            print("  - The table hasn't been created yet")
            print("  - There's a connection issue with DynamoDB")
            
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fetch_all_emails()



"""
Script to remove authentication decorators from API route files for MVP
"""

import os
import re

def remove_auth_decorators(file_path):
    """Remove @require_auth and @optional_auth decorators from a Python file"""
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    original_content = content
    
    # Remove import statements for auth
    content = re.sub(r'from \.\.\.auth\.cognito_auth import.*\n', '', content)
    content = re.sub(r'from \.\.auth\.cognito_auth import.*\n', '', content)
    
    # Remove @require_auth decorator
    content = re.sub(r'@require_auth\n', '', content)
    
    # Remove @optional_auth decorator
    content = re.sub(r'@optional_auth\n', '', content)
    
    # Replace current_user parameter in function definitions
    # Pattern: def function_name(current_user, other_params):
    content = re.sub(r'def (\w+)\(current_user,', r'def \1(', content)
    
    # Pattern: def function_name(current_user):
    content = re.sub(r'def (\w+)\(current_user\):', r'def \1():', content)
    
    # Replace user_id extraction from current_user
    content = re.sub(
        r"user_id = current_user\.get\('sub'\) or current_user\.get\('username'\)",
        "user_id = request.args.get('user_id', 'anonymous')",
        content
    )
    
    # Replace user_id from data
    content = content.replace(
        "user_id = current_user.get('sub') or current_user.get('username')",
        "user_id = request.args.get('user_id', request.json.get('user_id', 'anonymous') if request.json else 'anonymous')"
    )
    
    if content != original_content:
        # Backup original file
        backup_path = file_path + '.auth_backup'
        with open(backup_path, 'w') as f:
            f.write(original_content)
        print(f"✅ Backed up {file_path} to {backup_path}")
        
        # Write modified content
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"✅ Removed authentication from {file_path}")
        return True
    else:
        print(f"⏭️  No changes needed for {file_path}")
        return False

def main():
    """Remove auth decorators from all route files"""
    
    routes_dir = 'src/api/routes'
    
    if not os.path.exists(routes_dir):
        print(f"❌ Routes directory not found: {routes_dir}")
        return
    
    print("=" * 70)
    print("🔧 Removing Authentication from API Routes")
    print("=" * 70)
    print()
    
    route_files = [
        'agent_routes.py',
        'marketplace_routes.py',
        'dashboard_routes.py',
        'library_routes.py'
    ]
    
    modified_count = 0
    
    for filename in route_files:
        file_path = os.path.join(routes_dir, filename)
        
        if os.path.exists(file_path):
            print(f"📝 Processing {filename}...")
            if remove_auth_decorators(file_path):
                modified_count += 1
            print()
        else:
            print(f"⚠️  File not found: {file_path}")
            print()
    
    print("=" * 70)
    print(f"✨ Completed! Modified {modified_count} file(s)")
    print("=" * 70)
    print()
    print("Note: Original files backed up with .auth_backup extension")
    print()

if __name__ == '__main__':
    main()


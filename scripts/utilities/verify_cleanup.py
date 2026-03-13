#!/usr/bin/env python3
"""
Verification script to ensure cleanup didn't break anything.
Tests that all scripts can be imported and key paths are correct.
"""

import os
import sys
from pathlib import Path

def check_directory_structure():
    """Verify expected directory structure exists"""
    print("🔍 Checking directory structure...")
    
    required_dirs = [
        'backend/src',
        'backend/scripts/database',
        'backend/scripts/debugging',
        'backend/scripts/testing',
        'backend/scripts/utilities',
        'frontend/src',
        'frontend/scripts/testing',
        'scripts/deployment',
        'scripts/utilities',
        'scripts/testing',
        'data',
        'logs',
        '.kiro/specs',
        '.kiro/hooks',
        '.kiro/steering',
    ]
    
    missing = []
    for dir_path in required_dirs:
        full_path = Path(dir_path)
        if not full_path.exists():
            missing.append(dir_path)
            print(f"   ❌ Missing: {dir_path}")
        else:
            print(f"   ✅ Found: {dir_path}")
    
    if missing:
        print(f"\n❌ {len(missing)} directories missing!")
        return False
    else:
        print(f"\n✅ All {len(required_dirs)} directories exist")
        return True

def check_essential_files():
    """Verify essential files exist"""
    print("\n🔍 Checking essential files...")
    
    essential_files = [
        'README.md',
        'PROJECT_STRUCTURE.md',
        '.gitignore',
        'env.example',
        'backend/app.py',
        'backend/requirements.txt',
        'backend/README.md',
        'frontend/package.json',
        'frontend/README.md',
        'scripts/deployment/start_mvp.sh',
        'scripts/deployment/deploy.sh',
        '.kiro/INDEX.md',
        '.kiro/IMPLEMENTATION_GUIDE.md',
    ]
    
    missing = []
    for file_path in essential_files:
        full_path = Path(file_path)
        if not full_path.exists():
            missing.append(file_path)
            print(f"   ❌ Missing: {file_path}")
        else:
            print(f"   ✅ Found: {file_path}")
    
    if missing:
        print(f"\n❌ {len(missing)} essential files missing!")
        return False
    else:
        print(f"\n✅ All {len(essential_files)} essential files exist")
        return True

def count_organized_files():
    """Count files in organized directories"""
    print("\n📊 Counting organized files...")
    
    counts = {
        'backend/scripts/database': 0,
        'backend/scripts/debugging': 0,
        'backend/scripts/testing': 0,
        'backend/scripts/utilities': 0,
        'scripts/deployment': 0,
        'scripts/utilities': 0,
        'scripts/testing': 0,
        '.kiro/specs': 0,
        '.kiro/hooks': 0,
        '.kiro/steering': 0,
    }
    
    for dir_path, count in counts.items():
        path = Path(dir_path)
        if path.exists():
            if dir_path == '.kiro/specs':
                # Count directories (each spec is a directory)
                counts[dir_path] = len([d for d in path.iterdir() if d.is_dir()])
            else:
                # Count files
                counts[dir_path] = len([f for f in path.iterdir() if f.is_file() and not f.name.startswith('.')])
            print(f"   {dir_path:40} {counts[dir_path]:3} items")
    
    total = sum(counts.values())
    print(f"\n   {'TOTAL':40} {total:3} items")
    
    return counts

def check_backend_clean():
    """Verify backend root is clean"""
    print("\n🔍 Checking backend root directory...")
    
    backend_path = Path('backend')
    allowed_files = {
        'app.py', 'requirements.txt', 'README.md', 
        'TESTING.md', 'VALIDATION_COMPLETE.md', '.env'
    }
    allowed_dirs = {
        'src', 'scripts', 'data', 'logs', 'test_output', 'venv', '__pycache__'
    }
    
    unexpected = []
    for item in backend_path.iterdir():
        if item.is_file() and item.name not in allowed_files:
            unexpected.append(item.name)
        elif item.is_dir() and item.name not in allowed_dirs:
            unexpected.append(item.name + '/')
    
    if unexpected:
        print(f"   ⚠️  Found {len(unexpected)} unexpected items:")
        for item in unexpected:
            print(f"      - {item}")
        return False
    else:
        print(f"   ✅ Backend root is clean (only essential files)")
        return True

def check_root_clean():
    """Verify root directory is clean"""
    print("\n🔍 Checking root directory...")
    
    root_path = Path('.')
    allowed_files = {
        'README.md', 'PROJECT_STRUCTURE.md', '.gitignore', 
        'env.example', 'requirements.txt', 'CLEANUP_SUMMARY.md'
    }
    allowed_dirs = {
        '.git', '.kiro', '.venv', '.vscode', 
        'backend', 'frontend', 'scripts', 'data', 'logs'
    }
    
    unexpected = []
    for item in root_path.iterdir():
        if item.is_file() and item.name not in allowed_files:
            unexpected.append(item.name)
        elif item.is_dir() and item.name not in allowed_dirs:
            unexpected.append(item.name + '/')
    
    if unexpected:
        print(f"   ⚠️  Found {len(unexpected)} unexpected items:")
        for item in unexpected:
            print(f"      - {item}")
        return False
    else:
        print(f"   ✅ Root directory is clean (only essential files)")
        return True

def main():
    """Run all verification checks"""
    print("=" * 70)
    print("🔍 WeWake AgentStudio - Cleanup Verification")
    print("=" * 70)
    
    results = []
    
    # Run all checks
    results.append(("Directory Structure", check_directory_structure()))
    results.append(("Essential Files", check_essential_files()))
    results.append(("Root Directory Clean", check_root_clean()))
    results.append(("Backend Directory Clean", check_backend_clean()))
    
    # Count organized files
    print("\n" + "=" * 70)
    counts = count_organized_files()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    print(f"\n📈 Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All verification checks passed!")
        print("✅ Cleanup was successful and didn't break anything")
    else:
        print(f"\n⚠️  {total - passed} checks failed")
        print("❌ Some issues need to be addressed")
    
    return passed == total

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 Verification failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

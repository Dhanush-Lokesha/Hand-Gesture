# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
View all registered users and their details
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auth.user_database import UserDatabase


def main():
    """Display all registered users"""
    print("\n" + "="*60)
    print("  REGISTERED USERS")
    print("="*60 + "\n")
    
    db = UserDatabase()
    users = db.get_all_users()
    
    if not users:
        print("No users registered yet.")
        return
    
    print(f"Total Users: {len(users)}\n")
    
    for username, user_data in users.items():
        print("-" * 60)
        print(f"Username: {username}")
        
        if isinstance(user_data, dict):
            # New format with full profile
            print(f"Full Name: {user_data.get('name', 'N/A')}")
            
            registered_at = user_data.get('registered_at')
            if registered_at:
                print(f"Registered: {registered_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            last_login = user_data.get('last_login')
            if last_login:
                print(f"Last Login: {last_login.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                print(f"Last Login: Never")
            
            encoding = user_data.get('face_encoding')
            if encoding is not None:
                print(f"Face Encoding: ✓ (128-d vector)")
            else:
                print(f"Face Encoding: ✗ Missing")
        else:
            # Old format - just encoding
            print(f"Full Name: {username}")
            print(f"Format: Legacy (encoding only)")
            print(f"Face Encoding: ✓ (128-d vector)")
        
        print()
    
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

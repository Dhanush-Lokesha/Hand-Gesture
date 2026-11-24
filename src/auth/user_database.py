# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
User database for storing face encodings
"""

import pickle
import os
from datetime import datetime
from config.settings import Config


class UserDatabase:
    """
    Simple file-based database for storing face encodings and user data.
    Uses pickle for serialization.
    
    User data structure:
    {
        'user_id': {
            'name': 'Full Name',
            'face_encoding': numpy.array (128-d),
            'registered_at': datetime,
            'last_login': datetime
        }
    }
    """
    
    def __init__(self):
        self.db_path = Config.FACE_ENCODINGS_PATH
        self._ensure_directory()
    
    def _ensure_directory(self):
        """Create directory if it doesn't exist"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def add_user(self, username, face_encoding, full_name=None):
        """
        Add or update user in database
        
        Args:
            username: User identifier (unique ID)
            face_encoding: 128-d numpy array
            full_name: User's full name (optional)
            
        Returns:
            bool: Success status
        """
        try:
            # Load existing data
            users = self.get_all_users()
            
            # Create user profile
            user_profile = {
                'name': full_name or username,
                'face_encoding': face_encoding,
                'registered_at': datetime.now(),
                'last_login': None
            }
            
            # Add/update user
            users[username] = user_profile
            
            # Save
            with open(self.db_path, 'wb') as f:
                pickle.dump(users, f)
            
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save user: {e}")
            return False
    
    def get_user(self, username):
        """
        Get user profile for specific user
        
        Args:
            username: User identifier
            
        Returns:
            User profile dict or None if not found
        """
        users = self.get_all_users()
        return users.get(username)
    
    def get_user_face_encoding(self, username):
        """
        Get face encoding for specific user
        
        Args:
            username: User identifier
            
        Returns:
            Face encoding or None if not found
        """
        user = self.get_user(username)
        if user:
            # Handle both old format (direct encoding) and new format (dict)
            if isinstance(user, dict):
                return user.get('face_encoding')
            else:
                # Old format - just the encoding
                return user
        return None
    
    def update_last_login(self, username):
        """
        Update last login timestamp for user
        
        Args:
            username: User identifier
            
        Returns:
            bool: Success status
        """
        try:
            users = self.get_all_users()
            if username in users and isinstance(users[username], dict):
                users[username]['last_login'] = datetime.now()
                with open(self.db_path, 'wb') as f:
                    pickle.dump(users, f)
                return True
            return False
        except Exception as e:
            print(f"[ERROR] Failed to update last login: {e}")
            return False
    
    def get_all_users(self):
        """
        Get all registered users
        
        Returns:
            Dictionary {username: user_profile_dict}
        """
        if not os.path.exists(self.db_path):
            return {}
        
        try:
            with open(self.db_path, 'rb') as f:
                users = pickle.load(f)
            return users
        except Exception as e:
            print(f"[ERROR] Failed to load users: {e}")
            return {}
    
    def list_users(self):
        """
        Get list of all registered usernames with their names
        
        Returns:
            List of tuples [(username, full_name), ...]
        """
        users = self.get_all_users()
        user_list = []
        for username, user_data in users.items():
            if isinstance(user_data, dict):
                name = user_data.get('name', username)
            else:
                name = username
            user_list.append((username, name))
        return user_list
    
    def remove_user(self, username):
        """
        Remove user from database
        
        Args:
            username: User identifier
            
        Returns:
            bool: Success status
        """
        try:
            users = self.get_all_users()
            
            if username not in users:
                return False
            
            del users[username]
            
            with open(self.db_path, 'wb') as f:
                pickle.dump(users, f)
            
            return True
        except Exception as e:
            print(f"[ERROR] Failed to remove user: {e}")
            return False
    
    def clear_all(self):
        """Delete all users (use with caution!)"""
        try:
            if os.path.exists(self.db_path):
                os.remove(self.db_path)
            return True
        except Exception as e:
            print(f"[ERROR] Failed to clear database: {e}")
            return False

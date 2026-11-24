# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Face authentication manager
"""

import time
from detection.face_detector import FaceDetector
from auth.user_database import UserDatabase
from config.settings import Config


class FaceAuthManager:
    """
    Manages face authentication flow:
    - User registration
    - Login verification
    - Failed attempt tracking
    """
    
    def __init__(self):
        self.face_detector = FaceDetector()
        self.user_db = UserDatabase()
        
        # Security tracking
        self.failed_attempts = 0
        self.lockout_until = 0
        
        # State
        self.is_authenticated = False
        self.current_user = None
        
    def is_locked_out(self):
        """Check if system is in lockout state"""
        if self.lockout_until > time.time():
            return True
        return False
    
    def get_lockout_remaining(self):
        """Get remaining lockout time in seconds"""
        remaining = max(0, self.lockout_until - time.time())
        return remaining
    
    def register_user(self, frame, username="User", full_name=None):
        """
        Register new user from frame
        
        Args:
            frame: Image containing face
            username: User identifier (unique ID)
            full_name: User's full name
            
        Returns:
            (success: bool, message: str)
        """
        # Detect face
        face_locations = self.face_detector.detect_faces(frame)
        
        if not face_locations:
            return False, "No face detected"
        
        if len(face_locations) > 1:
            return False, "Multiple faces detected. Please ensure only one person is visible."
        
        # Get face encoding
        face_encoding = self.face_detector.get_face_encoding(frame, face_locations[0])
        
        if face_encoding is None:
            return False, "Could not encode face"
        
        print(f"[REGISTER] Face encoding generated successfully (128-d vector)")
        
        # Save to database with name
        success = self.user_db.add_user(username, face_encoding, full_name)
        
        if success:
            display_name = full_name or username
            return True, f"User '{display_name}' registered successfully"
        else:
            return False, "Failed to save user data"
    
    def authenticate(self, frame):
        """
        Attempt to authenticate user from frame
        
        Args:
            frame: Image containing face
            
        Returns:
            (success: bool, username: str or None, message: str)
        """
        # Check lockout
        if self.is_locked_out():
            remaining = self.get_lockout_remaining()
            return False, None, f"System locked. Try again in {int(remaining)}s"
        
        # Detect face
        face_locations = self.face_detector.detect_faces(frame)
        
        if not face_locations:
            return False, None, "No face detected"
        
        # Get face encoding
        face_encoding = self.face_detector.get_face_encoding(frame, face_locations[0])
        
        if face_encoding is None:
            return False, None, "Could not encode face"
        
        # Check against database
        users = self.user_db.get_all_users()
        
        if not users:
            return False, None, "No registered users. Please register first."
        
        # Compare against all registered users
        best_match_distance = 1.0
        best_match_user = None
        best_match_name = None
        
        for username, user_data in users.items():
            # Get face encoding (handle both old and new format)
            if isinstance(user_data, dict):
                known_encoding = user_data.get('face_encoding')
                display_name = user_data.get('name', username)
            else:
                # Old format - just the encoding
                known_encoding = user_data
                display_name = username
            
            if known_encoding is None:
                continue
            
            match, distance = self.face_detector.compare_faces(known_encoding, face_encoding)
            
            # Log comparison for debugging
            print(f"[AUTH] Comparing with {display_name}: distance={distance:.4f}, match={match}")
            
            # Track best match
            if distance < best_match_distance:
                best_match_distance = distance
                best_match_user = username
                best_match_name = display_name
            
            if match:
                # Success!
                self.is_authenticated = True
                self.current_user = username
                self.failed_attempts = 0
                # Update last login
                self.user_db.update_last_login(username)
                print(f"[AUTH] ✓ Authentication successful for {display_name} (distance: {distance:.4f})")
                return True, username, f"Welcome back, {display_name}!"
        
        # No match found
        self.failed_attempts += 1
        
        # Log closest match for debugging
        if best_match_user:
            print(f"[AUTH] ✗ No match. Closest: {best_match_name} (distance: {best_match_distance:.4f}, threshold: {Config.FACE_MATCH_TOLERANCE})")
        else:
            print(f"[AUTH] ✗ No users to compare against")
        
        if self.failed_attempts >= Config.MAX_AUTH_ATTEMPTS:
            # Max attempts reached - return to menu instead of lockout
            return False, None, "Max attempts reached. Returning to menu..."
        
        attempts_left = Config.MAX_AUTH_ATTEMPTS - self.failed_attempts
        return False, None, f"Face not recognized. {attempts_left} attempts remaining."
    
    def logout(self):
        """Logout current user"""
        self.is_authenticated = False
        self.current_user = None
    
    def has_registered_users(self):
        """Check if any users are registered"""
        users = self.user_db.get_all_users()
        return len(users) > 0

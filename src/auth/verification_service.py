# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Continuous verification service for active authentication
"""

import time
from collections import deque
from detection.face_detector import FaceDetector
from auth.user_database import UserDatabase
from config.settings import Config


class VerificationService:
    """
    Continuously verifies authenticated user in background.
    Re-checks face every N seconds to ensure authorized user.
    """
    
    def __init__(self, auth_manager):
        self.auth_manager = auth_manager
        self.face_detector = FaceDetector()
        self.user_db = UserDatabase()
        
        # Verification state
        self.last_check_time = 0
        self.verification_samples = deque(maxlen=Config.VERIFICATION_SAMPLES)
        
        # Mismatch tracking
        self.mismatch_start_time = None  # When mismatch started
        self.warnings_issued = 0          # Number of warnings shown
        self.last_warning_time = 0        # When last warning was shown
        self.in_warning_state = False     # Currently showing warnings
        
    def should_verify(self):
        """Check if it's time for verification"""
        if not self.auth_manager.is_authenticated:
            return False
        
        elapsed = time.time() - self.last_check_time
        return elapsed >= Config.RECHECK_INTERVAL
    
    def verify(self, frame):
        """
        Verify current user against frame with warning system
        
        Args:
            frame: Current camera frame
            
        Returns:
            (verified: bool, message: str, warning_level: int)
            warning_level: 0=normal, 1=first warning, 2=final warning, 3=logout
        """
        if not self.auth_manager.is_authenticated:
            return False, "No active session", 0
        
        current_time = time.time()
        
        # Update check time
        self.last_check_time = current_time
        
        # Detect face
        face_locations = self.face_detector.detect_faces(frame)
        
        if not face_locations:
            self.verification_samples.append(False)
        else:
            # Get encoding
            face_encoding = self.face_detector.get_face_encoding(frame, face_locations[0])
            
            if face_encoding is None:
                self.verification_samples.append(False)
            else:
                # Compare with current user
                known_encoding = self.user_db.get_user_face_encoding(self.auth_manager.current_user)
                
                if known_encoding is None:
                    return False, "User data not found", 0
                
                match, distance = self.face_detector.compare_faces(known_encoding, face_encoding)
                
                # Debug logging for verification
                if len(self.verification_samples) % 5 == 0:  # Log every 5th check to avoid spam
                    print(f"[VERIFY] User: {self.auth_manager.current_user}, Distance: {distance:.4f}, Match: {match}")
                
                self.verification_samples.append(match)
        
        # Check if we have enough samples
        if len(self.verification_samples) < Config.VERIFICATION_SAMPLES:
            return True, "Collecting samples...", 0
        
        # Calculate match rate
        match_rate = sum(self.verification_samples) / len(self.verification_samples)
        
        if match_rate >= Config.VERIFICATION_THRESHOLD:
            # User verified - reset mismatch tracking
            if self.mismatch_start_time is not None:
                # User came back after mismatch
                self.reset_mismatch()
            return True, "Verified", 0
        else:
            # Mismatch detected
            if self.mismatch_start_time is None:
                # First mismatch - start timer
                self.mismatch_start_time = current_time
                return True, "Verifying identity...", 0
            
            # Calculate how long mismatch has been happening
            mismatch_duration = current_time - self.mismatch_start_time
            
            # Check if we've reached warning threshold
            if mismatch_duration >= Config.MISMATCH_WARNING_DELAY:
                return self._handle_mismatch_warnings(current_time, mismatch_duration)
            else:
                # Still within grace period
                remaining = Config.MISMATCH_WARNING_DELAY - mismatch_duration
                return True, f"Identity check in {int(remaining)}s...", 0
    
    def _handle_mismatch_warnings(self, current_time, mismatch_duration):
        """
        Handle warnings and eventual logout for mismatched user
        
        Returns:
            (verified: bool, message: str, warning_level: int)
        """
        self.in_warning_state = True
        
        # Calculate warning stage based on time
        time_since_first_warning = mismatch_duration - Config.MISMATCH_WARNING_DELAY
        
        # First warning
        if self.warnings_issued == 0:
            if current_time - self.last_warning_time > Config.WARNING_DISPLAY_DURATION or self.last_warning_time == 0:
                self.warnings_issued = 1
                self.last_warning_time = current_time
            return True, "WARNING: User not recognized!", 1
        
        # Second warning
        elif self.warnings_issued == 1:
            if time_since_first_warning >= Config.WARNING_DISPLAY_DURATION:
                if current_time - self.last_warning_time > Config.WARNING_DISPLAY_DURATION or self.warnings_issued < 2:
                    self.warnings_issued = 2
                    self.last_warning_time = current_time
                return True, f"FINAL WARNING: Logging out in {int(Config.FINAL_WARNING_GRACE)}s!", 2
            else:
                return True, "WARNING: User not recognized!", 1
        
        # Final warning - countdown
        elif self.warnings_issued == 2:
            time_since_final_warning = time_since_first_warning - Config.WARNING_DISPLAY_DURATION
            
            if time_since_final_warning >= Config.FINAL_WARNING_GRACE:
                # Time's up - logout
                self.auth_manager.logout()
                self.reset_mismatch()
                return False, "Verification failed. User logged out.", 3
            else:
                # Still in final grace period
                remaining = Config.FINAL_WARNING_GRACE - time_since_final_warning
                return True, f"FINAL WARNING: Logging out in {int(remaining)}s!", 2
        
        return True, "Verifying...", 0
    
    def reset_mismatch(self):
        """Reset mismatch tracking when user is verified again"""
        self.mismatch_start_time = None
        self.warnings_issued = 0
        self.last_warning_time = 0
        self.in_warning_state = False
    
    def get_warning_state(self):
        """Get current warning state for UI display"""
        return {
            'in_warning': self.in_warning_state,
            'warning_level': self.warnings_issued,
            'mismatch_duration': time.time() - self.mismatch_start_time if self.mismatch_start_time else 0
        }
    
    def reset(self):
        """Reset all verification state"""
        self.last_check_time = 0
        self.verification_samples.clear()
        self.reset_mismatch()

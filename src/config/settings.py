# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
System Configuration
All constants and settings for the gesture control system
"""

import pyautogui
import os

class Config:
    # ==============================================================================
    #                           CAMERA SETTINGS
    # ==============================================================================
    CAM_WIDTH = 640
    CAM_HEIGHT = 480
    FPS = 60
    CAMERA_INDEX = 0  # Change to 1 or 2 if default camera doesn't work
    
    # ==============================================================================
    #                           SCREEN SETTINGS
    # ==============================================================================
    SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
    
    # ==============================================================================
    #                        ONE EURO FILTER (SMOOTHING)
    # ==============================================================================
    ONE_EURO_BETA = 2.0          # Higher = responsive, Lower = smooth
    ONE_EURO_MIN_CUTOFF = 0.8    # Base smoothing level
    
    # ==============================================================================
    #                         ROTATION CORRECTION
    # ==============================================================================
    TILT_ANGLE_DEG = -20         # Compensate for natural hand angle
    
    # ==============================================================================
    #                         INTERACTION AREA
    # ==============================================================================
    ROI_SCALE = 0.65             # Virtual trackpad size (0.0-1.0) - Smaller = less hand movement
    
    # ==============================================================================
    #                         GESTURE THRESHOLDS
    # ==============================================================================
    # Click/Drag (Hysteresis) - Lower values = more sensitive
    PINCH_DOWN_THRESH = 0.045    # Pinch detection threshold (increased for faster detection)
    PINCH_UP_THRESH = 0.060      # Pinch release threshold (increased to maintain hysteresis)
    
    # Precision Mode
    PINCH_STABILIZE_DIST = 0.08  # Distance to activate precision
    STABILIZE_FACTOR = 0.2       # Precision reduction factor
    
    # Scroll
    SCROLL_SENSITIVITY = 10      # Scroll speed multiplier
    SCROLL_DEADZONE = 0.02       # Minimum movement to scroll
    
    # Zoom (Two Hands)
    ZOOM_SENSITIVITY = 10        # Zoom speed multiplier
    ZOOM_DEADZONE = 0.03         # Minimum distance change to zoom
    MIN_PALM_DISTANCE = 0.15     # Minimum distance between palms
    
    # ==============================================================================
    #                              TIMINGS
    # ==============================================================================
    DOUBLE_CLICK_TIMEOUT = 0.25  # Max time between clicks for double-click
    DRAG_ACTIVATION_TIME = 0.35  # Hold time before drag starts (increased for easier clicks)
    
    # ==============================================================================
    #                         VISUAL FEEDBACK
    # ==============================================================================
    COLOR_POINTER = (0, 255, 120)      # Green
    COLOR_CLICK = (0, 100, 255)        # Orange
    COLOR_SCROLL = (255, 0, 255)       # Purple
    COLOR_ZOOM = (255, 255, 0)         # Cyan
    COLOR_AUTH_SUCCESS = (0, 255, 0)   # Green
    COLOR_AUTH_FAIL = (0, 0, 255)      # Red
    
    # ==============================================================================
    #                      FACE AUTHENTICATION
    # ==============================================================================
    # Face Detection
    FACE_DETECTION_CONFIDENCE = 0.7
    
    # Face Recognition
    FACE_MATCH_TOLERANCE = 0.50         # Lower = stricter (0.0-1.0) - Balanced security & usability
    MAX_AUTH_ATTEMPTS = 10              # Failed attempts before returning to menu
    AUTH_LOCKOUT_TIME = 30.0              # Lockout duration (seconds)
    
    # Verification
    RECHECK_INTERVAL = 3.0             # Re-verify user every 3 seconds
    VERIFICATION_SAMPLES = 3            # Samples needed for verification
    VERIFICATION_THRESHOLD = 0.66       # 2/3 samples must match
    
    # Continuous Verification Warnings
    MISMATCH_WARNING_DELAY = 3.0       # Show warnings after N seconds of mismatch
    WARNING_COUNT = 2                   # Number of warnings before logout
    WARNING_DISPLAY_DURATION = 3.0      # How long to show each warning (seconds)
    FINAL_WARNING_GRACE = 5.0           # Extra time after final warning before logout
    
    # Auto-login
    AUTO_LOGIN_TIMEOUT = 50.0           # Timeout for login attempts (10 attempts x 5 seconds)
    AUTH_RETRY_DELAY = 5.0              # Delay between authentication attempts (seconds)
    
    # Data Storage
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    FACE_ENCODINGS_PATH = os.path.join(BASE_DIR, 'data', 'face_encodings', 'registered_users.pkl')
    MODELS_PATH = os.path.join(BASE_DIR, 'data', 'models')
    HAND_MODEL_PATH = os.path.join(MODELS_PATH, 'hand_landmarker.task')
    
    # ==============================================================================
    #                      PYAUTOGUI OPTIMIZATION
    # ==============================================================================
    pyautogui.PAUSE = 0
    pyautogui.FAILSAFE = False
    pyautogui.DARWIN_CATCH_UP_TIME = 0.01  # macOS specific - reduce lag

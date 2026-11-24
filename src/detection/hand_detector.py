# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Hand detection and tracking using MediaPipe
"""

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import urllib.request
import os
from config.settings import Config


class HandDetector:
    """
    Wrapper for MediaPipe Hand Landmarker (Tasks API)
    Detects and tracks hand landmarks in real-time
    """
    
    def __init__(self):
        # Ensure model exists
        self._ensure_model()
        
        # Create detector
        base_options = python.BaseOptions(model_asset_path=Config.HAND_MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=2,  # Support two hands for zoom gesture
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7,
            running_mode=vision.RunningMode.VIDEO
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.timestamp = 0
        
    def _ensure_model(self):
        """Download hand landmarker model if not present"""
        if not os.path.exists(Config.HAND_MODEL_PATH):
            print("[INFO] Downloading hand landmarker model...")
            os.makedirs(Config.MODELS_PATH, exist_ok=True)
            model_url = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
            urllib.request.urlretrieve(model_url, Config.HAND_MODEL_PATH)
            print("[INFO] Model downloaded!")
        
    def process(self, frame):
        """
        Process frame and detect hands
        
        Args:
            frame: BGR image from OpenCV
            
        Returns:
            List of hand landmarks (empty list if no hands detected)
            Each element is a list of 21 landmark objects with .x, .y, .z attributes
        """
        # Convert to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        # Detect (VIDEO mode requires timestamp)
        self.timestamp += 1
        result = self.detector.detect_for_video(mp_image, self.timestamp)
        
        # Return all detected hands
        if result.hand_landmarks:
            return result.hand_landmarks
        return []

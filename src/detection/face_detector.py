# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Face detection and recognition for authentication
"""

import cv2
import face_recognition
import numpy as np
from config.settings import Config


class FaceDetector:
    """
    Face detection and encoding for authentication.
    Uses face_recognition library (dlib-based).
    """
    
    def __init__(self):
        self.detection_confidence = Config.FACE_DETECTION_CONFIDENCE
        
    def detect_faces(self, frame):
        """
        Detect all faces in frame
        
        Args:
            frame: BGR image from OpenCV
            
        Returns:
            List of face locations [(top, right, bottom, left), ...]
        """
        # Convert BGR to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(rgb, model="hog")
        
        return face_locations
    
    def get_face_encoding(self, frame, face_location=None):
        """
        Get 128-dimensional face encoding
        
        Args:
            frame: BGR image from OpenCV
            face_location: Optional (top, right, bottom, left) tuple
                         If None, will detect face automatically
            
        Returns:
            128-d numpy array or None if no face found
        """
        # Convert BGR to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Get face locations if not provided
        if face_location is None:
            face_locations = face_recognition.face_locations(rgb, model="hog")
            if not face_locations:
                return None
            face_location = face_locations[0]  # Use first face
        
        # Get encoding
        encodings = face_recognition.face_encodings(rgb, [face_location])
        
        if encodings:
            return encodings[0]
        return None
    
    def compare_faces(self, known_encoding, unknown_encoding, tolerance=None):
        """
        Compare two face encodings
        
        Args:
            known_encoding: Reference face encoding
            unknown_encoding: Face encoding to compare
            tolerance: Distance threshold (default from config)
            
        Returns:
            (match: bool, distance: float)
        """
        if tolerance is None:
            tolerance = Config.FACE_MATCH_TOLERANCE
        
        # Validate encodings
        if known_encoding is None or unknown_encoding is None:
            return False, 1.0
        
        # Ensure encodings are numpy arrays
        known_encoding = np.array(known_encoding)
        unknown_encoding = np.array(unknown_encoding)
        
        # Calculate face distance (lower = more similar)
        # Distance: 0.0 = identical, 0.6 = different person, 1.0+ = very different
        distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
        
        match = distance <= tolerance
        
        return match, distance
    
    def draw_face_box(self, frame, face_location, label="", color=(0, 255, 0)):
        """
        Draw bounding box around face
        
        Args:
            frame: Image to draw on
            face_location: (top, right, bottom, left)
            label: Text to display
            color: Box color (BGR)
        """
        top, right, bottom, left = face_location
        
        # Draw rectangle
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw label
        if label:
            cv2.rectangle(frame, (left, bottom - 25), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, label, (left + 6, bottom - 6), 
                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)

# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Coordinate geometry and mapping
"""

import math
from config.settings import Config


class GeometryEngine:
    """Coordinate transformation and geometric calculations"""
    
    @staticmethod
    def get_distance(p1, p2):
        """Calculate Euclidean distance between two points"""
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    @staticmethod
    def rotate_point(x, y, degrees, cx=0.5, cy=0.5):
        """
        Rotate point around center
        
        Args:
            x, y: Point coordinates (normalized 0-1)
            degrees: Rotation angle
            cx, cy: Center of rotation
            
        Returns:
            Rotated (x, y) coordinates
        """
        rads = math.radians(degrees)
        cos_a = math.cos(rads)
        sin_a = math.sin(rads)
        
        # Translate to origin
        tx = x - cx
        ty = y - cy
        
        # Rotate
        rx = tx * cos_a - ty * sin_a
        ry = tx * sin_a + ty * cos_a
        
        # Translate back
        return rx + cx, ry + cy

    @staticmethod
    def map_coordinates(norm_x, norm_y, tilt_angle=0):
        """
        Map normalized hand coordinates to screen space
        
        Process:
        1. Apply rotation correction (for natural hand angle)
        2. Map to ROI (region of interest - virtual trackpad)
        3. Scale to screen dimensions
        4. Clamp to screen bounds
        
        Args:
            norm_x, norm_y: Normalized coordinates (0-1) from hand tracking
            tilt_angle: Rotation correction angle (degrees)
            
        Returns:
            screen_x, screen_y: Screen coordinates in pixels
            roi_rect: ROI bounding box (x, y, w, h) for visualization
        """
        # 1. Rotation correction
        rot_x, rot_y = GeometryEngine.rotate_point(norm_x, norm_y, tilt_angle)
        
        # 2. Calculate ROI dimensions (aspect ratio corrected)
        screen_aspect = Config.SCREEN_WIDTH / Config.SCREEN_HEIGHT
        roi_w = Config.ROI_SCALE
        roi_h = roi_w * (Config.CAM_WIDTH / Config.CAM_HEIGHT) / screen_aspect
        
        roi_x_start = (1 - roi_w) / 2
        roi_y_start = (1 - roi_h) / 2
        
        # 3. Map to ROI
        safe_x = max(0, min(1, (rot_x - roi_x_start) / roi_w))
        safe_y = max(0, min(1, (rot_y - roi_y_start) / roi_h))
        
        # 4. Scale to screen
        screen_x = safe_x * Config.SCREEN_WIDTH
        screen_y = safe_y * Config.SCREEN_HEIGHT
        
        return screen_x, screen_y, (roi_x_start, roi_y_start, roi_w, roi_h)
    
    @staticmethod
    def get_palm_center(hand_landmarks):
        """
        Calculate palm center from wrist and MCP joints
        
        Args:
            hand_landmarks: List of hand landmark objects
            
        Returns:
            (x, y): Normalized palm center coordinates
        """
        # Use wrist (0) and base of middle finger (9)
        wrist = hand_landmarks[0]
        middle_mcp = hand_landmarks[9]
        
        return (wrist.x + middle_mcp.x) / 2, (wrist.y + middle_mcp.y) / 2

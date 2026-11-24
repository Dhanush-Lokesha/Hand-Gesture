# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Visual rendering for hand tracking and UI overlays
"""

import cv2
from config.settings import Config


class Renderer:
    """Handles all visual feedback and overlays"""
    
    @staticmethod
    def draw_hand_skeleton(frame, hand_landmarks):
        """
        Draw hand skeleton (connections between landmarks)
        
        Args:
            frame: Image to draw on
            hand_landmarks: List of 21 landmark objects with .x, .y attributes
        """
        if hand_landmarks is None:
            return
        
        h, w, _ = frame.shape
        
        # Define hand connections
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),      # Index
            (0, 9), (9, 10), (10, 11), (11, 12), # Middle
            (0, 13), (13, 14), (14, 15), (15, 16),# Ring
            (0, 17), (17, 18), (18, 19), (19, 20),# Pinky
            (5, 9), (9, 13), (13, 17)            # Palm
        ]
        
        # Draw connections (lines)
        for connection in connections:
            start_idx, end_idx = connection
            start = hand_landmarks[start_idx]
            end = hand_landmarks[end_idx]
            
            start_point = (int(start.x * w), int(start.y * h))
            end_point = (int(end.x * w), int(end.y * h))
            
            cv2.line(frame, start_point, end_point, (0, 255, 0), 2)
        
        # Draw landmarks (points)
        for landmark in hand_landmarks:
            cx, cy = int(landmark.x * w), int(landmark.y * h)
            cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)
    
    @staticmethod
    def draw_roi(frame, roi_rect):
        """
        Draw Region of Interest rectangle
        
        Args:
            frame: Image to draw on
            roi_rect: (x, y, w, h) normalized coordinates
        """
        if roi_rect is None:
            return
        
        rx, ry, rw, rh = roi_rect
        h, w, _ = frame.shape
        
        x1, y1 = int(rx * w), int(ry * h)
        x2, y2 = int((rx + rw) * w), int((ry + rh) * h)
        
        cv2.rectangle(frame, (x1, y1), (x2, y2), (100, 100, 100), 2)
        cv2.putText(frame, "Active Area", (x1 + 10, y1 + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 2)
    
    @staticmethod
    def draw_gesture_indicator(frame, status):
        """
        Draw gesture state indicator on index finger
        
        Args:
            frame: Image to draw on
            status: Status dict from CursorController
        """
        if "landmarks" not in status:
            return
        
        h, w, _ = frame.shape
        hand_landmarks = status["landmarks"]
        index = hand_landmarks[8]
        thumb = hand_landmarks[4]
        cx, cy = int(index.x * w), int(index.y * h)
        
        # Choose color based on state
        state = status.get("state", "MOVE")
        if state == "PINCH":
            color = (0, 255, 255)  # Yellow
        elif state == "DRAG":
            color = Config.COLOR_CLICK
        elif state == "SCROLLING":
            color = Config.COLOR_SCROLL
        else:
            color = Config.COLOR_POINTER
        
        # Draw circle on fingertip
        cv2.circle(frame, (cx, cy), 10, color, -1)
        
        # Draw pinch distance indicator (visual feedback)
        dist = status.get("dist", 0)
        if dist > 0 and state in ["MOVE", "PINCH", "DRAG"]:
            # Draw line between thumb and index
            thumb_x, thumb_y = int(thumb.x * w), int(thumb.y * h)
            cv2.line(frame, (thumb_x, thumb_y), (cx, cy), color, 2)
            
            # Draw pinch zone indicator (bar on top-left)
            bar_x, bar_y = 220, 15
            bar_width = 150
            bar_height = 20
            
            # Background bar
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (40, 40, 40), -1)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (100, 100, 100), 1)
            
            # Click zone indicator (green)
            click_zone_width = int((Config.PINCH_DOWN_THRESH / 0.15) * bar_width)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + click_zone_width, bar_y + bar_height), (0, 255, 0), -1)
            
            # Current pinch position
            dist_normalized = min(dist / 0.15, 1.0)  # Normalize to 0.15 max
            dist_bar_width = int(dist_normalized * bar_width)
            dist_color = (0, 255, 255) if dist < Config.PINCH_DOWN_THRESH else (255, 255, 255)
            cv2.line(frame, (bar_x + dist_bar_width, bar_y), (bar_x + dist_bar_width, bar_y + bar_height), dist_color, 2)
            
            # Label
            cv2.putText(frame, "PINCH", (bar_x, bar_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Precision mode indicator
        if status.get("beta", 1.0) < Config.ONE_EURO_BETA:
            cv2.putText(frame, "PRECISION", (cx + 20, cy + 10), 
                       cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 255), 2)
    
    @staticmethod
    def draw_zoom_indicator(frame, status):
        """
        Draw zoom gesture indicators for two hands
        
        Args:
            frame: Image to draw on
            status: Status dict with hand1_landmarks and hand2_landmarks
        """
        if "hand1_landmarks" not in status or "hand2_landmarks" not in status:
            return
        
        h, w, _ = frame.shape
        
        # Draw palm centers
        from core.geometry import GeometryEngine
        
        hand1 = status["hand1_landmarks"]
        hand2 = status["hand2_landmarks"]
        
        palm1_x, palm1_y = GeometryEngine.get_palm_center(hand1)
        palm2_x, palm2_y = GeometryEngine.get_palm_center(hand2)
        
        p1 = (int(palm1_x * w), int(palm1_y * h))
        p2 = (int(palm2_x * w), int(palm2_y * h))
        
        # Draw line between palms
        cv2.line(frame, p1, p2, Config.COLOR_ZOOM, 3)
        
        # Draw palm markers
        cv2.circle(frame, p1, 15, Config.COLOR_ZOOM, -1)
        cv2.circle(frame, p2, 15, Config.COLOR_ZOOM, -1)
    
    @staticmethod
    def draw_status_text(frame, state, color=None):
        """
        Draw current gesture state
        
        Args:
            frame: Image to draw on
            state: State string
            color: Optional color override
        """
        if color is None:
            color = Config.COLOR_POINTER
        
        cv2.putText(frame, state, (20, 80), 
                   cv2.FONT_HERSHEY_PLAIN, 2, color, 2)
    
    @staticmethod
    def draw_fps(frame, fps):
        """Draw FPS counter"""
        cv2.putText(frame, f"FPS: {int(fps)}", (20, 40), 
                   cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)
    
    @staticmethod
    def draw_auth_status(frame, is_authenticated, username=None):
        """
        Draw authentication status
        
        Args:
            frame: Image to draw on
            is_authenticated: Boolean auth status
            username: Current user (if authenticated)
        """
        h, w, _ = frame.shape
        
        if is_authenticated:
            text = f"Authenticated: {username}"
            color = Config.COLOR_AUTH_SUCCESS
        else:
            text = "Not Authenticated"
            color = Config.COLOR_AUTH_FAIL
        
        # Draw background
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        cv2.rectangle(frame, (w - text_size[0] - 20, 10), 
                     (w - 10, 50), (0, 0, 0), -1)
        
        # Draw text
        cv2.putText(frame, text, (w - text_size[0] - 15, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    @staticmethod
    def draw_registration_prompt(frame):
        """Draw registration instructions"""
        h, w, _ = frame.shape
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Instructions
        lines = [
            "FACE REGISTRATION",
            "",
            "1. Center your face in the frame",
            "2. Press SPACE to capture",
            "3. Press ENTER to confirm",
            "",
            "Press Q to quit"
        ]
        
        y_offset = h // 2 - 100
        for i, line in enumerate(lines):
            if line == "FACE REGISTRATION":
                cv2.putText(frame, line, (w // 2 - 200, y_offset + i * 40),
                           cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 0), 2)
            else:
                cv2.putText(frame, line, (w // 2 - 250, y_offset + i * 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    @staticmethod
    def draw_login_prompt(frame, message=""):
        """Draw login/authentication prompt"""
        h, w, _ = frame.shape
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Title
        cv2.putText(frame, "FACE AUTHENTICATION", (w // 2 - 220, h // 2 - 50),
                   cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 2)
        
        # Message
        if message:
            cv2.putText(frame, message, (w // 2 - 200, h // 2 + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

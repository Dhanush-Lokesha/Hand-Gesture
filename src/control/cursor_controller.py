# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Cursor and gesture control state machine
"""

import pyautogui
import time
import math
from config.settings import Config
from core.filters import OneEuroFilter
from core.geometry import GeometryEngine


class CursorController:
    """
    State machine for gesture-based cursor control
    
    Supports:
    - Single hand: Move, Click, Drag, Scroll
    - Two hands: Zoom in/out
    """
    
    def __init__(self):
        # Smoothing filters
        self.filter_x = OneEuroFilter(Config.FPS, Config.ONE_EURO_MIN_CUTOFF, Config.ONE_EURO_BETA)
        self.filter_y = OneEuroFilter(Config.FPS, Config.ONE_EURO_MIN_CUTOFF, Config.ONE_EURO_BETA)
        
        # State tracking
        self.is_dragging = False
        self.is_scrolling = False
        self.is_zooming = False
        self.pinch_start_time = 0
        self.last_click_time = 0
        self.pinch_active = False
        
        # Zoom state
        self.zoom_baseline_distance = None
        
    def process_hands(self, hands_landmarks):
        """
        Process detected hands and determine gesture
        
        Args:
            hands_landmarks: List of hand landmark lists (from HandDetector)
            
        Returns:
            Dictionary with gesture status and visualization data
        """
        num_hands = len(hands_landmarks)
        
        if num_hands == 0:
            self._reset_states()
            return {"state": "NO_HANDS"}
        
        elif num_hands == 1:
            # Single hand mode: cursor control
            return self._handle_single_hand(hands_landmarks[0])
        
        else:
            # Two hand mode: zoom
            return self._handle_two_hands(hands_landmarks[0], hands_landmarks[1])
    
    def _handle_single_hand(self, hand_landmarks):
        """Handle single hand gestures"""
        # Extract landmarks
        thumb = hand_landmarks[4]
        index = hand_landmarks[8]
        middle = hand_landmarks[12]
        tracker_node = hand_landmarks[9]
        
        # Pinch Analysis
        dist_pinch = GeometryEngine.get_distance(thumb, index)
        
        # Geometry & Mapping
        raw_x, raw_y = tracker_node.x, tracker_node.y
        target_x, target_y, roi_rect = GeometryEngine.map_coordinates(
            raw_x, raw_y, Config.TILT_ANGLE_DEG
        )
        
        # Precision Stabilization
        current_beta = Config.ONE_EURO_BETA
        if dist_pinch < Config.PINCH_STABILIZE_DIST:
            factor = max(0.1, (dist_pinch / Config.PINCH_STABILIZE_DIST))
            current_beta = Config.ONE_EURO_BETA * factor * Config.STABILIZE_FACTOR

        smooth_x = self.filter_x.filter(target_x, custom_beta=current_beta)
        smooth_y = self.filter_y.filter(target_y, custom_beta=current_beta)

        # Gesture Detection
        idx_up = index.y < hand_landmarks[6].y
        mid_up = middle.y < hand_landmarks[10].y
        ring_down = hand_landmarks[16].y > hand_landmarks[14].y
        
        if idx_up and mid_up and ring_down:
            return self._handle_scroll(hand_landmarks, smooth_x, smooth_y, roi_rect)
            
        self.is_scrolling = False
        self.is_zooming = False
        self.zoom_baseline_distance = None
        
        # Click / Drag Logic (Schmitt Trigger)
        if not self.pinch_active and dist_pinch < Config.PINCH_DOWN_THRESH:
            self.pinch_active = True
            self.pinch_start_time = time.time()
            
        elif self.pinch_active and dist_pinch > Config.PINCH_UP_THRESH:
            self.pinch_active = False
            if self.is_dragging:
                pyautogui.mouseUp(button='left')
                self.is_dragging = False
            else:
                if time.time() - self.pinch_start_time < Config.DRAG_ACTIVATION_TIME:
                    pyautogui.click(button='left')
        
        if self.pinch_active:
            if not self.is_dragging and (time.time() - self.pinch_start_time > Config.DRAG_ACTIVATION_TIME):
                pyautogui.mouseDown(button='left')
                self.is_dragging = True
        
        # Move cursor
        if not self.is_scrolling:
            pyautogui.moveTo(smooth_x, smooth_y, duration=0)
            
        return {
            "pos": (int(smooth_x), int(smooth_y)),
            "roi": roi_rect,
            "state": "DRAG" if self.is_dragging else ("PINCH" if self.pinch_active else "MOVE"),
            "dist": dist_pinch,
            "beta": current_beta,
            "landmarks": hand_landmarks,
            "num_hands": 1
        }

    def _handle_scroll(self, hand_landmarks, x, y, roi_rect):
        """Handle scroll gesture"""
        if not self.is_scrolling:
            self.is_scrolling = True
            self.scroll_y_origin = hand_landmarks[9].y
            return {"pos": (int(x), int(y)), "state": "SCROLL_READY", "roi": roi_rect, "num_hands": 1}
            
        curr_y = hand_landmarks[9].y
        diff = self.scroll_y_origin - curr_y
        
        if abs(diff) > Config.SCROLL_DEADZONE:
            speed = int(math.copysign(pow(abs(diff) * Config.SCROLL_SENSITIVITY, 1.5), diff) * 10)
            pyautogui.scroll(speed)
            
        return {
            "pos": (int(x), int(y)), 
            "state": "SCROLLING", 
            "roi": roi_rect, 
            "dist": 0,
            "landmarks": hand_landmarks,
            "num_hands": 1
        }
    
    def _handle_two_hands(self, hand1_landmarks, hand2_landmarks):
        """
        Handle two-hand zoom gesture
        
        Zoom in: Move palms apart
        Zoom out: Move palms together
        """
        # Get palm centers
        palm1_x, palm1_y = GeometryEngine.get_palm_center(hand1_landmarks)
        palm2_x, palm2_y = GeometryEngine.get_palm_center(hand2_landmarks)
        
        # Calculate distance between palms
        palm_distance = math.hypot(palm2_x - palm1_x, palm2_y - palm1_y)
        
        # Initialize baseline
        if self.zoom_baseline_distance is None or not self.is_zooming:
            self.zoom_baseline_distance = palm_distance
            self.is_zooming = True
            self.is_scrolling = False
            self.is_dragging = False
            return {
                "state": "ZOOM_READY",
                "num_hands": 2,
                "palm_distance": palm_distance,
                "hand1_landmarks": hand1_landmarks,
                "hand2_landmarks": hand2_landmarks
            }
        
        # Check minimum distance
        if palm_distance < Config.MIN_PALM_DISTANCE:
            return {
                "state": "ZOOM_TOO_CLOSE",
                "num_hands": 2,
                "hand1_landmarks": hand1_landmarks,
                "hand2_landmarks": hand2_landmarks
            }
        
        # Calculate zoom delta
        distance_delta = palm_distance - self.zoom_baseline_distance
        
        if abs(distance_delta) > Config.ZOOM_DEADZONE:
            # Zoom in (palms apart) or zoom out (palms together)
            zoom_amount = int(distance_delta * Config.ZOOM_SENSITIVITY * 100)
            
            # Use keyboard shortcuts for zoom (Cmd/Ctrl + Plus/Minus)
            if zoom_amount > 0:
                # Zoom in
                pyautogui.hotkey('command' if pyautogui.platform.system() == 'Darwin' else 'ctrl', '=')
            else:
                # Zoom out
                pyautogui.hotkey('command' if pyautogui.platform.system() == 'Darwin' else 'ctrl', '-')
            
            # Update baseline
            self.zoom_baseline_distance = palm_distance
            
            return {
                "state": "ZOOMING",
                "num_hands": 2,
                "palm_distance": palm_distance,
                "zoom_delta": distance_delta,
                "zoom_amount": zoom_amount,
                "hand1_landmarks": hand1_landmarks,
                "hand2_landmarks": hand2_landmarks
            }
        
        return {
            "state": "ZOOM_ACTIVE",
            "num_hands": 2,
            "palm_distance": palm_distance,
            "hand1_landmarks": hand1_landmarks,
            "hand2_landmarks": hand2_landmarks
        }
    
    def _reset_states(self):
        """Reset all gesture states"""
        if self.is_dragging:
            pyautogui.mouseUp(button='left')
        self.is_dragging = False
        self.is_scrolling = False
        self.is_zooming = False
        self.pinch_active = False
        self.zoom_baseline_distance = None

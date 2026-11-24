# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
User Management UI for viewing and deleting registered users
"""

import cv2
import numpy as np
from datetime import datetime


class UserManagerUI:
    """
    Visual interface for managing registered users
    """
    
    def __init__(self, user_db):
        self.user_db = user_db
        self.selected_index = 0
        self.scroll_offset = 0
        self.max_visible = 8
        
    def draw_user_list(self, frame):
        """
        Draw user management interface on frame
        
        Args:
            frame: Image to draw on
            
        Returns:
            frame: Updated frame
        """
        h, w, _ = frame.shape
        
        # Semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (50, 50), (w-50, h-50), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.9, frame, 0.1, 0, frame)
        
        # Title
        cv2.rectangle(frame, (50, 50), (w-50, 120), (60, 60, 60), -1)
        cv2.putText(frame, "USER MANAGEMENT", (w//2 - 180, 95),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
        
        # Instructions
        cv2.putText(frame, "UP/DOWN: Select | SPACE: Delete | R: Refresh | ESC: Back",
                   (70, h-70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        # Get users
        users = self.user_db.list_users()
        
        if not users:
            cv2.putText(frame, "No registered users", (w//2 - 150, h//2),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (150, 150, 150), 2)
            return frame
        
        # Display count
        cv2.putText(frame, f"Total Users: {len(users)}", (70, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # List users
        y_start = 190
        line_height = 50
        
        visible_start = self.scroll_offset
        visible_end = min(visible_start + self.max_visible, len(users))
        
        for i in range(visible_start, visible_end):
            username, full_name = users[i]
            y = y_start + (i - visible_start) * line_height
            
            # Highlight selected
            if i == self.selected_index:
                cv2.rectangle(frame, (60, y-35), (w-60, y+10), (80, 80, 255), -1)
                text_color = (255, 255, 255)
            else:
                text_color = (200, 200, 200)
            
            # Draw user info
            cv2.putText(frame, f"{i+1}. {full_name}", (80, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 2)
            cv2.putText(frame, f"ID: {username}", (80, y+20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
            
            # Get additional info
            user_profile = self.user_db.get_user(username)
            if user_profile and isinstance(user_profile, dict):
                reg_date = user_profile.get('registered_at')
                if reg_date:
                    date_str = reg_date.strftime("%Y-%m-%d %H:%M")
                    cv2.putText(frame, f"Registered: {date_str}", (w-400, y),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
        
        # Scrollbar if needed
        if len(users) > self.max_visible:
            bar_height = int((self.max_visible / len(users)) * (h - 240))
            bar_y = int((self.scroll_offset / len(users)) * (h - 240)) + 180
            cv2.rectangle(frame, (w-55, 180), (w-45, h-100), (60, 60, 60), -1)
            cv2.rectangle(frame, (w-55, bar_y), (w-45, bar_y + bar_height), (150, 150, 150), -1)
        
        return frame
    
    def handle_key(self, key, users_list):
        """
        Handle keyboard input
        
        Args:
            key: Key code
            users_list: List of users
            
        Returns:
            action: 'delete', 'refresh', 'close', or None
        """
        if not users_list:
            return None
        
        # Up arrow (key code 82 or 0)
        if key == 82 or key == 0:
            self.selected_index = max(0, self.selected_index - 1)
            # Adjust scroll
            if self.selected_index < self.scroll_offset:
                self.scroll_offset = self.selected_index
        
        # Down arrow (key code 84 or 1)
        elif key == 84 or key == 1:
            self.selected_index = min(len(users_list) - 1, self.selected_index + 1)
            # Adjust scroll
            if self.selected_index >= self.scroll_offset + self.max_visible:
                self.scroll_offset = self.selected_index - self.max_visible + 1
        
        # Space - delete
        elif key == ord(' '):
            return 'delete'
        
        # R - refresh
        elif key == ord('r') or key == ord('R'):
            return 'refresh'
        
        # ESC - close
        elif key == 27:
            return 'close'
        
        return None
    
    def confirm_delete(self, frame, username, full_name):
        """
        Show confirmation dialog for deletion
        
        Args:
            frame: Base frame
            username: User ID
            full_name: User's full name
            
        Returns:
            bool: True if confirmed, False if cancelled
        """
        h, w, _ = frame.shape
        
        # Confirmation box
        overlay = frame.copy()
        cv2.rectangle(overlay, (w//2-250, h//2-80), (w//2+250, h//2+80), (50, 50, 50), -1)
        cv2.addWeighted(overlay, 0.95, frame, 0.05, 0, frame)
        
        cv2.rectangle(frame, (w//2-250, h//2-80), (w//2+250, h//2+80), (0, 0, 255), 3)
        
        cv2.putText(frame, "DELETE USER?", (w//2-120, h//2-40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
        cv2.putText(frame, f"{full_name}", (w//2-200, h//2),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame, "ENTER: Confirm | ESC: Cancel", (w//2-180, h//2+50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        cv2.imshow("User Management", frame)
        
        while True:
            key = cv2.waitKey(1) & 0xFF
            if key == ord('\r') or key == ord('\n'):  # Enter
                return True
            elif key == 27:  # ESC
                return False

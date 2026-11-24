# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Authwave - Gesture Control with Face Authentication
Main application entry point
"""

import cv2
import time
import sys
import os
import numpy as np
from datetime import datetime
import threading

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import Config
from core.camera import ThreadedCamera
from detection.hand_detector import HandDetector
from detection.face_detector import FaceDetector
from control.cursor_controller import CursorController
from auth.face_auth import FaceAuthManager
from auth.verification_service import VerificationService
from ui.renderer import Renderer
from ui.notifications import NotificationManager
from ui.user_manager import UserManagerUI
from utils.logger import Logger


class GestureControlApp:
    """
    Main application class for gesture control with face authentication
    """
    
    def __init__(self):
        self.logger = Logger()
        self.logger.info("Initializing Gesture Control System...")
        
        # Initialize components
        self.camera = None
        self.hand_detector = None
        self.face_detector = None
        self.cursor_controller = None
        self.auth_manager = None
        self.verification_service = None
        self.renderer = Renderer()
        self.notifications = NotificationManager()
        self.user_manager_ui = None
        
        # State
        self.authenticated = False
        self.running = False
        self.user_input_name = None
        self.last_db_check = 0
        self.db_check_interval = 2.0  # Check for new users every 2 seconds
        
        # Image storage
        self.capture_dir = os.path.join(Config.BASE_DIR, 'data', 'captured_images')
        os.makedirs(self.capture_dir, exist_ok=True)
        self.logger.info(f"Image storage: {self.capture_dir}")
        
        # Track session start time for cleanup
        self.session_start_time = datetime.now()
        
        # FPS target
        self.target_fps = 60
        self.frame_delay = 1.0 / self.target_fps
        
    def initialize(self):
        """Initialize all components"""
        try:
            # Camera
            self.logger.info("Starting camera...")
            self.camera = ThreadedCamera().start()
            time.sleep(1)  # Let camera warm up
            
            # Hand detector
            self.logger.info("Loading hand detection model...")
            self.hand_detector = HandDetector()
            
            # Face detector
            self.logger.info("Loading face recognition model...")
            self.face_detector = FaceDetector()
            
            # Cursor controller
            self.cursor_controller = CursorController()
            
            # Auth manager
            self.auth_manager = FaceAuthManager()
            
            # Verification service
            self.verification_service = VerificationService(self.auth_manager)
            
            # User manager UI
            self.user_manager_ui = UserManagerUI(self.auth_manager.user_db)
            
            self.logger.info("Initialization complete!")
            return True
            
        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            return False
    
    def show_splash_screen(self):
        """Show splash screen with project name"""
        self.logger.info("Showing splash screen...")
        
        # Get a frame from camera or create blank (640x480)
        success, frame = self.camera.read()
        if not success:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
        else:
            frame = cv2.flip(frame, 1)
        
        h, w = frame.shape[:2]
        
        # Create splash screen
        splash = np.zeros((h, w, 3), dtype=np.uint8)
        
        # Gradient background
        for i in range(h):
            ratio = i / h
            color = int(20 + ratio * 30)
            splash[i, :] = [color, color, color]
        
        # Project name (compact for 640x480)
        title = "AUTHWAVE"
        font = cv2.FONT_HERSHEY_DUPLEX
        font_scale = 1.5
        thickness = 3
        
        # Get text size
        (text_w, text_h), _ = cv2.getTextSize(title, font, font_scale, thickness)
        
        # Calculate position (centered)
        x = (w - text_w) // 2
        y = (h + text_h) // 2 - 80
        
        # Draw title with shadow
        cv2.putText(splash, title, (x+3, y+3), font, font_scale, (0, 0, 0), thickness+1)
        cv2.putText(splash, title, (x, y), font, font_scale, (0, 255, 255), thickness)
        
        # Subtitle (compact for 640x480)
        subtitle = "Gesture Control System"
        font_scale_sub = 0.7
        thickness_sub = 1
        (sub_w, sub_h), _ = cv2.getTextSize(subtitle, cv2.FONT_HERSHEY_SIMPLEX, font_scale_sub, thickness_sub)
        sub_x = (w - sub_w) // 2
        sub_y = y + 50
        cv2.putText(splash, subtitle, (sub_x, sub_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale_sub, (150, 150, 150), thickness_sub)
        
        # Copyright (compact for 640x480)
        copyright_text = "(c) 2026 Moog India Technology Centre"
        (copy_w, copy_h), _ = cv2.getTextSize(copyright_text, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
        copy_x = (w - copy_w) // 2
        cv2.putText(splash, copyright_text, (copy_x, h - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (100, 100, 100), 1)
        
        # Loading animation
        cv2.imshow("Gesture Control System", splash)
        cv2.waitKey(1)
        
        # Animate loading bar (compact for 640x480)
        loading_w = 300
        loading_h = 8
        loading_x = (w - loading_w) // 2
        loading_y = sub_y + 60
        
        steps = 20
        for i in range(steps + 1):
            frame_anim = splash.copy()
            
            # Background bar
            cv2.rectangle(frame_anim, (loading_x, loading_y), (loading_x + loading_w, loading_y + loading_h), (50, 50, 50), -1)
            
            # Progress bar
            progress = int((i / steps) * loading_w)
            cv2.rectangle(frame_anim, (loading_x, loading_y), (loading_x + progress, loading_y + loading_h), (0, 255, 255), -1)
            
            # Percentage (compact for 640x480)
            percent = int((i / steps) * 100)
            cv2.putText(frame_anim, f"{percent}%", (loading_x + loading_w // 2 - 20, loading_y + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow("Gesture Control System", frame_anim)
            cv2.waitKey(100)
        
        # Hold for a moment
        time.sleep(0.5)
        cv2.destroyWindow("Gesture Control System")
        self.logger.info("Splash screen complete")
    
    def show_login_menu(self):
        """Show login menu with options for new user, existing user, or manage users"""
        self.logger.info("Showing login menu...")
        
        selected_option = 0
        options = [
            {"key": "new", "title": "New User Registration", "desc": "Register a new user with face authentication"},
            {"key": "existing", "title": "Existing User Login", "desc": "Login with face recognition"},
            {"key": "manage", "title": "Manage Users", "desc": "View and manage registered users"}
        ]
        
        while True:
            success, frame = self.camera.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
            else:
                frame = cv2.flip(frame, 1)
            
            h, w = frame.shape[:2]
            
            # Semi-transparent overlay
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (20, 20, 20), -1)
            cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
            
            # Title (compact for 640x480)
            title = "AUTHWAVE"
            font = cv2.FONT_HERSHEY_DUPLEX
            (title_w, title_h), _ = cv2.getTextSize(title, font, 0.9, 2)
            cv2.putText(frame, title, ((w - title_w) // 2, 50), font, 0.9, (0, 255, 255), 2)
            
            # User count (compact)
            user_count = len(self.auth_manager.user_db.get_all_users())
            count_text = f"Users: {user_count}"
            cv2.putText(frame, count_text, (w-120, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 255, 150), 1)
            
            # Draw options (compact for 640x480)
            option_y_start = 80
            option_height = 95
            option_margin = 15
            
            for i, option in enumerate(options):
                y = option_y_start + i * (option_height + option_margin)
                
                # Option box
                if i == selected_option:
                    color = (80, 80, 255)
                    border_color = (120, 120, 255)
                    border_thickness = 4
                else:
                    color = (50, 50, 50)
                    border_color = (100, 100, 100)
                    border_thickness = 2
                
                cv2.rectangle(frame, (50, y), (w - 50, y + option_height), color, -1)
                cv2.rectangle(frame, (50, y), (w - 50, y + option_height), border_color, border_thickness)
                
                # Option number (compact)
                cv2.putText(frame, f"{i + 1}", (70, y + 45), cv2.FONT_HERSHEY_DUPLEX, 1.2, (200, 200, 200), 2)
                
                # Option title (compact)
                cv2.putText(frame, option["title"], (120, y + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Option description (compact, wrapped if needed)
                desc = option["desc"]
                if len(desc) > 45:
                    desc = desc[:42] + "..."
                cv2.putText(frame, desc, (120, y + 65), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)
            
            # Instructions (compact for 640x480)
            cv2.rectangle(frame, (0, h - 50), (w, h), (30, 30, 30), -1)
            instructions = "UP/DOWN: Navigate | ENTER: Select | ESC: Quit"
            (inst_w, _), _ = cv2.getTextSize(instructions, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.putText(frame, instructions, ((w - inst_w) // 2, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            cv2.imshow("Login Menu", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Handle input
            if key == 82 or key == 0:  # Up arrow
                selected_option = (selected_option - 1) % len(options)
            elif key == 84 or key == 1:  # Down arrow
                selected_option = (selected_option + 1) % len(options)
            elif key == ord('1'):
                selected_option = 0
                key = ord('\r')  # Trigger selection
            elif key == ord('2'):
                selected_option = 1
                key = ord('\r')
            elif key == ord('3'):
                selected_option = 2
                key = ord('\r')
            elif key == 27:  # ESC to quit
                cv2.destroyWindow("Login Menu")
                return None
            
            if key == ord('\r') or key == ord('\n'):  # Enter
                cv2.destroyWindow("Login Menu")
                return options[selected_option]["key"]
        
        return None
    
    def get_name_from_gui(self):
        """Get user name via OpenCV GUI (no Tkinter to avoid macOS issues)"""
        self.logger.info("Getting user name via OpenCV input...")
        
        user_input = ""
        cursor_visible = True
        last_blink = time.time()
        
        while True:
            # Get frame
            success, frame = self.camera.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
            else:
                frame = cv2.flip(frame, 1)
            
            h, w = frame.shape[:2]
            
            # Semi-transparent overlay
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (20, 20, 20), -1)
            cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
            
            # Title
            title = "NEW USER REGISTRATION"
            (title_w, _), _ = cv2.getTextSize(title, cv2.FONT_HERSHEY_DUPLEX, 0.8, 2)
            cv2.putText(frame, title, ((w - title_w) // 2, 60), 
                       cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 255), 2)
            
            # Instruction
            instruction = "Enter your full name:"
            (inst_w, _), _ = cv2.getTextSize(instruction, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
            cv2.putText(frame, instruction, ((w - inst_w) // 2, 110), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Input box
            box_y = 140
            box_height = 60
            cv2.rectangle(frame, (50, box_y), (w - 50, box_y + box_height), (60, 60, 60), -1)
            cv2.rectangle(frame, (50, box_y), (w - 50, box_y + box_height), (100, 100, 255), 2)
            
            # Display input text with cursor
            display_text = user_input
            if cursor_visible:
                display_text += "|"
            
            # Blink cursor
            if time.time() - last_blink > 0.5:
                cursor_visible = not cursor_visible
                last_blink = time.time()
            
            # Truncate if too long for display
            if len(display_text) > 30:
                display_text = display_text[-30:]
            
            cv2.putText(frame, display_text, (65, box_y + 38), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Character count
            char_info = f"{len(user_input)} characters"
            cv2.putText(frame, char_info, (w - 150, box_y + box_height + 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
            
            # Instructions at bottom
            cv2.rectangle(frame, (0, h - 80), (w, h), (30, 30, 30), -1)
            
            instructions = [
                "Type your name using keyboard",
                "ENTER: Confirm | ESC: Cancel | BACKSPACE: Delete"
            ]
            
            y_pos = h - 60
            for inst in instructions:
                (inst_w, _), _ = cv2.getTextSize(inst, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.putText(frame, inst, ((w - inst_w) // 2, y_pos), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                y_pos += 20
            
            cv2.imshow("User Registration", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Handle keyboard input
            if key == 27:  # ESC - Cancel
                cv2.destroyWindow("User Registration")
                self.logger.info("Registration cancelled by user")
                return None
            elif key == 13 or key == 10:  # ENTER - Confirm
                if user_input.strip():
                    cv2.destroyWindow("User Registration")
                    return user_input.strip()
                else:
                    # Flash error - no name entered
                    error_frame = frame.copy()
                    cv2.rectangle(error_frame, (50, box_y), (w - 50, box_y + box_height), (0, 0, 255), 3)
                    cv2.putText(error_frame, "Please enter a name!", (65, box_y - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    cv2.imshow("User Registration", error_frame)
                    cv2.waitKey(500)
            elif key == 8 or key == 127:  # BACKSPACE
                user_input = user_input[:-1]
                cursor_visible = True
                last_blink = time.time()
            elif key != 255 and key != 0:  # Valid character
                # Allow alphanumeric, space, and common punctuation
                char = chr(key)
                if char.isprintable() and (char.isalnum() or char in ' .-_'):
                    if len(user_input) < 50:  # Max length
                        user_input += char
                        cursor_visible = True
                        last_blink = time.time()
        
        return None
    
    def run_registration(self):
        """Handle new user registration with full GUI"""
        self.logger.info("Starting registration process...")
        
        # Get name via GUI
        user_name = self.get_name_from_gui()
        if not user_name:
            self.logger.info("Registration cancelled - no name provided")
            return False
        
        self.logger.info(f"Registering: {user_name}")
        
        captured_frame = None
        face_detected = False
        registration_stage = "DETECTING"  # DETECTING, CAPTURED, CONFIRMED
        
        while True:
            frame_start = time.time()
            
            success, frame = self.camera.read()
            if not success:
                continue
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Detect face in real-time
            face_locations = self.face_detector.detect_faces(frame)
            face_detected = len(face_locations) > 0
            
            # Draw face detection boxes and status
            if face_locations:
                for face_loc in face_locations:
                    if registration_stage == "CAPTURED":
                        color = (0, 255, 255)  # Yellow for captured
                    else:
                        color = (0, 255, 0)  # Green for detected
                    self.face_detector.draw_face_box(frame, face_loc, "", color)
                
                # Face detected indicator (compact for 640x480)
                cv2.rectangle(frame, (10, 10), (200, 50), (0, 255, 0), -1)
                cv2.putText(frame, "FACE OK", (25, 37),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
                
                # Registration tips
                if registration_stage == "DETECTING":
                    cv2.rectangle(frame, (w-250, 10), (w-10, 90), (50, 50, 50), -1)
                    cv2.rectangle(frame, (w-250, 10), (w-10, 90), (0, 255, 0), 2)
                    cv2.putText(frame, "Tips:", (w-240, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    cv2.putText(frame, "Look at camera", (w-240, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                    cv2.putText(frame, "Good lighting", (w-240, 66), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                    cv2.putText(frame, "Center face", (w-240, 82), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            else:
                # No face indicator (compact for 640x480)
                cv2.rectangle(frame, (10, 10), (200, 50), (0, 0, 255), -1)
                cv2.putText(frame, "NO FACE", (25, 37),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Registration info (compact footer for 640x480)
            cv2.rectangle(frame, (0, h-65), (w, h), (40, 40, 40), -1)
            
            # Truncate name if too long
            display_name = user_name if len(user_name) < 18 else user_name[:15] + "..."
            cv2.putText(frame, f"User: {display_name}", (10, h-46),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            
            if registration_stage == "DETECTING":
                cv2.putText(frame, "SPACE: Capture | ESC: Back to Menu", (10, h-26),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
            elif registration_stage == "CAPTURED":
                cv2.putText(frame, "ENTER: OK | SPACE: Retry | ESC: Back", (10, h-26),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
            
            cv2.putText(frame, registration_stage, (10, h-6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
            
            # FPS (compact for 640x480)
            fps = 1 / (time.time() - frame_start) if time.time() - frame_start > 0 else 0
            cv2.putText(frame, f"FPS:{int(fps)}", (w-80, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            cv2.imshow("Registration - 60 FPS", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):  # Space to capture
                if face_detected:
                    captured_frame = frame.copy()
                    registration_stage = "CAPTURED"
                    # Save captured image
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    img_filename = f"registration_{user_name}_{timestamp}.jpg"
                    img_path = os.path.join(self.capture_dir, img_filename)
                    cv2.imwrite(img_path, captured_frame)
                    self.logger.info(f"✓ Face captured and saved: {img_filename}")
                else:
                    self.logger.warning("⚠ No face detected! Position your face in the camera.")
                
            elif key == ord('\r') or key == ord('\n'):  # Enter to confirm
                if captured_frame is not None:
                    # Show processing message
                    processing_frame = captured_frame.copy()
                    cv2.rectangle(processing_frame, (0, h//2-30), (w, h//2+30), (50, 50, 50), -1)
                    cv2.putText(processing_frame, "Processing...", (w//2-80, h//2+10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                    cv2.imshow("Registration - 60 FPS", processing_frame)
                    cv2.waitKey(100)
                    
                    # Generate unique username from name
                    username = user_name.lower().replace(" ", "_")
                    success, message = self.auth_manager.register_user(captured_frame, username, user_name)
                    self.logger.info(message)
                    
                    if success:
                        # Show success message on frame (compact for 640x480)
                        success_frame = captured_frame.copy()
                        cv2.rectangle(success_frame, (0, 0), (w, h), (0, 255, 0), 15)
                        cv2.putText(success_frame, "SUCCESS!", (w//2-85, h//2),
                                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                        cv2.putText(success_frame, "Registration Complete!", (w//2-130, h//2+40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        cv2.imshow("Registration - 60 FPS", success_frame)
                        cv2.waitKey(1500)
                        
                        self.notifications.registration_success(user_name)
                        self.authenticated = True
                        self.auth_manager.is_authenticated = True
                        self.auth_manager.current_user = username
                        cv2.destroyWindow("Registration - 60 FPS")
                        return True
                    else:
                        self.logger.error(f"Registration failed: {message}")
                        # Show error
                        error_frame = captured_frame.copy()
                        cv2.rectangle(error_frame, (0, 0), (w, h), (0, 0, 255), 15)
                        cv2.putText(error_frame, "FAILED!", (w//2-70, h//2),
                                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
                        cv2.putText(error_frame, message[:40], (w//2-150, h//2+40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                        cv2.imshow("Registration - 60 FPS", error_frame)
                        cv2.waitKey(1500)
                        registration_stage = "DETECTING"
                else:
                    self.logger.warning("⚠ No face captured. Press SPACE first.")
                    
            elif key == 27:  # ESC - Back to menu
                self.logger.info("Registration cancelled - returning to menu")
                cv2.destroyWindow("Registration - 60 FPS")
                return False
            
            # Maintain 60 FPS
            elapsed = time.time() - frame_start
            if elapsed < self.frame_delay:
                time.sleep(self.frame_delay - elapsed)
    
    def show_user_management(self):
        """Show user management interface"""
        self.logger.info("Opening user management...")
        
        # Get a frame for display
        success, frame = self.camera.read()
        if not success:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
        else:
            frame = cv2.flip(frame, 1)
        
        while True:
            # Get fresh frame
            success, base_frame = self.camera.read()
            if success:
                base_frame = cv2.flip(base_frame, 1)
            else:
                base_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            
            # Get current users
            users_list = self.auth_manager.user_db.list_users()
            
            # Draw UI
            display_frame = self.user_manager_ui.draw_user_list(base_frame)
            cv2.imshow("User Management", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Handle input
            action = self.user_manager_ui.handle_key(key, users_list)
            
            if action == 'delete':
                if users_list and self.user_manager_ui.selected_index < len(users_list):
                    username, full_name = users_list[self.user_manager_ui.selected_index]
                    
                    # Confirm deletion
                    if self.user_manager_ui.confirm_delete(display_frame.copy(), username, full_name):
                        success = self.auth_manager.user_db.remove_user(username)
                        if success:
                            self.logger.info(f"✓ User '{full_name}' deleted")
                            # Reset selection
                            self.user_manager_ui.selected_index = 0
                            self.user_manager_ui.scroll_offset = 0
                        else:
                            self.logger.error(f"Failed to delete user '{full_name}'")
            
            elif action == 'refresh':
                self.logger.info("Refreshing user list...")
                # Just continue to next iteration
            
            elif action == 'close':
                cv2.destroyWindow("User Management")
                break
    
    def run_authentication(self):
        """Handle user authentication (login) with full GUI feedback"""
        self.logger.info("Starting authentication...")
        
        timeout_start = time.time()
        self.last_db_check = time.time()
        
        while True:
            frame_start = time.time()
            
            success, frame = self.camera.read()
            if not success:
                continue
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Check for new users in database periodically
            current_time = time.time()
            if current_time - self.last_db_check > self.db_check_interval:
                self.last_db_check = current_time
                user_count = len(self.auth_manager.user_db.get_all_users())
                # Silent check, no logging spam
            
            # Check timeout
            elapsed = time.time() - timeout_start
            if elapsed > Config.AUTO_LOGIN_TIMEOUT:
                self.logger.warning("Login timeout - returning to menu")
                # Show timeout message
                timeout_frame = frame.copy()
                cv2.rectangle(timeout_frame, (50, h//2-50), (w-50, h//2+50), (0, 0, 255), -1)
                cv2.putText(timeout_frame, "Login Timeout", (w//2-90, h//2-10),
                           cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2)
                cv2.putText(timeout_frame, "Returning to menu...", (w//2-110, h//2+20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                cv2.imshow("Authentication - 60 FPS", timeout_frame)
                cv2.waitKey(2000)
                cv2.destroyWindow("Authentication - 60 FPS")
                return False
            
            # Detect face first for visualization
            face_locations = self.face_detector.detect_faces(frame)
            face_detected = len(face_locations) > 0
            
            # Check if max attempts reached
            if self.auth_manager.failed_attempts >= Config.MAX_AUTH_ATTEMPTS:
                self.logger.warning("Max attempts reached - returning to menu")
                # Show max attempts message (compact for 640x480)
                max_attempts_frame = frame.copy()
                cv2.rectangle(max_attempts_frame, (50, h//2-50), (w-50, h//2+50), (0, 0, 200), -1)
                cv2.rectangle(max_attempts_frame, (50, h//2-50), (w-50, h//2+50), (0, 0, 255), 3)
                cv2.putText(max_attempts_frame, "Max Attempts", (w//2-80, h//2-10),
                           cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(max_attempts_frame, "Back to menu...", (w//2-75, h//2+20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.imshow("Authentication - 60 FPS", max_attempts_frame)
                cv2.waitKey(2000)
                cv2.destroyWindow("Authentication - 60 FPS")
                self.auth_manager.failed_attempts = 0  # Reset for next time
                return False
            
            # Try authentication
            auth_success, username, message = self.auth_manager.authenticate(frame)
            
            # Visual feedback
            if face_detected:
                for face_loc in face_locations:
                    color = (0, 255, 0) if auth_success else (255, 165, 0)
                    self.face_detector.draw_face_box(frame, face_loc, "", color)
                
                # Face detected indicator (compact for 640x480)
                if not auth_success:
                    cv2.rectangle(frame, (10, 10), (200, 50), (255, 165, 0), -1)
                    cv2.putText(frame, "ANALYZING", (25, 37),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            else:
                # No face indicator (compact for 640x480)
                cv2.rectangle(frame, (10, 10), (200, 50), (0, 0, 255), -1)
                cv2.putText(frame, "NO FACE", (25, 37),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Auth message at bottom (compact for 640x480)
            cv2.rectangle(frame, (0, h-70), (w, h), (40, 40, 40), -1)
            
            # Truncate message if too long
            display_msg = message if len(message) < 55 else message[:52] + "..."
            msg_color = (0, 255, 0) if auth_success else (255, 255, 255)
            cv2.putText(frame, display_msg, (10, h-48),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, msg_color, 1)
            
            # Show registered user count and attempts (compact - fit in 640x480)
            user_count = len(self.auth_manager.user_db.get_all_users())
            attempts_left = Config.MAX_AUTH_ATTEMPTS - self.auth_manager.failed_attempts
            cv2.putText(frame, f"Users:{user_count} | Try:{attempts_left}/10", (10, h-28),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 255, 150), 1)
            
            # Better instructions with keyboard shortcuts (compact)
            cv2.putText(frame, "ESC:Menu | R:New | M:Manage", (10, h-8),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            
            # FPS (compact for 640x480)
            fps = 1 / (time.time() - frame_start) if time.time() - frame_start > 0 else 0
            cv2.putText(frame, f"FPS:{int(fps)}", (w-80, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            cv2.imshow("Authentication - 60 FPS", frame)
            
            if auth_success:
                # Save authenticated frame
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                img_filename = f"auth_success_{username}_{timestamp}.jpg"
                img_path = os.path.join(self.capture_dir, img_filename)
                cv2.imwrite(img_path, frame)
                
                # Show success (compact for 640x480)
                success_frame = frame.copy()
                cv2.rectangle(success_frame, (0, 0), (w, h), (0, 255, 0), 15)
                cv2.putText(success_frame, "LOGIN SUCCESS!", (w//2-105, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)
                cv2.imshow("Authentication - 60 FPS", success_frame)
                cv2.waitKey(1500)
                
                self.logger.info(f"✓ Authentication successful: {username}")
                self.logger.info(f"✓ Auth image saved: {img_filename}")
                self.notifications.login_success(username)
                self.authenticated = True
                self.auth_manager.failed_attempts = 0  # Reset attempts on success
                cv2.destroyWindow("Authentication - 60 FPS")
                return True
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC - Back to menu
                self.logger.info("User cancelled authentication - returning to menu")
                cv2.destroyWindow("Authentication - 60 FPS")
                return False
            elif key == ord('r') or key == ord('R'):  # Register new user
                cv2.destroyWindow("Authentication - 60 FPS")
                reg_success = self.run_registration()
                if not reg_success:
                    # Registration cancelled, go back to auth
                    timeout_start = time.time()  # Reset timeout
                    continue
                else:
                    # Registration successful, proceed
                    return True
            elif key == ord('m') or key == ord('M'):  # Manage users
                cv2.destroyWindow("Authentication - 60 FPS")
                self.show_user_management()
                # Return to auth screen
                cv2.destroyAllWindows()
                timeout_start = time.time()  # Reset timeout
                self.auth_manager.failed_attempts = 0  # Reset attempts
                continue
            
            # Maintain 60 FPS
            elapsed = time.time() - frame_start
            if elapsed < self.frame_delay:
                time.sleep(self.frame_delay - elapsed)
    
    def show_info_screen(self):
        """Display app information and credits"""
        self.logger.info("Showing app information...")
        
        while True:
            success, frame = self.camera.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
            else:
                frame = cv2.flip(frame, 1)
            
            h, w = frame.shape[:2]
            
            # Semi-transparent overlay
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (20, 20, 20), -1)
            cv2.addWeighted(overlay, 0.90, frame, 0.10, 0, frame)
            
            # Title
            title = "AUTHWAVE"
            (title_w, _), _ = cv2.getTextSize(title, cv2.FONT_HERSHEY_DUPLEX, 1.2, 3)
            cv2.putText(frame, title, ((w - title_w) // 2, 60), 
                       cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 3)
            
            # Version & Description
            version = "v1.0 - Gesture Control System"
            (ver_w, _), _ = cv2.getTextSize(version, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
            cv2.putText(frame, version, ((w - ver_w) // 2, 95), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)
            
            # Info box
            box_y = 120
            cv2.rectangle(frame, (40, box_y), (w - 40, box_y + 240), (40, 40, 40), -1)
            cv2.rectangle(frame, (40, box_y), (w - 40, box_y + 240), (100, 100, 255), 2)
            
            # Description
            y_pos = box_y + 30
            description = [
                "Advanced gesture control system with",
                "face authentication. Control your",
                "computer using hand gestures.",
            ]
            for line in description:
                (line_w, _), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.putText(frame, line, ((w - line_w) // 2, y_pos), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                y_pos += 25
            
            # Divider
            cv2.line(frame, (60, y_pos + 5), (w - 60, y_pos + 5), (80, 80, 80), 1)
            y_pos += 25
            
            # Credits header
            cv2.putText(frame, "DEVELOPED BY", (w // 2 - 65, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            y_pos += 30
            
            # Team members
            team = [
                "Nilesh Sarkar",
                "Dhanush L",
                "Hemanth Y"
            ]
            for member in team:
                (mem_w, _), _ = cv2.getTextSize(member, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
                cv2.putText(frame, member, ((w - mem_w) // 2, y_pos), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                y_pos += 25
            
            # Copyright at bottom
            copyright_text = "(c) 2026 Moog India Technology Centre"
            (copy_w, _), _ = cv2.getTextSize(copyright_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.putText(frame, copyright_text, ((w - copy_w) // 2, h - 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 100, 100), 1)
            
            org_text = "All Rights Reserved"
            (org_w, _), _ = cv2.getTextSize(org_text, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
            cv2.putText(frame, org_text, ((w - org_w) // 2, h - 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (80, 80, 80), 1)
            
            # Exit instruction
            exit_text = "Press ESC to return"
            (exit_w, _), _ = cv2.getTextSize(exit_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.putText(frame, exit_text, ((w - exit_w) // 2, h - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 255, 150), 1)
            
            cv2.imshow("About Authwave", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC pressed
                cv2.destroyWindow("About Authwave")
                break
    
    def run_gesture_control(self):
        """Main gesture control loop at 60 FPS"""
        self.logger.info("Gesture control active!")
        self.logger.info(f"Screen: {Config.SCREEN_WIDTH}x{Config.SCREEN_HEIGHT}")
        self.logger.info("Controls: Q=Quit, L=Logout, C=Capture, M=Manage, I=Info")
        
        self.last_db_check = time.time()
        
        while self.running:
            frame_start = time.time()
            
            # Capture frame
            success, frame = self.camera.read()
            if not success:
                continue
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Check for database updates periodically
            current_time = time.time()
            if current_time - self.last_db_check > self.db_check_interval:
                self.last_db_check = current_time
                # Refresh user list silently
                user_count = len(self.auth_manager.user_db.get_all_users())
            
            # Background verification with warnings
            if self.verification_service.should_verify():
                verified, message, warning_level = self.verification_service.verify(frame)
                
                # Handle warnings
                if warning_level > 0:
                    self.logger.warning(f"Verification warning (Level {warning_level}): {message}")
                    self.notifications.verification_warning(warning_level, message)
                    
                    # Draw warning overlay on frame
                    h, w = frame.shape[:2]
                    if warning_level == 1:
                        # First warning - yellow border
                        cv2.rectangle(frame, (0, 0), (w, h), (0, 255, 255), 10)
                        cv2.rectangle(frame, (20, 20), (w-20, 100), (0, 200, 200), -1)
                        cv2.putText(frame, "WARNING!", (w//2-80, 55), 
                                   cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 0, 0), 3)
                        cv2.putText(frame, "User Not Recognized", (w//2-130, 85), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
                    elif warning_level == 2:
                        # Final warning - red border with countdown
                        cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 15)
                        cv2.rectangle(frame, (20, 20), (w-20, 100), (0, 0, 200), -1)
                        cv2.putText(frame, "FINAL WARNING!", (w//2-110, 55), 
                                   cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 3)
                        cv2.putText(frame, message, (w//2-150, 85), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                if not verified:
                    self.logger.warning(message)
                    # Show logout notification
                    self.notifications.verification_failed()
                    # Show on-screen message
                    logout_frame = frame.copy()
                    cv2.rectangle(logout_frame, (50, h//2-60), (w-50, h//2+60), (0, 0, 200), -1)
                    cv2.rectangle(logout_frame, (50, h//2-60), (w-50, h//2+60), (0, 0, 255), 4)
                    cv2.putText(logout_frame, "VERIFICATION FAILED", (w//2-120, h//2-15),
                               cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(logout_frame, "Logging out...", (w//2-70, h//2+20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                    cv2.imshow("Gesture Control - 60 FPS", logout_frame)
                    cv2.waitKey(2000)
                    self.authenticated = False
                    break
            
            # Detect hands
            hands_landmarks = self.hand_detector.process(frame)
            
            status = {}
            
            if hands_landmarks:
                # Process gestures
                status = self.cursor_controller.process_hands(hands_landmarks)
                
                num_hands = status.get("num_hands", 0)
                
                if num_hands == 1:
                    # Draw single hand
                    self.renderer.draw_roi(frame, status.get("roi"))
                    self.renderer.draw_hand_skeleton(frame, status.get("landmarks"))
                    self.renderer.draw_gesture_indicator(frame, status)
                    
                    # Draw state
                    state = status.get("state", "")
                    color_map = {
                        "MOVE": Config.COLOR_POINTER,
                        "PINCH": (0, 255, 255),
                        "DRAG": Config.COLOR_CLICK,
                        "SCROLLING": Config.COLOR_SCROLL
                    }
                    color = color_map.get(state, Config.COLOR_POINTER)
                    self.renderer.draw_status_text(frame, state, color)
                    
                elif num_hands == 2:
                    # Draw both hands
                    self.renderer.draw_hand_skeleton(frame, status.get("hand1_landmarks"))
                    self.renderer.draw_hand_skeleton(frame, status.get("hand2_landmarks"))
                    self.renderer.draw_zoom_indicator(frame, status)
                    
                    # Draw zoom state
                    state = status.get("state", "")
                    self.renderer.draw_status_text(frame, state, Config.COLOR_ZOOM)
            
            # FPS counter
            fps = 1 / (time.time() - frame_start) if time.time() - frame_start > 0 else 0
            self.renderer.draw_fps(frame, fps)
            
            # Auth status - get user's full name
            display_name = self.auth_manager.current_user
            if self.auth_manager.current_user:
                user_profile = self.auth_manager.user_db.get_user(self.auth_manager.current_user)
                if user_profile and isinstance(user_profile, dict):
                    display_name = user_profile.get('name', self.auth_manager.current_user)
            
            self.renderer.draw_auth_status(
                frame, 
                self.auth_manager.is_authenticated, 
                display_name
            )
            
            # Add control hint at bottom (compact for 640x480)
            cv2.rectangle(frame, (0, h-25), (w, h), (30, 30, 30), -1)
            cv2.putText(frame, "ESC:Menu | Q:Quit | L:Logout | C:Capture", (10, h-8),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            
            # Display
            cv2.imshow("Gesture Control - 60 FPS", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC - Back to menu
                self.logger.info("User requested return to menu")
                self.notifications.logout("Returned to menu")
                self.authenticated = False
                break
            elif key == ord('q'):
                self.running = False
            elif key == ord('l'):  # Logout
                self.logger.info("Manual logout")
                self.notifications.logout("Manual logout")
                self.authenticated = False
                break
            elif key == ord('m') or key == ord('M'):  # User management
                self.logger.info("Opening user management...")
                cv2.destroyWindow("Gesture Control - 60 FPS")
                self.show_user_management()
                # Resume gesture control
                continue
            elif key == ord('i') or key == ord('I'):  # Show info
                self.logger.info("Showing app information...")
                cv2.destroyWindow("Gesture Control - 60 FPS")
                self.show_info_screen()
                # Resume gesture control
                continue
            elif key == ord('c'):  # Manual capture
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                img_filename = f"manual_capture_{timestamp}.jpg"
                img_path = os.path.join(self.capture_dir, img_filename)
                cv2.imwrite(img_path, frame)
                self.logger.info(f"✓ Frame captured: {img_filename}")
                # Visual feedback
                capture_frame = frame.copy()
                cv2.rectangle(capture_frame, (w//2-150, h//2-50), (w//2+150, h//2+50), (0, 255, 0), -1)
                cv2.putText(capture_frame, "CAPTURED!", (w//2-100, h//2+15),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3)
                cv2.imshow("Gesture Control - 60 FPS", capture_frame)
                cv2.waitKey(300)
            
            # Maintain 60 FPS
            elapsed = time.time() - frame_start
            if elapsed < self.frame_delay:
                time.sleep(self.frame_delay - elapsed)
    
    def show_transition_screen(self, message, duration=2.0):
        """Show a transition screen with a message"""
        start_time = time.time()
        
        while time.time() - start_time < duration:
            success, frame = self.camera.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
            else:
                frame = cv2.flip(frame, 1)
            
            h, w = frame.shape[:2]
            
            # Semi-transparent overlay
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (30, 30, 30), -1)
            cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
            
            # Message (compact for 640x480)
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.9
            thickness = 2
            (text_w, text_h), _ = cv2.getTextSize(message, font, font_scale, thickness)
            x = (w - text_w) // 2
            y = (h + text_h) // 2
            
            # Pulsing effect
            elapsed = time.time() - start_time
            pulse = int(255 * (0.7 + 0.3 * abs(np.sin(elapsed * 3))))
            
            cv2.putText(frame, message, (x, y), font, font_scale, (0, pulse, pulse), thickness)
            
            # Loading dots (compact)
            dots = "." * (int(elapsed * 2) % 4)
            cv2.putText(frame, dots, (x + text_w + 10, y), font, font_scale, (0, pulse, pulse), thickness)
            
            cv2.imshow("Gesture Control System", frame)
            cv2.waitKey(30)
        
        cv2.destroyWindow("Gesture Control System")
    
    def run(self):
        """Main application loop with splash screen and login menu"""
        if not self.initialize():
            self.logger.error("Failed to initialize. Exiting.")
            return
        
        try:
            # Clean up old images from previous sessions
            self.logger.info("Cleaning up old captured images...")
            self.cleanup_session_images()
            
            # Show splash screen
            self.show_splash_screen()
            
            # Show login menu
            selected_option = self.show_login_menu()
            
            if selected_option is None:
                self.logger.info("User quit from menu")
                return
            
            # Handle selected option
            if selected_option == "new":
                self.logger.info("User selected: New User Registration")
                self.show_transition_screen("Preparing Registration", 2.0)
                
                if not self.run_registration():
                    self.logger.info("Registration cancelled - returning to menu")
                    # Loop back to menu
                    cv2.destroyAllWindows()
                    time.sleep(0.5)
                    return self.run()
                
                # Wait before starting gesture control
                self.show_transition_screen("Registration Successful!", 2.5)
                
            elif selected_option == "existing":
                self.logger.info("User selected: Existing User Login")
                
                # Check if users exist
                if not self.auth_manager.has_registered_users():
                    self.logger.warning("No registered users found!")
                    self.show_transition_screen("No Users Found - Please Register", 2.0)
                    
                    # Offer registration
                    if not self.run_registration():
                        self.logger.info("Registration cancelled - returning to menu")
                        cv2.destroyAllWindows()
                        time.sleep(0.5)
                        return self.run()
                    
                    self.show_transition_screen("Registration Successful!", 2.5)
                else:
                    self.show_transition_screen("Starting Face Recognition", 2.0)
                    
                    if not self.run_authentication():
                        self.logger.info("Authentication failed or cancelled - returning to menu")
                        cv2.destroyAllWindows()
                        time.sleep(0.5)
                        return self.run()
                    
                    # Wait before starting gesture control
                    self.show_transition_screen("Authentication Successful!", 2.5)
            
            elif selected_option == "manage":
                self.logger.info("User selected: Manage Users")
                self.show_user_management()
                
                # After management, return to login menu
                cv2.destroyAllWindows()
                time.sleep(0.5)
                return self.run()
            
            # Start gesture control
            cv2.destroyAllWindows()
            self.show_transition_screen("Starting Gesture Control", 2.0)
            
            self.running = True
            self.run_gesture_control()
            
            # After gesture control ends, return to login menu
            self.logger.info("Gesture control ended - returning to login menu")
            cv2.destroyAllWindows()
            time.sleep(0.5)
            return self.run()
            
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources and session data"""
        self.logger.info("Shutting down...")
        
        # Clean up temporary captured images from this session
        self.cleanup_session_images()
        
        if self.camera:
            self.camera.release()
        cv2.destroyAllWindows()
        self.logger.info("Shutdown complete")
    
    def cleanup_session_images(self):
        """Delete all captured images except essential ones (registration and latest auth)"""
        try:
            if not os.path.exists(self.capture_dir):
                return
            
            deleted_count = 0
            kept_count = 0
            
            # First pass: identify files to keep
            files_to_keep = set()
            auth_images_by_user = {}
            
            # Scan all files
            for filename in os.listdir(self.capture_dir):
                file_path = os.path.join(self.capture_dir, filename)
                
                # Skip if not a file
                if not os.path.isfile(file_path):
                    continue
                
                # Always keep registration images
                if 'registration_' in filename:
                    files_to_keep.add(file_path)
                    continue
                
                # Track auth_success images - keep only latest per user
                if 'auth_success_' in filename:
                    # Extract username from filename (auth_success_username_timestamp.jpg)
                    parts = filename.split('_')
                    if len(parts) >= 3:
                        username = parts[2]
                        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                        
                        # Keep track of latest auth image per user
                        if username not in auth_images_by_user or file_time > auth_images_by_user[username][1]:
                            auth_images_by_user[username] = (file_path, file_time)
            
            # Add latest auth images to keep list
            for file_path, _ in auth_images_by_user.values():
                files_to_keep.add(file_path)
            
            # Second pass: delete everything not in keep list
            for filename in os.listdir(self.capture_dir):
                file_path = os.path.join(self.capture_dir, filename)
                
                if not os.path.isfile(file_path):
                    continue
                
                if file_path in files_to_keep:
                    kept_count += 1
                else:
                    os.remove(file_path)
                    deleted_count += 1
            
            auth_kept = len(auth_images_by_user)
            reg_kept = kept_count - auth_kept
            
            if deleted_count > 0 or kept_count > 0:
                self.logger.info(f"Cleanup: Removed {deleted_count} temp images, kept {reg_kept} registration + {auth_kept} auth images")
        
        except Exception as e:
            self.logger.error(f"Error cleaning up session images: {e}")


def main():
    """Entry point"""
    print("=" * 70)
    print(" Authwave - Gesture Control System")
    print("  Copyright (c) 2026 Moog India Technology Centre")
    print("  Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y")
    print("  All Rights Reserved")
    print("=" * 70)
    print()
    
    app = GestureControlApp()
    app.run()


if __name__ == "__main__":
    main()
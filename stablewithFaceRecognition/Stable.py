import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import time
import math
import threading
from collections import deque

# ==============================================================================
#                           SYSTEM CONFIGURATION
# ==============================================================================
class Config:
    # Camera Settings
    CAM_WIDTH, CAM_HEIGHT = 640, 480
    FPS = 60
    
    # Screen Settings
    SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
    
    # Smoothing & Filtering (OneEuroFilter parameters)
    ONE_EURO_BETA = 2.0
    ONE_EURO_MIN_CUTOFF = 0.8 
    
    # Rotation Correction
    TILT_ANGLE_DEG = -20
    
    # Interaction Area
    ROI_SCALE = 0.65
    
    # Hysteresis Thresholds
    PINCH_DOWN_THRESH = 0.035
    PINCH_UP_THRESH = 0.050
    
    # Precision Stabilization
    PINCH_STABILIZE_DIST = 0.08 
    STABILIZE_FACTOR = 0.2
    
    # Scroll Physics
    SCROLL_SENSITIVITY = 10
    SCROLL_DEADZONE = 0.02
    
    # Timings
    DOUBLE_CLICK_TIMEOUT = 0.25
    DRAG_ACTIVATION_TIME = 0.3

    # Visuals
    COLOR_POINTER = (0, 255, 120)
    COLOR_CLICK = (0, 100, 255)
    COLOR_SCROLL = (255, 0, 255)

    # PyAutoGUI Optimization
    pyautogui.PAUSE = 0
    pyautogui.FAILSAFE = False


# ==============================================================================
#                       1. LOW-LATENCY CAMERA THREAD
# ==============================================================================
class ThreadedCamera:
    def __init__(self, src=0):
        self.cap = cv2.VideoCapture(src)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAM_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAM_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, Config.FPS)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        self.success, self.frame = self.cap.read()
        self.stopped = False
        self.lock = threading.Lock()

    def start(self):
        t = threading.Thread(target=self.update, args=(), daemon=True)
        t.start()
        return self

    def update(self):
        while not self.stopped:
            success, frame = self.cap.read()
            if success:
                with self.lock:
                    self.success = success
                    self.frame = frame
            else:
                self.stopped = True

    def read(self):
        with self.lock:
            return self.success, self.frame.copy() if self.frame is not None else None

    def release(self):
        self.stopped = True
        self.cap.release()


# ==============================================================================
#                       2. SIGNAL PROCESSING (SMOOTHING)
# ==============================================================================
class OneEuroFilter:
    def __init__(self, freq=60, mincutoff=1.0, beta=0.0, dcutoff=1.0):
        self.freq = float(freq)
        self.mincutoff = float(mincutoff)
        self.beta = float(beta)
        self.dcutoff = float(dcutoff)
        self.x_prev = 0.0
        self.dx_prev = 0.0
        self.last_time = None

    def alpha(self, cutoff, dt):
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, x, custom_beta=None):
        now = time.time()
        if self.last_time is None:
            self.last_time = now
            self.x_prev = x
            self.dx_prev = 0.0
            return x
            
        dt = now - self.last_time
        if dt <= 0: return x
        
        dx = (x - self.x_prev) / dt
        edx = self.alpha(self.dcutoff, dt) * dx + (1 - self.alpha(self.dcutoff, dt)) * self.dx_prev
        
        beta = custom_beta if custom_beta is not None else self.beta
        cutoff = self.mincutoff + beta * abs(edx)
        alpha = self.alpha(cutoff, dt)
        
        x_hat = alpha * x + (1 - alpha) * self.x_prev
        
        self.x_prev = x_hat
        self.dx_prev = edx
        self.last_time = now
        return x_hat


# ==============================================================================
#                       3. GEOMETRY & MAPPING ENGINE
# ==============================================================================
class GeometryEngine:
    @staticmethod
    def get_distance(p1, p2):
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    @staticmethod
    def rotate_point(x, y, degrees, cx=0.5, cy=0.5):
        rads = math.radians(degrees)
        cos_a = math.cos(rads)
        sin_a = math.sin(rads)
        
        tx = x - cx
        ty = y - cy
        
        rx = tx * cos_a - ty * sin_a
        ry = tx * sin_a + ty * cos_a
        
        return rx + cx, ry + cy

    @staticmethod
    def map_coordinates(norm_x, norm_y, tilt_angle=0):
        rot_x, rot_y = GeometryEngine.rotate_point(norm_x, norm_y, tilt_angle)
        
        screen_aspect = Config.SCREEN_WIDTH / Config.SCREEN_HEIGHT
        roi_w = Config.ROI_SCALE
        roi_h = roi_w * (Config.CAM_WIDTH / Config.CAM_HEIGHT) / screen_aspect
        
        roi_x_start = (1 - roi_w) / 2
        roi_y_start = (1 - roi_h) / 2
        
        safe_x = max(0, min(1, (rot_x - roi_x_start) / roi_w))
        safe_y = max(0, min(1, (rot_y - roi_y_start) / roi_h))
        
        screen_x = safe_x * Config.SCREEN_WIDTH
        screen_y = safe_y * Config.SCREEN_HEIGHT
        
        return screen_x, screen_y, (roi_x_start, roi_y_start, roi_w, roi_h)


# ==============================================================================
#                       4. STATE MACHINE & LOGIC
# ==============================================================================
class CursorController:
    def __init__(self):
        self.filter_x = OneEuroFilter(Config.FPS, Config.ONE_EURO_MIN_CUTOFF, Config.ONE_EURO_BETA)
        self.filter_y = OneEuroFilter(Config.FPS, Config.ONE_EURO_MIN_CUTOFF, Config.ONE_EURO_BETA)
        
        self.is_dragging = False
        self.is_scrolling = False
        self.pinch_start_time = 0
        self.last_click_time = 0
        self.pinch_active = False

    def process_hand(self, hand_landmarks):
        """
        Process hand landmarks - works with list of landmark objects
        """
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
            return self._handle_scroll(hand_landmarks, smooth_x, smooth_y)
            
        self.is_scrolling = False
        
        # Click / Drag Logic (Schmitt Trigger)
        if not self.pinch_active and dist_pinch < Config.PINCH_DOWN_THRESH:
            self.pinch_active = True
            self.pinch_start_time = time.time()
            
        elif self.pinch_active and dist_pinch > Config.PINCH_UP_THRESH:
            self.pinch_active = False
            if self.is_dragging:
                pyautogui.mouseUp()
                self.is_dragging = False
            else:
                if time.time() - self.pinch_start_time < Config.DRAG_ACTIVATION_TIME:
                    pyautogui.click()
        
        if self.pinch_active:
            if not self.is_dragging and (time.time() - self.pinch_start_time > Config.DRAG_ACTIVATION_TIME):
                pyautogui.mouseDown()
                self.is_dragging = True
        
        if not self.is_scrolling:
            pyautogui.moveTo(smooth_x, smooth_y, duration=0)
            
        return {
            "pos": (int(smooth_x), int(smooth_y)),
            "roi": roi_rect,
            "state": "DRAG" if self.is_dragging else ("PINCH" if self.pinch_active else "MOVE"),
            "dist": dist_pinch,
            "beta": current_beta,
            "landmarks": hand_landmarks
        }

    def _handle_scroll(self, hand_landmarks, x, y):
        if not self.is_scrolling:
            self.is_scrolling = True
            self.scroll_y_origin = hand_landmarks[9].y
            return {"pos": (x,y), "state": "SCROLL_READY", "roi": None}
            
        curr_y = hand_landmarks[9].y
        diff = self.scroll_y_origin - curr_y
        
        if abs(diff) > Config.SCROLL_DEADZONE:
            speed = int(math.copysign(pow(abs(diff) * Config.SCROLL_SENSITIVITY, 1.5), diff) * 10)
            pyautogui.scroll(speed)
            
        return {"pos": (x, y), "state": "SCROLLING", "roi": None, "dist": 0}


# ==============================================================================
#                       5. MEDIAPIPE HAND DETECTOR (NEW API)
# ==============================================================================
class HandDetector:
    """
    Wrapper for new MediaPipe API (0.10.14+)
    Uses the tasks-based hand landmarker
    """
    def __init__(self):
        # Download model if needed
        import urllib.request
        import os
        
        model_path = 'hand_landmarker.task'
        if not os.path.exists(model_path):
            print("[INFO] Downloading hand landmarker model...")
            model_url = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
            urllib.request.urlretrieve(model_url, model_path)
            print("[INFO] Model downloaded!")
        
        # Create detector
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7,
            running_mode=vision.RunningMode.VIDEO
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.timestamp = 0
        
    def process(self, frame):
        """
        Process frame and return hand landmarks
        Returns: hand_landmarks list or None
        """
        # Convert to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        # Detect (VIDEO mode requires timestamp)
        self.timestamp += 1
        result = self.detector.detect_for_video(mp_image, self.timestamp)
        
        # Return landmarks if found
        if result.hand_landmarks and len(result.hand_landmarks) > 0:
            return result.hand_landmarks[0]  # First hand
        return None


# ==============================================================================
#                       6. VISUALIZATION HELPER
# ==============================================================================
def draw_hand_landmarks(frame, landmarks):
    """
    Draw hand skeleton on frame
    """
    if landmarks is None:
        return
    
    h, w, _ = frame.shape
    
    # Draw connections
    connections = [
        (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),  # Index
        (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
        (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
        (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
        (5, 9), (9, 13), (13, 17)  # Palm
    ]
    
    for connection in connections:
        start_idx, end_idx = connection
        start = landmarks[start_idx]
        end = landmarks[end_idx]
        
        start_point = (int(start.x * w), int(start.y * h))
        end_point = (int(end.x * w), int(end.y * h))
        
        cv2.line(frame, start_point, end_point, (0, 255, 0), 2)
    
    # Draw landmarks
    for landmark in landmarks:
        cx, cy = int(landmark.x * w), int(landmark.y * h)
        cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)


# ==============================================================================
#                       7. MAIN APPLICATION
# ==============================================================================
def main():
    print("[SYSTEM] Initializing...")
    
    # Initialize camera
    cam = ThreadedCamera().start()
    time.sleep(1)  # Let camera warm up
    
    # Initialize hand detector (NEW API)
    try:
        detector = HandDetector()
        print("[INFO] Using NEW MediaPipe API (0.10.14+)")
    except Exception as e:
        print(f"[ERROR] Failed to initialize hand detector: {e}")
        print("[INFO] Make sure MediaPipe >= 0.10.14 is installed")
        return
    
    # Initialize controller
    controller = CursorController()
    
    print(f"[SYSTEM] Gesture Controller Active")
    print(f"[INFO] Screen: {Config.SCREEN_WIDTH}x{Config.SCREEN_HEIGHT}")
    print("[SYSTEM] Press 'Q' to Quit")
    
    prev_time = 0
    
    while True:
        # Capture frame
        success, frame = cam.read()
        if not success:
            continue
        
        # Mirror for intuition
        frame = cv2.flip(frame, 1)
        
        # Detect hand
        hand_landmarks = detector.process(frame)
        
        status = {}
        
        if hand_landmarks:
            # Process hand
            status = controller.process_hand(hand_landmarks)
            
            # Draw ROI
            if "roi" in status and status["roi"]:
                rx, ry, rw, rh = status["roi"]
                h, w, _ = frame.shape
                cv2.rectangle(frame, 
                             (int(rx*w), int(ry*h)), 
                             (int((rx+rw)*w), int((ry+rh)*h)), 
                             (100, 100, 100), 2)
            
            # Draw hand skeleton
            draw_hand_landmarks(frame, hand_landmarks)
            
            # Visual feedback
            h, w, _ = frame.shape
            index = hand_landmarks[8]
            cx, cy = int(index.x * w), int(index.y * h)
            
            color = Config.COLOR_POINTER
            if status.get("state") == "PINCH": 
                color = (0, 255, 255)
            elif status.get("state") == "DRAG": 
                color = Config.COLOR_CLICK
            elif status.get("state") == "SCROLLING": 
                color = Config.COLOR_SCROLL
            
            cv2.circle(frame, (cx, cy), 10, color, -1)
            
            # Precision mode indicator
            if status.get("beta", 1.0) < Config.ONE_EURO_BETA:
                cv2.putText(frame, "PRECISION", (cx+20, cy+10), 
                           cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 255), 2)
            
            # Show state
            cv2.putText(frame, status.get("state", ""), (20, 80), 
                       cv2.FONT_HERSHEY_PLAIN, 2, color, 2)

        # FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if prev_time else 0
        prev_time = curr_time
        
        cv2.putText(frame, f"FPS: {int(fps)}", (20, 40), 
                   cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)
        
        # Display
        cv2.imshow("HyperGesture", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    print("[SYSTEM] Shutdown complete")


if __name__ == "__main__":
    main()
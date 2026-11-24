# Gesture Control Codebase - Complete Overview

## 📋 Project Summary

**Gesture Control** is a **gesture control system** that allows you to control your laptop entirely with hand gestures, secured by facial recognition. It combines:
- 🖐️ **Hand gesture recognition** for cursor control, clicking, dragging, scrolling, and zooming
- 🔐 **Face authentication** with registration, login, and continuous verification
- 📹 **Real-time processing** using MediaPipe (Google's ML framework)
- 🎨 **Visual feedback** with hand skeleton overlay and gesture indicators

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────┐
│          MAIN APPLICATION (main.py)             │
│        - Initialization & Event Loop            │
└────────────┬────────────────────────────────────┘
             │
     ┌───────┴────────┬────────────┬──────────────┐
     │                │            │              │
  CAMERA           DETECTION      AUTH         CONTROL
  (camera.py)    (hand/face)    (face_auth)   (cursor)
     │                │            │              │
     ├─ ThreadedCamera│      ┌──────────────┐    │
     └ Low-latency    │      │ FaceDetector │    └─ CursorController
        capture       │      ├─ detect()    │       ├─ Single hand: Move/Click
                      │      ├─ encoding()  │       ├─ Two hands: Zoom
                      │      └─ compare()   │       └─ OneEuroFilter (smoothing)
                      │                     │
              ┌──────────────────┐    ┌──────────────┐
              │ HandDetector     │    │FaceAuthMgr   │
              │ (MediaPipe)      │    ├─ register()  │
              │ ├─ 21 landmarks  │    ├─ auth()      │
              │ ├─ 2 hands max   │    ├─ lockout     │
              │ └─ Real-time     │    └─ state       │
              └──────────────────┘                    │
                                             ┌─────────────────┐
                                             │ VerificationSvc │
                                             ├─ Continuous    │
                                             │   re-checking   │
                                             └─────────────────┘
```

---

## 📁 Directory Structure & File Explanations

### **Root Level Files**
- **`README.md`** - Project documentation with features, installation, and usage
- **`requirements.txt`** - Python dependencies
- **`CODEBASE_OVERVIEW.md`** - This file (complete documentation)

### **`/src` - Main Source Code**

**All files in `src/`**

- `src/main.py`
- `src/config/__init__.py`
- `src/config/settings.py`
- `src/core/__init__.py`
- `src/core/camera.py`
- `src/core/filters.py`
- `src/core/geometry.py`
- `src/detection/__init__.py`
- `src/detection/hand_detector.py`
- `src/detection/face_detector.py`
- `src/auth/__init__.py`
- `src/auth/face_auth.py`
- `src/auth/user_database.py`
- `src/auth/verification_service.py`
- `src/control/__init__.py`
- `src/control/cursor_controller.py`
- `src/ui/__init__.py`
- `src/ui/notifications.py`
- `src/ui/renderer.py`
- `src/ui/user_manager.py`
- `src/utils/__init__.py`
- `src/utils/logger.py`

#### **`main.py` (Entry Point) - 866 lines**
The main application orchestrator. Handles:
- **Initialization**: Sets up camera, detectors, auth system
- **Event Loop**: Main processing loop reading frames and updating state
- **Registration Flow**: Prompts user for face registration on first run
- **User Management**: Handles login/logout, session management
- **Frame Processing Pipeline**:
  1. Read frame from camera
  2. Detect faces & hands
  3. Check authentication status
  4. Process gestures
  5. Render visual feedback
  6. Display to screen
- **State Variables**:
  - `authenticated`: User authentication status
  - `user_input_name`: Current user being registered
  - `last_db_check`: Time-based state checking
- **Key Methods**:
  - `initialize()` - Set up all components
  - `run()` - Main event loop
  - `_handle_registration()` - Face capture for new users
  - `_handle_authentication()` - Login verification

---

### **`/src/config/` - Configuration Settings**

#### **`settings.py` - 124 lines**
Central configuration hub with all adjustable constants:

**Camera Settings**
- `CAM_WIDTH`, `CAM_HEIGHT` - Resolution (640x480)
- `FPS` - Target frame rate (60)
- `CAMERA_INDEX` - Which camera to use (0=default)

**Screen Settings**
- `SCREEN_WIDTH`, `SCREEN_HEIGHT` - Auto-detected from system

**Gesture Detection Thresholds**
- `PINCH_DOWN_THRESH` (0.035) - When to start a click
- `PINCH_UP_THRESH` (0.050) - When to release a click
- `PINCH_STABILIZE_DIST` (0.08) - Precision mode activation distance
- `SCROLL_SENSITIVITY` (10) - Scroll speed multiplier
- `ZOOM_SENSITIVITY` (20) - Zoom speed multiplier
- `DRAG_ACTIVATION_TIME` (0.3s) - Hold time before drag starts

**Face Authentication**
- `FACE_MATCH_TOLERANCE` (0.6) - Lower = stricter matching
- `MAX_AUTH_ATTEMPTS` (3) - Failed attempts before lockout
- `AUTH_LOCKOUT_TIME` (30s) - Lockout duration
- `RECHECK_INTERVAL` (2s) - How often to re-verify user
- `VERIFICATION_THRESHOLD` (0.66) - 2/3 samples must match

**Data Paths**
- Face encodings stored in `data/face_encodings/registered_users.pkl`

---

### **`/src/core/` - Core Processing Components**

#### **`camera.py` - 60 lines**
**ThreadedCamera Class** - Low-latency camera capture

Why threaded?
- Main thread shouldn't block on camera I/O
- Background thread continuously reads frames
- Main thread always gets latest frame (not stale)

**How it works**:
```
Background Thread: Read frames → Store in buffer
Main Thread:      Get latest frame from buffer (non-blocking)
```

**Key Features**:
- Thread-safe frame access with locks
- Single-frame buffer (old frames discarded)
- Configurable resolution & frame rate
- Minimal buffer size to reduce latency

**Methods**:
- `start()` - Start background thread
- `read()` - Get current frame (thread-safe)
- `update()` - Background loop
- `release()` - Cleanup

---

#### **`geometry.py` - 104 lines**
**GeometryEngine Class** - Coordinate transformation mathematics

**Key Problem It Solves**:
Hand tracking gives normalized coordinates (0-1) where (0,0) = top-left, (1,1) = bottom-right. Need to:
1. Rotate to correct natural hand angle
2. Map to active area (ROI - Region of Interest)
3. Scale to screen pixels
4. Handle aspect ratio differences

**Static Methods**:
- `get_distance(p1, p2)` - Calculate distance between hand points (for pinch detection)
- `rotate_point(x, y, degrees)` - Apply rotation correction
- `map_coordinates(norm_x, norm_y, tilt_angle)` - Full coordinate transformation:
  - Applies tilt correction (-20° by default)
  - Maps to ROI (65% of screen by default)
  - Scales to screen dimensions
  - Returns both screen coords AND ROI bounds
- `get_palm_center()` - Calculate palm position from landmarks

**Configuration Used**:
- `TILT_ANGLE_DEG` (-20) - Compensate for natural hand angle
- `ROI_SCALE` (0.65) - Virtual trackpad size
- `SCREEN_WIDTH/HEIGHT` - Auto-detected

---

#### **`filters.py` - 75 lines**
**OneEuroFilter Class** - Smooth, responsive cursor movement

**Problem**: Raw hand coordinates are jittery and noisy. OnEuroFilter:
- Adapts smoothing based on velocity
- Fast movement = less smoothing (responsive)
- Slow movement = more smoothing (stable)
- Implements velocity-adaptive low-pass filter

**Parameters**:
- `freq` (60) - Update frequency in Hz
- `mincutoff` (0.8) - Base smoothing level
- `beta` (2.0) - Velocity adaptation strength
  - Higher β = more responsive, less smooth
  - Lower β = more smooth, less responsive

**Key Method**:
- `filter(x, custom_beta=None)` - Apply filter to new value
  - Tracks velocity of changes
  - Dynamically adjusts cutoff frequency
  - Returns smoothed coordinate
  - Supports dynamic beta override for precision mode

**Used in**: Single-hand cursor control for X and Y coordinates

---

### **`/src/detection/` - AI Model Interfaces**

#### **`hand_detector.py` - 80 lines**
**HandDetector Class** - Wrapper around MediaPipe Hand Landmarker

**What it detects**:
- 21 landmarks per hand (joints and fingertips)
- Up to 2 hands simultaneously
- Real-time tracking in video mode

**Landmarks (21 per hand)**:
```
0  = Wrist
1-4 = Thumb (base to tip)
5-8 = Index finger
9-12 = Middle finger
13-16 = Ring finger
17-20 = Pinky finger
```

**Model Management**:
- Auto-downloads `hand_landmarker.task` from Google if missing
- Uses MediaPipe Task API (latest, more efficient)

**Key Methods**:
- `process(frame)` - Detect hands in frame
  - Input: BGR image from OpenCV
  - Output: List of hand landmarks
  - Each landmark has `.x`, `.y`, `.z` (normalized 0-1)
  - Handles video mode with timestamps

**Configuration Used**:
- Detection confidence: 0.7
- Tracking confidence: 0.7
- Max 2 hands

---

#### **`face_detector.py` - 110 lines**
**FaceDetector Class** - Face detection and recognition using `face_recognition` library (dlib-based)

**Three Main Capabilities**:

1. **Face Detection** - Locate faces in frame
   - Method: HOG (Histogram of Oriented Gradients)
   - Output: Bounding boxes (top, right, bottom, left)

2. **Face Encoding** - Convert face to 128-dimensional vector
   - Process: CNN-based face embedding
   - Output: numpy array (128 float values)
   - These encodings are stored and compared for authentication

3. **Face Comparison** - Check if two faces match
   - Calculates Euclidean distance between encodings
   - Lower distance = more similar
   - Threshold `FACE_MATCH_TOLERANCE` (0.6) determines match

**Key Methods**:
- `detect_faces(frame)` - Find all faces in frame
- `get_face_encoding(frame, face_location)` - Get 128-d embedding
- `compare_faces(known, unknown, tolerance)` - Check if match
- `draw_face_box(frame, location, label)` - Visual rendering

**Used by**: FaceAuthManager for registration and verification

---

### **`/src/auth/` - Authentication System**

#### **`user_database.py` - 199 lines**
**UserDatabase Class** - File-based database for storing user profiles

**Data Structure** (pickled to disk):
```python
{
    'username': {
        'name': 'Full Name',
        'face_encoding': numpy.array(128),  # Face encoding vector
        'registered_at': datetime,
        'last_login': datetime
    },
    ...
}
```

**File Location**: `data/face_encodings/registered_users.pkl`

**Key Methods**:
- `add_user(username, face_encoding, full_name)` - Register new user
- `get_user(username)` - Retrieve user profile
- `get_user_face_encoding(username)` - Get encoding for comparison
- `get_all_users()` - Load all users from disk
- `delete_user(username)` - Remove user
- `update_last_login(username)` - Track login times
- `list_all_usernames()` - Get all registered users
- `user_exists(username)` - Check if user registered

**Error Handling**: Try/except with file I/O errors

---

#### **`face_auth.py` - 180 lines**
**FaceAuthManager Class** - Main authentication flow orchestrator

**State Machine**:
```
[Unauthenticated] ──register──> [User Registered]
                                        │
                             ┌──────────┘
                             │ authenticate()
                             ▼
                    [Authenticated (logged in)]
                             │
                  (every 2s) │ verify()
                             ├─> Match ──> Stay logged in
                             └─> No match ──> logout()
```

**Features**:
- **Failed Attempt Tracking**: Max 3 attempts
- **Lockout System**: 30 seconds after max attempts
- **Session State**: Tracks current user and auth status

**Key Methods**:
- `register_user(frame, username, full_name)` - Register face
  - Detects face in frame
  - Creates encoding
  - Stores in database
  - Returns success/failure

- `authenticate(frame)` - Attempt login
  - Detects face
  - Compares against all registered users
  - Returns (success, username, message)
  - Implements lockout logic

- `logout()` - End session

- `is_locked_out()` - Check if in lockout period

- `has_registered_users()` - Check if DB has any users

---

#### **`verification_service.py` - 85 lines**
**VerificationService Class** - Continuous background authentication

**Why Needed?**:
- After login, verify user hasn't left (someone else at camera)
- Re-check every N seconds (2s default)
- Logout if verification fails

**Verification Logic**:
```
Every 2 seconds:
  1. Capture 3 face samples
  2. Check if >= 2/3 match logged-in user
  3. If yes: Continue session
  4. If no: Force logout
```

**Key Methods**:
- `should_verify()` - Check if time for re-verification
- `verify(frame)` - Perform verification
  - Collects samples in deque
  - Returns (verified, message)
- `reset()` - Clear verification state

**Used in**: Main loop for continuous session security

---

### **`/src/control/` - Gesture Interpretation & Cursor Control**

#### **`cursor_controller.py` - 241 lines**
**CursorController Class** - State machine for gesture-to-action mapping

This is the core gesture recognition and cursor control engine.

**Supported Gestures**:

**Single Hand Mode**:
1. **Move** - Cursor follows index finger tip
   - Uses OneEuroFilter for smooth movement
   - Maps hand coordinates to screen
   - Handles ROI (only active area works)

2. **Click** - Quick pinch (thumb + index finger touch)
   - Threshold: Distance < 0.035
   - Release threshold: Distance > 0.050 (hysteresis to prevent jitter)
   - Single click on release

3. **Drag & Drop** - Hold pinch for 0.3+ seconds
   - `mouseDown()` after 0.3s
   - `mouseUp()` on release
   - Smooth dragging while held

4. **Scroll** - Special finger combo
   - Gesture: Index + middle fingers up, ring finger down
   - Detection: Check if fingers extended/curled
   - Direction: Hand up = scroll up, hand down = scroll down
   - Speed: Velocity-based

5. **Precision Mode** - Auto-activate when fingers close
   - Activates when pinch distance < 0.08
   - Reduces beta (smoothing) for more stable movement
   - Used for fine-grained tasks

**Two Hand Mode**:
1. **Zoom In** - Move palms apart
   - Threshold: Distance increase > 0.03
   - Speed: Proportional to separation speed

2. **Zoom Out** - Bring palms closer
   - Threshold: Distance decrease > 0.03
   - Speed: Proportional to closing speed

**State Variables**:
- `is_dragging` - Currently dragging
- `is_scrolling` - Currently scrolling
- `is_zooming` - Currently zooming
- `pinch_active` - Pinch detected
- `pinch_start_time` - When pinch started (for drag timing)

**Key Methods**:
- `process_hands(hands_landmarks)` - Main entry point
  - Routes to single or two-hand handler
  - Returns status dict with state/position/visual data

- `_handle_single_hand(hand_landmarks)` - Single hand gestures
  1. Extract key landmarks (thumb, index, middle, etc.)
  2. Calculate pinch distance
  3. Map coordinates to screen (with rotation + ROI)
  4. Apply smoothing with dynamic beta
  5. Detect gesture type
  6. Execute action (move/click/drag/scroll)

- `_handle_two_hands(h1, h2)` - Zoom gesture
  - Calculate palm-to-palm distance
  - Detect increase/decrease
  - Trigger zoom in/out

- `_handle_scroll()` - Scroll gesture
  - Track Y-axis movement
  - Calculate scroll velocity
  - Execute scroll command

---

### **`/src/ui/` - Visual Feedback & User Interface**

#### **`renderer.py` - 244 lines**
**Renderer Class** - All visual overlays and feedback

**Renders**:
1. **Hand Skeleton** - 21 landmarks + 23 connections (bones)
   - Green lines = bone connections
   - Blue dots = landmark points
   - Shows hand structure in real-time

2. **ROI (Region of Interest)** - Active cursor area
   - Gray rectangle showing virtual trackpad
   - Label "Active Area"
   - Helps user understand movement boundaries

3. **Gesture Indicators** - State visualization
   - **MOVE** = Green circle (normal cursor movement)
   - **PINCH** = Yellow circle (click detected)
   - **DRAG** = Orange circle (dragging in progress)
   - **SCROLL** = Purple circle (scrolling mode)
   - **ZOOM** = Cyan circle (two-hand zoom)

4. **Pointer Position** - Where cursor will go
   - Shows mapped coordinates before actual mouse move
   - Updates in real-time

5. **FPS Display** - Performance monitoring
   - Shows frames per second
   - Helps debug performance issues

6. **Authentication Status** - Auth state display
   - User name if logged in
   - "Locked out" message if in lockout period
   - "Registering..." during setup

7. **Distance Visualization** - Pinch distance
   - Useful for calibration
   - Shows current distance vs thresholds

**Key Methods**:
- `draw_hand_skeleton(frame, landmarks)` - Draw hand structure
- `draw_roi(frame, roi_rect)` - Draw active area
- `draw_gesture_indicator(frame, status)` - Color-coded state
- `draw_pointer_position(frame, pos)` - Cursor preview
- `draw_fps(frame, fps)` - Performance counter
- `draw_auth_status(frame, auth_info)` - Login status
- `render_all(frame, status, auth_info, fps)` - Composite all overlays

---

#### **`notifications.py` - 116 lines**
**NotificationManager Class** - Cross-platform OS notifications

**Supported Platforms**:
- **macOS**: Uses `osascript` for native alerts
- **Linux**: Uses `notify-send` command
- **Windows**: Uses PowerShell + Windows.UI.Notifications

**Notification Types**:
- `login_success(username)` - "Welcome back, [name]!"
- `login_failed(message)` - Auth error message
- `logout(reason)` - "You've been logged out"

**Used by**: Main app for user feedback on auth events

**Example**:
```python
notifs = NotificationManager()
notifs.login_success("John")  # Pops system notification
```

---

#### **`user_manager.py`**
**UserManagerUI Class** - GUI for managing registered users

**Likely Features** (based on structure):
- List all registered users
- Delete users
- View registration timestamps
- System tray/menu integration

---

### **`/src/utils/` - Utility Functions**

#### **`logger.py`**
**Logger Class** - Centralized logging system

Used throughout codebase:
```python
self.logger = Logger()
self.logger.info("Starting component...")
self.logger.warning("Low performance detected")
self.logger.error("Critical failure")
```

---

## 🔄 Complete Data Flow (From Camera to Cursor)

```
1. CAPTURE
   │
   └─> ThreadedCamera.read()
       └─> Returns latest frame (640x480, BGR)

2. DETECTION
   │
   ├─> HandDetector.process(frame)
   │   └─> Returns: List of hand landmarks (21 points each)
   │
   └─> FaceDetector.detect_faces(frame)
       └─> Returns: List of face locations

3. AUTHENTICATION
   │
   ├─> If not authenticated:
   │   └─> FaceAuthManager.authenticate(frame)
   │       └─> Compare face encoding vs database
   │
   └─> If authenticated:
       └─> VerificationService.verify(frame)
           └─> Re-check every 2 seconds
           └─> Logout if no match

4. GESTURE PROCESSING
   │
   └─> CursorController.process_hands(hand_landmarks)
       │
       ├─> Extract key landmarks (thumb, index, fingers)
       ├─> Calculate distances (for pinch detection)
       ├─> GeometryEngine.map_coordinates()
       │   └─> Apply rotation + ROI mapping + screen scaling
       ├─> OneEuroFilter.filter() on X, Y
       │   └─> Smooth movement
       │
       └─> Detect gesture type:
           ├─> Move (no pinch)
           │   └─> pyautogui.moveTo(x, y)
           │
           ├─> Click (quick pinch)
           │   └─> pyautogui.click()
           │
           ├─> Drag (pinch hold > 0.3s)
           │   └─> pyautogui.mouseDown/Up()
           │
           ├─> Scroll (special finger combo)
           │   └─> pyautogui.scroll(speed)
           │
           └─> Zoom (two hands)
               └─> pyautogui.hotkey('ctrl', scroll)

5. RENDERING (UI Feedback)
   │
   └─> Renderer.render_all(frame, status, auth_info, fps)
       ├─> draw_hand_skeleton() - Show hand structure
       ├─> draw_roi() - Show active area
       ├─> draw_gesture_indicator() - Color state
       ├─> draw_fps() - Performance
       └─> Display on screen

6. DISPLAY
   │
   └─> cv2.imshow() - Show to user
```

---

## 🎮 Gesture Detection Thresholds (Fine-Tuning Parameters)

All in `src/config/settings.py`:

| Gesture | Parameter | Value | Meaning |
|---------|-----------|-------|---------|
| **Click** | `PINCH_DOWN_THRESH` | 0.035 | Distance to start detecting click |
| **Click** | `PINCH_UP_THRESH` | 0.050 | Distance to release click |
| **Drag** | `DRAG_ACTIVATION_TIME` | 0.3s | Hold time before drag starts |
| **Scroll** | `SCROLL_SENSITIVITY` | 10 | Speed multiplier |
| **Scroll** | `SCROLL_DEADZONE` | 0.02 | Minimum movement to trigger |
| **Zoom** | `ZOOM_SENSITIVITY` | 20 | Speed multiplier |
| **Zoom** | `ZOOM_DEADZONE` | 0.03 | Minimum distance change |
| **Precision** | `PINCH_STABILIZE_DIST` | 0.08 | Distance to activate precision |
| **Precision** | `STABILIZE_FACTOR` | 0.2 | Smoothing reduction |

---

## 🔐 Authentication Flow

```
STARTUP
  │
  ├─ Check database
  │
  └─ If no users registered:
     │
     ├─ Prompt: "Enter your name:"
     │
     ├─ Show: "Press SPACE to capture"
     │
     ├─ Capture face frame
     │
     ├─ FaceAuthManager.register_user()
     │   └─> Detect face
     │   └─> Create encoding
     │   └─> Store in database
     │
     └─ Auto-login!

RUNNING
  │
  ├─ Loop:
  │  │
  │  ├─ FaceAuthManager.authenticate()
  │  │  └─> If match: Login (set authenticated=True)
  │  │  └─> If no match: Failed attempt
  │  │     └─> After 3 failures: Lock for 30s
  │  │
  │  └─ If authenticated:
  │     │
  │     ├─ Show: "Welcome [Name]"
  │     │
  │     └─ Every 2s:
  │        ├─ VerificationService.verify()
  │        │  └─> Re-check if same person still there
  │        │  └─> If no match for 2/3 samples: logout()
  │        │
  │        └─ Enable gesture control
```

---

## 💾 Data Persistence

**Face Encodings Storage**:
- Location: `data/face_encodings/registered_users.pkl`
- Format: Pickled Python dictionary
- Encryption: None (stored locally, never transmitted)
- Backup: None (auto-created on registration)

**Captured Images**:
- Location: `data/captured_images/`
- Format: JPG with timestamp + username
- Examples: `gesture_nilesh_20260129_114208_850.jpg`
- Purpose: Debugging, testing, verification

---

## 🚀 Execution Flow (Main Loop)

**`src/main.py` - The main event loop:**

```python
while running:
    # 1. Capture frame from camera (threaded, non-blocking)
    success, frame = camera.read()
    
    # 2. Detect hands
    hand_landmarks = hand_detector.process(frame)
    
    # 3. Detect faces
    face_locations = face_detector.detect_faces(frame)
    
    # 4. Authentication check (on startup, every frame)
    if not authenticated:
        success, username, msg = auth_manager.authenticate(frame)
        if success:
            authenticated = True
            show_notification(f"Welcome {username}!")
    
    # 5. Verification check (every 2 seconds if authenticated)
    if authenticated and should_verify():
        verified, msg = verification_service.verify(frame)
        if not verified:
            authenticated = False
            show_notification("Logged out!")
    
    # 6. Process hand gestures (only if authenticated)
    if authenticated:
        status = cursor_controller.process_hands(hand_landmarks)
        # (Executes mouse/keyboard commands based on gestures)
    
    # 7. Render visual feedback
    renderer.render_all(frame, status, auth_info, fps)
    
    # 8. Display frame
    cv2.imshow("Gesture Control", frame)
    
    # 9. Handle keyboard
    if key == ESC or key == Q:
        running = False
```

---

## 🔧 Key Design Patterns

1. **Threaded Camera** - Prevent UI blocking on I/O
2. **State Machine** - Gesture recognition (MOVE → PINCH → DRAG)
3. **Hysteresis** - Threshold with upper/lower bounds to prevent jitter
4. **Velocity-Adaptive Filtering** - More responsive during fast movement
5. **Session Management** - Continuous verification for security
6. **Pickle Serialization** - Simple file-based database
7. **Configuration Centralization** - All constants in one place
8. **Component Separation** - Each module has single responsibility

---

## 🐛 Common Issues & Fixes

| Issue | Likely Cause | Fix |
|-------|-------------|-----|
| Cursor jittery | Filter beta too high | Lower `ONE_EURO_BETA` in settings |
| Cursor laggy | Filter beta too low | Raise `ONE_EURO_BETA` |
| Clicks not registering | Pinch threshold too tight | Raise `PINCH_DOWN_THRESH` |
| Accidental clicks | Pinch threshold too loose | Lower `PINCH_DOWN_THRESH` |
| Face not recognized | Tolerance too strict | Raise `FACE_MATCH_TOLERANCE` |
| False recognitions | Tolerance too loose | Lower `FACE_MATCH_TOLERANCE` |
| Camera not found | Wrong camera index | Set `CAMERA_INDEX` to 1 or 2 |
| Hand detection fails | Lighting too dark | Improve lighting |
| Zoom not working | Need 2 hands detected | Ensure both hands visible |

---

## 📊 Performance Considerations

- **Target FPS**: 60 (set in settings)
- **Frame Delay**: 1/60 = 16.7ms per frame
- **Bottlenecks**:
  1. Face detection (CPU-intensive)
  2. Face encoding (CNN computation)
  3. Hand detection (MediaPipe model)
- **Optimization**:
  - ThreadedCamera prevents blocking
  - Reuse face encodings (don't re-encode every frame)
  - Skip face auth every frame (only on startup)

---

## 🎯 Summary: What Each File Does

| File | Purpose | Key Class | Key Method |
|------|---------|-----------|-----------|
| `main.py` | Entry point & main loop | `GestureControlApp` | `run()` |
| `config/settings.py` | All constants | `Config` | (static values) |
| `core/camera.py` | Low-latency capture | `ThreadedCamera` | `read()` |
| `core/geometry.py` | Coordinate math | `GeometryEngine` | `map_coordinates()` |
| `core/filters.py` | Smooth tracking | `OneEuroFilter` | `filter()` |
| `detection/hand_detector.py` | Hand recognition | `HandDetector` | `process()` |
| `detection/face_detector.py` | Face recognition | `FaceDetector` | `detect_faces()`, `compare_faces()` |
| `auth/user_database.py` | User storage | `UserDatabase` | `add_user()`, `get_all_users()` |
| `auth/face_auth.py` | Auth logic | `FaceAuthManager` | `authenticate()`, `register_user()` |
| `auth/verification_service.py` | Session security | `VerificationService` | `verify()` |
| `control/cursor_controller.py` | Gesture→Action | `CursorController` | `process_hands()` |
| `ui/renderer.py` | Visual feedback | `Renderer` | `render_all()` |
| `ui/notifications.py` | OS notifications | `NotificationManager` | `send()` |
| `ui/user_manager.py` | User management UI | `UserManagerUI` | (various) |
| `utils/logger.py` | Logging | `Logger` | `info()`, `error()` |

---

## 🚀 Next Steps for Development

1. **Bug Fixes**: Test all gesture combinations for edge cases
2. **Optimization**: Profile CPU usage, reduce latency
3. **Features**: Add new gestures, settings UI, user profiles
4. **Testing**: Unit tests for geometry, filter, auth logic
5. **Documentation**: Code comments, user guide videos
6. **Security**: Encrypt face encodings, add passphrase backup

---

**That's your complete codebase!** Gesture Control is a sophisticated real-time vision system that combines hand tracking, face recognition, and computer control—all running smoothly with intelligent filtering and state management. 🎯

---

## **Detailed File Reference (functions, classes, parameters)**

This section expands the brief file descriptions above with explicit explanations of the classes, functions, important parameters, and how they are used in the codebase.

**`src/config/settings.py`**
- Purpose: central configuration constants used by geometry, filters, detectors, auth, and UI.
- Important parameters (in-code meaning and usage):
   - `ONE_EURO_BETA` (2.0): velocity gain passed into `OneEuroFilter`. Controls how much the cutoff frequency increases with velocity in `filters.OneEuroFilter`. Higher = quicker response to fast motion; lower = smoother but slower.
   - `ONE_EURO_MIN_CUTOFF` (0.8): baseline cutoff frequency (Hz) used by `OneEuroFilter`. The filter's adaptive cutoff = `mincutoff + beta * |velocity|`.
   - `TILT_ANGLE_DEG` (-20): default angle used by `GeometryEngine.rotate_point()` to compensate natural hand tilt. Applied in `GeometryEngine.map_coordinates()`.
   - `ROI_SCALE` (0.65): fraction of camera normalized width used for the virtual trackpad. Used by `GeometryEngine.map_coordinates()` to compute ROI and normalize coordinates.
   - `FACE_MATCH_TOLERANCE` (0.6): threshold used in `FaceDetector.compare_faces()` to decide if two encodings match.
   - `RECHECK_INTERVAL`, `VERIFICATION_SAMPLES`, `VERIFICATION_THRESHOLD`: control background verification in `VerificationService`.

**`src/core/filters.py`**
- Class: `OneEuroFilter`
   - Purpose: adaptive low-pass smoothing for coordinates.
   - State stored: `x_prev`, `dx_prev`, `last_time` — required to compute derivative and apply recursive smoothing across frames.
   - Key methods:
      - `alpha(cutoff, dt)`: converts a cutoff frequency (Hz) into a smoothing coefficient alpha used for exponential smoothing. Formula used:
         - tau = 1 / (2 * pi * cutoff)
         - alpha = 1 / (1 + tau / dt)
         - Intuition: alpha close to 1 → little smoothing (fast response). alpha close to 0 → heavy smoothing (slow response).
      - `filter(x, custom_beta=None)`: main API. Steps:
         1. Compute `dt` from timestamps.
         2. Estimate velocity dx = (x - x_prev) / dt.
         3. Low-pass filter the velocity using `dcutoff` to get a stable `edx`.
         4. Compute adaptive cutoff = `mincutoff + beta * abs(edx)` (or `custom_beta` if provided).
         5. Compute `alpha` from cutoff and dt and return `x_hat = alpha * x + (1-alpha) * x_prev`.
   - Where used: `CursorController` creates one filter per axis (X/Y) and calls `filter()` each frame to produce smooth cursor positions.
   - Notes about tuning in this codebase: change `ONE_EURO_MIN_CUTOFF` and `ONE_EURO_BETA` in `settings.py` to change behavior for your camera and user.

**`src/core/geometry.py`**
- Class: `GeometryEngine` (static helpers)
   - `get_distance(p1, p2)`: Euclidean distance between two landmark points (used for pinch and zoom thresholds). Uses `math.hypot(dx, dy)`.
   - `rotate_point(x, y, degrees, cx=0.5, cy=0.5)`: rotate a normalized point around center (cx,cy). Used to apply `TILT_ANGLE_DEG` before mapping to ROI.
   - `map_coordinates(norm_x, norm_y, tilt_angle=0)`: full pipeline to convert normalized camera coordinates → screen pixels:
      1. `rotate_point` for tilt compensation.
      2. Compute `roi_w = ROI_SCALE` and `roi_h = roi_w * (CAM_WIDTH/CAM_HEIGHT) / (SCREEN_WIDTH/SCREEN_HEIGHT)` (aspect correction).
      3. Normalize the rotated point into the ROI and clamp to [0,1].
      4. Scale to `SCREEN_WIDTH`/`SCREEN_HEIGHT` and return `(screen_x, screen_y, roi_rect)` for rendering.
   - `get_palm_center(hand_landmarks)`: average of wrist (0) and middle base (9) as a cheap palm center estimate. Used in zoom/gesture logic.

**`src/core/camera.py`**
- Class: `ThreadedCamera`
   - Purpose: background thread to continuously call `cap.read()` so the main loop always gets the most recent frame (reduces latency from camera buffering).
   - Important members: `self.cap` (cv2.VideoCapture), `self.frame`, `self.success`, `self.lock`, `self.stopped`.
   - Methods:
      - `start()`: spawns daemon thread running `update()` and returns `self` (allows `ThreadedCamera().start()`).
      - `update()`: background loop calling `cap.read()`, storing latest frame under `self.lock`.
      - `read()`: returns `(success, frame.copy())` inside lock to ensure thread-safety.
      - `release()`: sets `stopped` and releases the capture.
   - Where used: `main.initialize()` creates and starts this camera. Calls to `camera.read()` happen in all UI loops.

**`src/detection/hand_detector.py`**
- Class: `HandDetector`
   - Purpose: wrapper around MediaPipe Hand Landmarker Tasks API. Detects up to 2 hands and returns landmark lists where each landmark has `.x`, `.y`, `.z` normalized coords.
   - Methods:
      - `_ensure_model()`: downloads MediaPipe `.task` model if missing.
      - `process(frame)`: converts BGR → RGB, creates `mp.Image`, calls `detector.detect_for_video()` and returns `result.hand_landmarks` or `[]`.
   - Notes: output landmarks are normalized (0..1) which is why `GeometryEngine` operates in normalized space.

**`src/detection/face_detector.py`**
- Class: `FaceDetector`
   - Purpose: uses `face_recognition` (dlib-backed) to detect face locations and compute 128-d encodings.
   - Methods:
      - `detect_faces(frame)`: returns list of `(top, right, bottom, left)` face boxes.
      - `get_face_encoding(frame, face_location=None)`: returns 128-d encoding for the given face or first detected face.
      - `compare_faces(known_encoding, unknown_encoding, tolerance=None)`: computes Euclidean distance and compares against `Config.FACE_MATCH_TOLERANCE`.
      - `draw_face_box(frame, face_location, label, color)`: helper for rendering boxes.
   - Where used: `FaceAuthManager` for registration and authentication, `VerificationService` for re-checks.

**`src/auth/user_database.py`**
- Class: `UserDatabase`
   - Purpose: simple file-based persistence for user profiles using `pickle` at `Config.FACE_ENCODINGS_PATH`.
   - Methods:
      - `_ensure_directory()` ensures `data/face_encodings` exists.
      - `add_user(username, face_encoding, full_name)`: stores a dict with `name`, `face_encoding`, `registered_at`, `last_login`.
      - `get_all_users()`, `get_user(username)`, `get_user_face_encoding(username)`, `remove_user(username)`, `update_last_login(username)`, `list_users()`.
   - Data shape: a dict mapping `username` → profile dict. `FaceAuthManager` expects either the new dict format or the older direct encoding format and handles both.

**`src/auth/face_auth.py`**
- Class: `FaceAuthManager`
   - Purpose: orchestrates registration, authentication, lockout, tracking failed attempts.
   - Key fields: `self.user_db` (UserDatabase), `self.failed_attempts`, `self.lockout_until`, `self.is_authenticated`, `self.current_user`.
   - Methods:
      - `register_user(frame, username, full_name)`: detects a single face, obtains encoding, calls `user_db.add_user()`.
      - `authenticate(frame)`: detects face, encodes, compares against all users using `FaceDetector.compare_faces()`. Handles lockout logic using `Config.MAX_AUTH_ATTEMPTS` and `AUTH_LOCKOUT_TIME`.
      - `logout()`, `is_locked_out()`, `get_lockout_remaining()`, `has_registered_users()`.

**`src/auth/verification_service.py`**
- Class: `VerificationService`
   - Purpose: after login, periodically re-verify the active user to detect if the user left.
   - Fields: `last_check_time`, `verification_samples` deque (maxlen `VERIFICATION_SAMPLES`).
   - Methods:
      - `should_verify()`: compare now − `last_check_time` versus `RECHECK_INTERVAL`.
      - `verify(frame)`: obtains encoding and compares to current user; appends boolean to `verification_samples`, computes match rate and decides whether to keep or logout.

**`src/control/cursor_controller.py`**
- Class: `CursorController`
   - Purpose: state machine turning hand landmarks into mouse events (`pyautogui` calls).
   - Internal state: `filter_x`, `filter_y` (OneEuroFilter), `is_dragging`, `is_scrolling`, `is_zooming`, `pinch_active`, `pinch_start_time`, `zoom_baseline_distance`.
   - Key methods:
      - `process_hands(hands_landmarks)`: routes to `_handle_single_hand()` or `_handle_two_hands()`.
      - `_handle_single_hand(hand_landmarks)`: extracts landmarks (thumb=4, index=8, middle=12, tracker=9), computes pinch distance using `GeometryEngine.get_distance()`, maps tracker node to screen with `GeometryEngine.map_coordinates()`, adjusts smoothing beta when in precision, applies `OneEuroFilter` for X/Y, detects pinch/drags/scroll and issues `pyautogui` calls.
      - `_handle_two_hands(h1, h2)`: compares palm centers (via `GeometryEngine.get_palm_center`) and implements zoom logic.
   - Hysteresis: uses `PINCH_DOWN_THRESH` and `PINCH_UP_THRESH` to avoid rapid toggling.

**`src/ui/renderer.py`**
- Class: `Renderer`
   - Pure rendering helpers using OpenCV drawing primitives.
   - Methods:
      - `draw_hand_skeleton(frame, hand_landmarks)`: draws connections and landmarks into frame.
      - `draw_roi(frame, roi_rect)`, `draw_gesture_indicator(frame, status)`, `draw_pointer_position(frame, pos)`, `draw_fps(frame, fps)`, `draw_auth_status(frame, auth_info)`, `render_all(...)`.
   - Where used: `main.run_gesture_control()` calls renderer functions to overlay feedback.

**`src/ui/notifications.py`**
- Class: `NotificationManager`
   - Purpose: cross-platform OS notifications for login/logout/verification events.
   - Platform handlers: `_send_macos`, `_send_linux`, `_send_windows` (PowerShell toast for Windows).
   - Convenience: `login_success(username)`, `login_failed(message)`, `logout(reason)`.

**`src/ui/user_manager.py`**
- Class: `UserManagerUI` (UI abstraction)
   - Purpose: draws user list and handles keyboard interactions for management. Methods called from `main.show_user_management()` are `draw_user_list(base_frame)`, `handle_key(key, users_list)`, `confirm_delete(...)` and internal state for selection and scrolling.

**`src/utils/logger.py`**
- Class: `Logger` — simple centralized logging wrapper used throughout the app (`info`, `warning`, `error`). Keeps logs consistent.

---

If you want, I can now expand any single file's section further with code snippets, parameter ranges to try for tuning, and quick debugging steps. Tell me which file you'd like me to expand first (I'd suggest `cursor_controller.py` or `filters.py`).

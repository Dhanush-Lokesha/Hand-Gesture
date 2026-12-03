# 🎯 Authwave - Gesture Control System

A production-grade gesture control system with face authentication. Control your computer with hand gestures and secure access with facial recognition.

**Copyright (c) 2026 Moog India Technology Centre**  
**Developed by:** Dhanush L, Nilesh Sarkar, Hemanth Y  
**All Rights Reserved.** This code is proprietary and confidential. Unauthorized reproduction, distribution, or use of this code is strictly prohibited.

---

## 🚦 Status (Testing Branch)

✅ **All Systems Operational** - Latest update: Feb 4, 2026

- ✅ User Registration - Working perfectly with custom OpenCV input
- ✅ Face Authentication - Stable and accurate
- ✅ Gesture Control - Smooth cursor, click, drag, scroll, zoom
- ✅ Continuous Verification - Background auth working (15s intervals)
- ✅ Image Cleanup System - Auto-cleanup on startup/shutdown
- ✅ UI Optimization - All elements fit 640x480 resolution
- ✅ ROI Expanded - 90% coverage for better hand tracking
- ✅ Zoom Sensitivity - Reduced to 50% for better control
- ✅ **NEW:** Interactive Login Menu System
- ✅ **NEW:** User Management UI with delete functionality
- ✅ **NEW:** Info/Credits Screen
- ✅ **NEW:** Enhanced Keyboard Shortcuts (ESC to menu, M for manage, I for info)
- ✅ **NEW:** 60 FPS Performance Target
- ✅ **NEW:** Warning System for Verification Failures

**Tested on:** macOS (Apple M4) with Python 3.11

---

## ✨ Features

### 🖐️ Gesture Control

**Single Hand Mode:**
- **Move cursor** - Track index finger for precise cursor movement
- **Click** - Quick thumb + index finger pinch
- **Drag & Drop** - Hold thumb + index pinch for 0.3s
- **Scroll** - Index + middle fingers up, ring finger down, move hand up/down
- **Precision Mode** - Automatic cursor stabilization when fingers are close

**Two Hand Mode:**
- **Zoom In** - Move both palms apart
- **Zoom Out** - Bring both palms closer

### 🔐 Face Authentication

- **Interactive Login Menu** - Choose between new user registration, existing user login, or user management
- **One-time Registration** - Quick face capture and enrollment with OpenCV-based name input
- **Auto-Login** - Automatic recognition on startup (5s timeout)
- **Continuous Verification** - Background re-authentication every 15 seconds
- **Security Features:**
  - Failed attempt tracking (10 attempts displayed)
  - Visual warning system (yellow border → red border with countdown)
  - Face encoding stored locally (never transmitted)
  - Return to menu on max attempts
- **Graceful Logout** - System notifications on verification failure
- **User Management** - View and delete registered users with keyboard navigation

### 🎨 Visual Feedback

- **Splash Screen** - Animated loading screen with progress bar
- **Transition Screens** - Smooth state transitions with pulsing animations
- **Real-time Rendering** - Hand skeleton with color-coded gesture states
- **FPS Counter** - 60 FPS performance target
- **Authentication Status** - Display with user's full name
- **Warning System** - Visual alerts for verification failures (Level 1: yellow, Level 2: red)
- **ROI Visualization** - Region of Interest for hand tracking
- **System Notifications** - OS-level notifications for auth events
- **Interactive Menus** - Keyboard-navigable UI with arrow keys
- **About/Credits Screen** - Team information and app details

---

## 📦 Installation

### Prerequisites

- **Python 3.8+**
- **Webcam** (built-in or external)
- **Operating System:** macOS, Linux, or Windows

### Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** `dlib` may require additional setup:

**macOS:**
```bash
brew install cmake
pip install dlib
```

**Linux:**
```bash
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
pip install dlib
```

**Windows:**
- Install Visual Studio Build Tools
- Or use pre-built wheel: `pip install dlib-binary`

---

## 🚀 Usage

### First Run - Interactive Menu

Navigate to the src directory and run:

```bash
cd src
python main.py
```

You'll see an interactive **Login Menu** with three options:

1. **New User Registration** - Register a new user with face authentication
2. **Existing User Login** - Login with face recognition
3. **Manage Users** - View and manage registered users

**Navigation:**
- Use **Arrow Keys** (↑/↓) to navigate
- Press **1/2/3** for quick selection
- Press **ENTER** to select
- Press **ESC** to quit

### New User Registration

Select option 1 or press **1**:

1. **Enter Name** - Type your full name using the keyboard (OpenCV-based GUI input)
   - Blinking cursor for visual feedback
   - Character counter displayed
   - **BACKSPACE** to delete, **ENTER** to confirm, **ESC** to cancel
2. **Position** - Center your face in the camera
3. **Capture** - Press **SPACE** to capture your face
4. **Confirm** - Press **ENTER** to save registration
5. You're automatically logged in!

The system stores:
- Your full name
- Face encoding (128-dimensional vector)
- Registration timestamp
- Last login timestamp
- Registration image in `data/captured_images/`

### Existing User Login

Select option 2 or press **2**:

The system will automatically recognize your face and log you in within 5 seconds.
- **Failed attempts** are tracked and displayed (max 10 attempts)
- Press **R** during auth to register a new user
- Press **M** to manage users
- Press **ESC** to return to menu

### Manage Users

Select option 3 or press **3**:

View all registered users with:
- Username and full name
- Registration date
- Last login time
- Delete users with **DELETE** key
- Navigate with **Arrow Keys**
- **R** to refresh
- **ESC** to return to menu

### Gesture Controls

**Single Hand:**
- Move your hand to move the cursor
- Pinch thumb and index finger quickly → Click
- Pinch and hold → Drag
- Index + Middle fingers up, Ring finger down → Scroll

**Two Hands:**
- Show both palms to camera
- Move palms apart → Zoom in
- Move palms together → Zoom out

### Keyboard Shortcuts

**Login Menu:**
- **↑/↓ Arrow Keys** - Navigate menu options
- **1/2/3** - Quick select menu option
- **ENTER** - Confirm selection
- **ESC** - Quit application

**During Authentication:**
- **R** - Register new user
- **M** - Manage users
- **ESC** - Return to menu

**During Gesture Control:**
- **Q** - Quit application
- **L** - Manual logout (return to menu)
- **C** - Manual capture (save current frame)
- **M** - Manage users
- **I** - Show info/credits screen
- **ESC** - Return to menu

**During Registration:**
- **SPACE** - Capture face
- **ENTER** - Confirm and save
- **ESC** - Cancel and return to menu
- **BACKSPACE** - Delete character (during name input)

**User Management:**
- **↑/↓ Arrow Keys** - Navigate user list
- **DELETE** - Delete selected user (with confirmation)
- **R** - Refresh user list
- **ESC** - Close and return

### View Registered Users

To see all registered users and their details:

```bash
cd src
python view_users.py
```

This displays:
- Username and full name
- Registration date and time
- Last login timestamp
- Face encoding status

---

## 🏗️ Project Structure

```
gesture-control/
│
├── config/
│   ├── __init__.py
│   └── settings.py              # All configuration constants
│
├── core/
│   ├── __init__.py
│   ├── camera.py                # Threaded camera capture
│   ├── filters.py               # OneEuroFilter for smoothing
│   └── geometry.py              # Coordinate mapping
│
├── detection/
│   ├── __init__.py
│   ├── hand_detector.py         # MediaPipe hand detection
│   └── face_detector.py         # Face detection & recognition
│
├── control/
│   ├── __init__.py
│   └── cursor_controller.py     # Gesture state machine
│
├── auth/
│   ├── __init__.py
│   ├── face_auth.py             # Authentication manager
│   ├── user_database.py         # User storage
│   └── verification_service.py  # Continuous verification
│
├── ui/
│   ├── __init__.py
│   ├── renderer.py              # Visual overlays
│   └── notifications.py         # System notifications
│
├── utils/
│   ├── __init__.py
│   └── logger.py                # Logging utilities
│
├── data/
│   ├── face_encodings/          # Registered user data
│   └── models/                  # Downloaded ML models
│
├── main.py                      # Application entry point
├── requirements.txt
└── README.md
```

---

## ⚙️ Configuration

Edit `config/settings.py` to customize:

### Camera Settings
```python
CAM_WIDTH = 640
CAM_HEIGHT = 480
FPS = 60
```

### Gesture Thresholds
```python
PINCH_DOWN_THRESH = 0.035     # Click sensitivity
SCROLL_SENSITIVITY = 10       # Scroll speed
ZOOM_SENSITIVITY = 20         # Zoom speed
```

### Authentication
```python
RECHECK_INTERVAL = 15.0       # Re-verify every 15 seconds
FACE_MATCH_TOLERANCE = 0.6    # Face matching strictness (lower = stricter)
MAX_AUTH_ATTEMPTS = 10        # Failed attempts before return to menu
AUTO_LOGIN_TIMEOUT = 5.0      # Timeout for auto-login (seconds)
```

### Performance Tuning
```python
ONE_EURO_BETA = 2.0           # Higher = responsive, Lower = smooth
ROI_SCALE = 0.65              # Virtual trackpad size
TILT_ANGLE_DEG = -20          # Hand angle correction
```

---

## 🔧 Troubleshooting

### Camera Not Working
- Check camera permissions
- Try changing `CAMERA_INDEX` in settings (0, 1, 2...)
- Close other apps using the camera

### Face Recognition Issues
- Ensure good lighting
- Face the camera directly
- Try adjusting `FACE_MATCH_TOLERANCE` (higher = more lenient)

### Cursor Too Sensitive/Laggy
- Adjust `ONE_EURO_BETA` (smoothness vs responsiveness)
- Change `ROI_SCALE` (larger = less arm movement needed)

### Hand Detection Issues
- Ensure hands are visible and well-lit
- Keep hands within the ROI box (gray rectangle)
- Avoid complex backgrounds

---

## 🎓 How It Works

### Signal Processing
Uses **OneEuroFilter** for optimal smoothing:
- High-speed movement → Less lag, slight jitter
- Low-speed movement → Very smooth, minimal lag
- Automatic adaptation based on velocity

### Coordinate Mapping
1. Rotation correction (compensates for natural hand angle)
2. ROI scaling (virtual trackpad)
3. Aspect ratio correction
4. Screen space mapping

### Precision Mode
Automatically activates when fingers are close to clicking:
- Reduces cursor speed by 5x
- Enables pixel-perfect selection
- Seamless transition

### Face Authentication
1. **Login Menu:** Interactive menu for user selection
2. **Registration:** Captures face encoding with OpenCV-based name input (128-dimensional vector)
3. **Login:** Compares live face against stored encodings with 5-second timeout
4. **Verification:** Re-checks every 15 seconds in background
5. **Warning System:** Two-level warning before logout (yellow border → red border)
6. **Logout:** Triggers on verification failure with notification and return to menu
7. **Image Storage:** Saves registration and auth images in `data/captured_images/`
8. **Auto Cleanup:** Removes temporary images, keeps registration + latest auth per user

---

## 🔒 Security Features

- **Local Storage:** Face encodings stored locally (never transmitted)
- **Attempt Tracking:** Up to 10 failed attempts before return to menu
- **Warning System:** Two-level visual warnings before logout
  - Level 1: Yellow border + "User Not Recognized"
  - Level 2: Red border + countdown notification
- **Continuous Verification:** Re-authentication every 15 seconds in background
- **Graceful Logout:** OS notifications + return to menu
- **Image Cleanup:** Automatic cleanup of temporary captured images
- **Session Management:** Return to menu on verification failure (not lockout)

---

## 🚀 Performance

- **Latency:** < 50ms end-to-end
- **FPS Target:** 60 FPS (optimized frame timing)
- **CPU Usage:** ~15-25% (single core)
- **Memory:** ~200MB
- **Resolution:** Optimized for 640x480 display
- **Menu System:** Responsive keyboard navigation
- **Image Storage:** Automatic cleanup of old captures

---

## 🎯 New Features (v1.0)

### Login Menu System
- Interactive menu with keyboard navigation
- Options: New User, Existing User, Manage Users
- Quick select with number keys (1/2/3)
- Arrow key navigation
- Visual selection feedback

### User Management UI
- View all registered users
- Display registration date and last login
- Delete users with confirmation dialog
- Keyboard navigation (Arrow keys)
- Real-time user count display
- Refresh functionality

### Enhanced Visual Feedback
- Animated splash screen with progress bar
- Transition screens between states
- Two-level verification warning system
- Success/failure animations
- Info/credits screen (Press **I**)

### Image Management
- Saves registration images
- Saves auth success images (latest per user)
- Manual capture feature (Press **C**)
- Automatic cleanup on startup/shutdown
- Organized storage in `data/captured_images/`

### Improved Controls
- ESC to return to menu (not quit)
- M for user management
- I for info/credits
- C for manual capture
- Enhanced keyboard shortcuts throughout

---

## � Building Distribution Files

Authwave can be packaged as standalone executables for distribution.

### macOS (.dmg)

Build a macOS application bundle and DMG installer:

```bash
./build_macos.sh
```

Output: `dist/Authwave-macOS.dmg` (~118 MB)

### Windows (.exe)

Build a Windows executable (run on Windows):

```cmd
build_windows.bat
```

Output: `dist\Authwave\Authwave.exe`

### Detailed Instructions

See [BUILD.md](BUILD.md) for comprehensive build instructions, troubleshooting, and distribution guidance.

---

## �📝 License

**Copyright (c) 2026 Dhanush lokesha**

All rights reserved. This software is proprietary and confidential.

---

## 🙏 Credits

- **MediaPipe** - Hand and face detection
- **face_recognition** - Face encoding and matching
- **PyAutoGUI** - System control
- **OpenCV** - Computer vision

---

**Enjoy hands-free computing! 🚀**

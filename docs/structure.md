gesture-auth-system/
│
├─ main.py                          # Entry point
│
├─ config/
│   ├─ settings.py                  # Nilesh's Config class + our additions
│   ├─ gesture_mappings.py          # Action mappings
│   └─ user_calibration.json        # Saved thresholds
│
├─ core/
│   ├─ threaded_camera.py           # ← Nilesh's ThreadedCamera (keep as-is)
│   ├─ face_authenticator.py        # NEW: Face auth thread
│   ├─ hand_tracker.py              # NEW: MediaPipe in separate thread
│   ├─ gesture_detector.py          # NEW: Gesture recognition thread
│   └─ action_executor.py           # Nilesh's CursorController + expansions
│
├─ smoothing/
│   ├─ one_euro_filter.py           # ← Nilesh's OneEuroFilter (keep!)
│   ├─ landmark_smoother.py         # NEW: Applies filter to all 21 landmarks
│   ├─ gesture_stabilizer.py        # NEW: Temporal gesture hysteresis
│   └─ precision_mode.py            # ← Nilesh's sniper mode (extract + enhance)
│
├─ gestures/
│   ├─ cursor_gestures.py           # ← Nilesh's pinch/scroll logic
│   ├─ static_gestures.py           # NEW: Fist, palm, peace, etc.
│   ├─ dynamic_gestures.py          # NEW: Swipes
│   └─ gesture_validator.py         # NEW: Confidence scoring
│
├─ utils/
│   ├─ geometry_engine.py           # ← Nilesh's GeometryEngine (keep)
│   ├─ shared_memory.py             # NEW: Lock-free queues
│   ├─ performance_monitor.py       # Enhanced FPS + latency tracking
│   └─ calibration.py               # NEW: User calibration routine
│
├─ auth/
│   ├─ face_authenticator.py        # Face detection + recognition
│   └─ face_database.py             # Embedding storage
│
└─ requirements.txt
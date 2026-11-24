┌─────────────────────────────────────────────────────────────────┐
│                         MAIN THREAD                              │
│  - Launches all threads                                          │
│  - Performance monitoring overlay                                │
│  - Handles shutdown (Ctrl+C)                                     │
└─────────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  THREAD 1    │   │  THREAD 2    │   │  THREAD 3    │
│              │   │              │   │              │
│ ThreadedCam  │──▶│ Face Auth    │   │ Hand Tracker │
│ (Nilesh)     │   │ (Background) │   │ (MediaPipe)  │
│              │   │              │   │              │
│ 60 FPS       │   │ Every 2s     │   │ 60 FPS       │
│ Lock-based   │   │ Lock-free Q  │   │ Shared Mem   │
└──────────────┘   └──────────────┘   └──────────────┘
        │                   │                   │
        └───────────────────┴───────────────────┘
                            ▼
                ┌──────────────────────┐
                │     THREAD 4         │
                │  Gesture Detector    │
                │  - Reads landmarks   │
                │  - Applies smoothing │
                │  - Detects gestures  │
                │  - Hysteresis        │
                └──────────────────────┘
                            ▼
                ┌──────────────────────┐
                │     THREAD 5         │
                │  Action Executor     │
                │  - Cursor control    │
                │  - System actions    │
                │  - Debouncing        │
                └──────────────────────┘






┌──────────────────────────────────────────────────────────────────────┐
│                          MAIN THREAD                                  │
│  - Orchestrates all threads | Performance monitor | Shutdown handler  │
└──────────────────────────────────────────────────────────────────────┘
                                  │
        ┌─────────────────────────┼──────────────────────────┐
        ▼                         ▼                          ▼
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────────┐
│    THREAD 1      │   │    THREAD 2      │   │     THREAD 3         │
│  ThreadedCam     │──▶│ CameraEnhancer   │──▶│ Face Authenticator   │
│  (60 FPS Raw)    │   │ (Image Process)  │   │ (Every 2s)           │
│  - Lock-based    │   │ - Brightness adj │   │ - Lock-free queue    │
│  - 1 frame buf   │   │ - Contrast       │   │ - Face detection     │
└──────────────────┘   │ - Denoising      │   └──────────────────────┘
                       │ - CLAHE          │            │
                       │ (Optional)       │            ▼
                       └──────────────────┘
                                                ┌──────────────────────┐
                                                │     THREAD 4         │
                                                │  Hand Tracker        │
                                                │  (MediaPipe, 60 FPS) │
                                                │ - Shared memory lock │
                                                │ - 21 landmarks       │
                                                └──────────────────────┘
                                                          │
                                                          ▼
                                                ┌──────────────────────┐
                                                │     THREAD 5         │
                                                │ Gesture Detector     │
                                                │ - Read landmarks     │
                                                │ - Apply smoothing    │
                                                │ - Gesture detection  │
                                                │ - Hysteresis logic   │
                                                └──────────────────────┘
                                                          │
                                                          ▼
                                                ┌──────────────────────┐
                                                │     THREAD 6         │
                                                │ Action Executor      │
                                                │ - Cursor control     │
                                                │ - System actions     │
                                                │ - Auth check         │
                                                └──────────────────────┘
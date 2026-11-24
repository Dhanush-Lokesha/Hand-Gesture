# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Low-latency threaded camera capture
"""

import cv2
import threading
from config.settings import Config


class ThreadedCamera:
    """
    Threaded camera capture for minimal latency.
    Continuously reads frames in background thread.
    """
    
    def __init__(self, src=None):
        if src is None:
            src = Config.CAMERA_INDEX
            
        self.cap = cv2.VideoCapture(src)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAM_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAM_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, Config.FPS)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        self.success, self.frame = self.cap.read()
        self.stopped = False
        self.lock = threading.Lock()

    def start(self):
        """Start the background capture thread"""
        t = threading.Thread(target=self.update, args=(), daemon=True)
        t.start()
        return self

    def update(self):
        """Background thread: continuously capture frames"""
        while not self.stopped:
            success, frame = self.cap.read()
            if success:
                with self.lock:
                    self.success = success
                    self.frame = frame
            else:
                self.stopped = True

    def read(self):
        """Get the latest frame"""
        with self.lock:
            return self.success, self.frame.copy() if self.frame is not None else None

    def release(self):
        """Stop capture and release resources"""
        self.stopped = True
        self.cap.release()

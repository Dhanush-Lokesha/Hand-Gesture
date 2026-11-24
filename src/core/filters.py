# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
Signal processing and filtering
"""

import math
import time


class OneEuroFilter:
    """
    OneEuroFilter for smooth, low-latency tracking.
    
    Automatically adapts smoothing based on velocity:
    - Fast movement: Less smoothing (responsive)
    - Slow movement: More smoothing (stable)
    
    Args:
        freq: Expected update frequency (Hz)
        mincutoff: Minimum cutoff frequency (controls baseline smoothing)
        beta: Velocity adaptation factor (higher = more responsive)
        dcutoff: Cutoff for derivative
    """
    
    def __init__(self, freq=60, mincutoff=1.0, beta=0.0, dcutoff=1.0):
        self.freq = float(freq)
        self.mincutoff = float(mincutoff)
        self.beta = float(beta)
        self.dcutoff = float(dcutoff)
        self.x_prev = 0.0
        self.dx_prev = 0.0
        self.last_time = None

    def alpha(self, cutoff, dt):
        """Calculate smoothing factor"""
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, x, custom_beta=None):
        """
        Apply filter to new value
        
        Args:
            x: New value to filter
            custom_beta: Optional override for beta parameter
            
        Returns:
            Filtered value
        """
        now = time.time()
        if self.last_time is None:
            self.last_time = now
            self.x_prev = x
            self.dx_prev = 0.0
            return x
            
        dt = now - self.last_time
        if dt <= 0: 
            return x
        
        # Estimate velocity
        dx = (x - self.x_prev) / dt
        edx = self.alpha(self.dcutoff, dt) * dx + (1 - self.alpha(self.dcutoff, dt)) * self.dx_prev
        
        # Adapt cutoff based on velocity
        beta = custom_beta if custom_beta is not None else self.beta
        cutoff = self.mincutoff + beta * abs(edx)
        alpha = self.alpha(cutoff, dt)
        
        # Apply filter
        x_hat = alpha * x + (1 - alpha) * self.x_prev
        
        # Update state
        self.x_prev = x_hat
        self.dx_prev = edx
        self.last_time = now
        
        return x_hat

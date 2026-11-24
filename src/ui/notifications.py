# Authwave - Gesture Control with Face Authentication
# Copyright (c) 2026 Moog India Technology Centre
# Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
# All rights reserved.

"""
System notifications for authentication events
"""

import platform
import subprocess


class NotificationManager:
    """
    Cross-platform system notifications.
    Displays OS-level notifications for authentication events.
    """
    
    def __init__(self):
        self.system = platform.system()
    
    def send(self, title, message, urgency="normal"):
        """
        Send system notification
        
        Args:
            title: Notification title
            message: Notification body
            urgency: "low", "normal", or "critical"
        """
        try:
            if self.system == "Darwin":  # macOS
                self._send_macos(title, message)
            elif self.system == "Linux":
                self._send_linux(title, message, urgency)
            elif self.system == "Windows":
                self._send_windows(title, message)
        except Exception as e:
            print(f"[WARNING] Failed to send notification: {e}")
    
    def _send_macos(self, title, message):
        """Send notification on macOS using osascript"""
        script = f'display notification "{message}" with title "{title}"'
        subprocess.run(["osascript", "-e", script], check=False)
    
    def _send_linux(self, title, message, urgency):
        """Send notification on Linux using notify-send"""
        subprocess.run([
            "notify-send", 
            "-u", urgency,
            title, 
            message
        ], check=False)
    
    def _send_windows(self, title, message):
        """Send notification on Windows using PowerShell"""
        script = f'''
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
        $Template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
        $RawXml = [xml] $Template.GetXml()
        ($RawXml.toast.visual.binding.text|where {{$_.id -eq "1"}}).AppendChild($RawXml.CreateTextNode("{title}")) > $null
        ($RawXml.toast.visual.binding.text|where {{$_.id -eq "2"}}).AppendChild($RawXml.CreateTextNode("{message}")) > $null
        $SerializedXml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $SerializedXml.LoadXml($RawXml.OuterXml)
        $Toast = [Windows.UI.Notifications.ToastNotification]::new($SerializedXml)
        $Toast.Tag = "PowerShell"
        $Toast.Group = "PowerShell"
        $Notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("PowerShell")
        $Notifier.Show($Toast);
        '''
        subprocess.run(["powershell", "-Command", script], check=False)
    
    # Convenience methods for common events
    
    def login_success(self, username):
        """Notify successful login"""
        self.send(
            "Gesture Control",
            f"Welcome back, {username}!",
            "normal"
        )
    
    def login_failed(self, message):
        """Notify failed login"""
        self.send(
            "Authentication Failed",
            message,
            "critical"
        )
    
    def logout(self, reason=""):
        """Notify logout"""
        msg = "You have been logged out"
        if reason:
            msg += f": {reason}"
        self.send(
            "Gesture Control",
            msg,
            "critical"
        )
    
    def verification_warning(self, warning_level, message):
        """Notify verification warning"""
        if warning_level == 1:
            self.send(
                "⚠️ Security Alert",
                message,
                "critical"
            )
        elif warning_level == 2:
            self.send(
                "🚨 FINAL WARNING",
                message,
                "critical"
            )
    
    def verification_failed(self):
        """Notify verification failure and logout"""
        self.send(
            "🚨 Security Alert - Logging Out",
            "Face verification failed. User logged out for security.",
            "critical"
        )
    
    def registration_success(self, username):
        """Notify successful registration"""
        self.send(
            "Registration Complete",
            f"User '{username}' registered successfully!",
            "normal"
        )

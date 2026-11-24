#!/usr/bin/env python3
"""
Image Cleanup Utility for Authwave
Removes all captured images except registration and latest auth images

Copyright (c) 2026 Moog India Technology Centre
Developed by: Nilesh Sarkar, Dhanush L, Hemanth Y
"""

import os
import sys
from datetime import datetime

def cleanup_images():
    """Clean up all captured images except essential ones"""
    
    # Get capture directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    capture_dir = os.path.join(base_dir, 'data', 'captured_images')
    
    if not os.path.exists(capture_dir):
        print(f"❌ Directory not found: {capture_dir}")
        return
    
    print("=" * 70)
    print(" Authwave - Image Cleanup Utility")
    print("=" * 70)
    print(f"\nScanning: {capture_dir}\n")
    
    deleted_count = 0
    
    # First pass: identify files to keep
    files_to_keep = set()
    auth_images_by_user = {}
    registration_files = []
    
    # Scan all files
    for filename in os.listdir(capture_dir):
        file_path = os.path.join(capture_dir, filename)
        
        # Skip if not a file
        if not os.path.isfile(file_path):
            continue
        
        file_size = os.path.getsize(file_path) / 1024  # KB
        
        # Always keep registration images
        if 'registration_' in filename:
            files_to_keep.add(file_path)
            registration_files.append((filename, file_size))
            print(f"✓ Keeping: {filename} ({file_size:.1f} KB) - Registration")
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
                    auth_images_by_user[username] = (file_path, file_time, filename, file_size)
    
    # Add latest auth images to keep list
    for username, (file_path, _, filename, file_size) in auth_images_by_user.items():
        files_to_keep.add(file_path)
        print(f"✓ Keeping: {filename} ({file_size:.1f} KB) - Latest auth for {username}")
    
    # Second pass: delete everything not in keep list
    for filename in os.listdir(capture_dir):
        file_path = os.path.join(capture_dir, filename)
        
        if not os.path.isfile(file_path):
            continue
        
        if file_path not in files_to_keep:
            file_size = os.path.getsize(file_path) / 1024
            print(f"✗ Deleting: {filename} ({file_size:.1f} KB)")
            os.remove(file_path)
            deleted_count += 1
    
    kept_count = len(registration_files) + len(auth_images_by_user)
    
    print("\n" + "=" * 70)
    print(f"✅ Cleanup Complete!")
    print(f"   Deleted: {deleted_count} images")
    print(f"   Kept: {len(registration_files)} registration + {len(auth_images_by_user)} auth images")
    print("=" * 70)


if __name__ == "__main__":
    try:
        cleanup_images()
    except KeyboardInterrupt:
        print("\n\n❌ Cleanup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

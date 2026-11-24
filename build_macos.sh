#!/bin/bash
# Build script for macOS .dmg

echo "Building Authwave for macOS..."

# Activate virtual environment
source .authcontrolGesture/bin/activate

# Clean previous builds
rm -rf build dist

# Build the app using PyInstaller
echo "Running PyInstaller..."
pyinstaller authwave.spec

# Check if build was successful
if [ ! -d "dist/Authwave.app" ]; then
    echo "Error: Build failed - Authwave.app not found"
    exit 1
fi

echo "Build successful! App created at dist/Authwave.app"

# Create DMG
echo "Creating DMG installer..."

# Install create-dmg if not already installed
if ! command -v create-dmg &> /dev/null; then
    echo "Installing create-dmg (requires Homebrew)..."
    brew install create-dmg
fi

# Create DMG using create-dmg
create-dmg \
  --volname "Authwave Installer" \
  --volicon "dist/Authwave.app/Contents/Resources/icon.icns" \
  --window-pos 200 120 \
  --window-size 600 400 \
  --icon-size 100 \
  --icon "Authwave.app" 175 120 \
  --hide-extension "Authwave.app" \
  --app-drop-link 425 120 \
  "dist/Authwave-macOS.dmg" \
  "dist/Authwave.app" 2>/dev/null || {
    # Fallback: create simple DMG using hdiutil
    echo "Using hdiutil to create DMG..."
    rm -f dist/Authwave-macOS.dmg
    hdiutil create -volname "Authwave" -srcfolder "dist/Authwave.app" -ov -format UDZO "dist/Authwave-macOS.dmg"
}

if [ -f "dist/Authwave-macOS.dmg" ]; then
    echo "✓ DMG created successfully: dist/Authwave-macOS.dmg"
    echo "Size: $(du -h dist/Authwave-macOS.dmg | cut -f1)"
else
    echo "Error: DMG creation failed"
    exit 1
fi

echo ""
echo "Build complete!"
echo "=================================================="
echo "Application: dist/Authwave.app"
echo "DMG Installer: dist/Authwave-macOS.dmg"
echo "=================================================="

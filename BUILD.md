# Building Authwave Distribution Files

This document provides instructions for building platform-specific distribution files for Authwave.

## Prerequisites

### General Requirements
- Python 3.11 or higher
- All dependencies from `requirements.txt`
- PyInstaller (`pip install pyinstaller`)

### macOS Specific
- macOS 10.13 or higher
- Xcode Command Line Tools
- Homebrew (for creating DMG files)

### Windows Specific
- Windows 10 or higher
- Visual C++ Build Tools

## Building on macOS

### Creating .app and .dmg

1. **Ensure you're in the project root directory**:
   ```bash
   cd /path/to/ComputerVision
   ```

2. **Activate the virtual environment**:
   ```bash
   source .authcontrolGesture/bin/activate
   ```

3. **Run the macOS build script**:
   ```bash
   ./build_macos.sh
   ```

4. **Output files will be in the `dist/` directory**:
   - `dist/Authwave.app` - macOS application bundle
   - `dist/Authwave-macOS.dmg` - Installable DMG file (recommended for distribution)

### Manual Build (macOS)

If you prefer to build manually:

```bash
pyinstaller authwave.spec
cd dist
hdiutil create -volname "Authwave" -srcfolder "Authwave.app" -ov -format UDZO "Authwave-macOS.dmg"
```

## Building on Windows

### Creating .exe

1. **Ensure you're in the project root directory**:
   ```cmd
   cd C:\path\to\ComputerVision
   ```

2. **Activate the virtual environment**:
   ```cmd
   .authcontrol\Scripts\activate.bat
   ```

3. **Run the Windows build script**:
   ```cmd
   build_windows.bat
   ```

4. **Output files will be in the `dist\Authwave\` directory**:
   - `dist\Authwave\Authwave.exe` - Windows executable
   - The entire `dist\Authwave\` folder can be zipped for distribution

### Creating an Installer (Optional)

For a professional Windows installer, you can use:

#### Option 1: Inno Setup (Recommended)
1. Download and install [Inno Setup](https://jrsoftware.org/isinfo.php)
2. Create an Inno Setup script (`.iss` file) pointing to `dist\Authwave\`
3. Compile to create a `.exe` installer

#### Option 2: NSIS
1. Download and install [NSIS](https://nsis.sourceforge.io/)
2. Create an NSIS script (`.nsi` file) pointing to `dist\Authwave\`
3. Compile to create a `.exe` installer

### Manual Build (Windows)

If you prefer to build manually:

```cmd
pyinstaller authwave.spec
```

## PyInstaller Spec File

The build process uses `authwave.spec` which includes:
- Application entry point: `src/main.py`
- Required data files:
  - MediaPipe models (`data/models/hand_landmarker.task`)
  - Face encodings directory (`data/face_encodings/`)
- Hidden imports for MediaPipe, OpenCV, and other dependencies
- macOS app bundle configuration with camera permissions

## Troubleshooting

### macOS Issues

**Issue**: "Authwave.app is damaged and can't be opened"
- **Solution**: This is a Gatekeeper issue. Run:
  ```bash
  xattr -cr dist/Authwave.app
  ```

**Issue**: DMG creation fails
- **Solution**: Install create-dmg via Homebrew:
  ```bash
  brew install create-dmg
  ```

### Windows Issues

**Issue**: Missing DLL errors
- **Solution**: Ensure all Visual C++ redistributables are installed

**Issue**: Antivirus blocking the executable
- **Solution**: Add an exception or sign the executable with a code signing certificate

### Common Issues

**Issue**: ModuleNotFoundError at runtime
- **Solution**: Add the missing module to `hiddenimports` in `authwave.spec`

**Issue**: Missing data files
- **Solution**: Add the file/directory to the `added_files` list in `authwave.spec`

**Issue**: Large file size
- **Solution**: Use UPX compression (enabled by default) or exclude unnecessary modules

## Build Size

Approximate sizes:
- **macOS DMG**: ~118 MB
- **Windows EXE + Dependencies**: ~300-400 MB
- **Uncompressed**: ~500+ MB

The large size is due to:
- MediaPipe library and models
- OpenCV
- NumPy and other scientific libraries
- Python runtime

## Distribution

### macOS
- Distribute the `.dmg` file
- Users can drag `Authwave.app` to their Applications folder
- First launch may require right-click > Open to bypass Gatekeeper

### Windows
- Distribute the `dist\Authwave\` folder as a ZIP file
- Or create an installer using Inno Setup/NSIS
- Users may need to allow the app through Windows Defender

## Code Signing (Recommended for Production)

### macOS
```bash
codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name (TEAM_ID)" dist/Authwave.app
```

### Windows
Use a code signing certificate and signtool.exe:
```cmd
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com dist\Authwave\Authwave.exe
```

## Notes

- The build process packages the entire Python environment and dependencies
- Camera access on macOS is declared in the Info.plist
- Build times: macOS ~2-3 minutes, Windows ~3-5 minutes
- Cross-compilation is not supported (build on the target platform)

## Support

For issues or questions about building, please refer to:
- [PyInstaller Documentation](https://pyinstaller.org/en/stable/)
- Project README.md
- GitHub Issues

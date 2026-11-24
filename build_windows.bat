@echo off
REM Build script for Windows .exe

echo Building Authwave for Windows...

REM Activate virtual environment (adjust path if needed)
call .authcontrol\Scripts\activate.bat

REM Clean previous builds
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Build the executable using PyInstaller
echo Running PyInstaller...
pyinstaller authwave.spec

REM Check if build was successful
if not exist "dist\Authwave\Authwave.exe" (
    echo Error: Build failed - Authwave.exe not found
    exit /b 1
)

echo Build successful!
echo.
echo ==================================================
echo Executable located at: dist\Authwave\Authwave.exe
echo ==================================================
echo.
echo To create an installer, you can use:
echo   - Inno Setup (https://jrsoftware.org/isinfo.php)
echo   - NSIS (https://nsis.sourceforge.io/)
echo   - Or zip the dist\Authwave folder for distribution
echo.

pause

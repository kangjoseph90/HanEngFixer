@echo off
echo ========================================
echo HanEngFixer Build Script
echo ========================================
echo.

REM Check if pyinstaller is installed
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo Building HanEngFixer.exe...
echo.

pyinstaller --clean --noconfirm build.spec

echo.
if exist "dist\HanEngFixer.exe" (
    echo ========================================
    echo Build successful!
    echo Executable: dist\HanEngFixer.exe
    echo ========================================
) else (
    echo ========================================
    echo Build failed!
    echo ========================================
)

pause

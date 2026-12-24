@echo off
title RAW to Origin XRD Stack

if "%~1"=="" (
    echo Bruker RAW to Origin XRD Stack Plot
    echo Drag one or more .raw files onto this bat icon.
    echo Output: Origin Y-offset stack graph + saved .opju project.
    pause
    exit /b
)

set SCRIPT_DIR=%~dp0
set PYTHON=
where py >nul 2>nul
if not errorlevel 1 (
    set PYTHON=py -3
) else (
    set PYTHON=python
)

echo.
%PYTHON% "%SCRIPT_DIR%raw_to_origin.py" %*
echo.
pause

@echo off
title RAW to Table

if "%~1"=="" (
    echo Bruker RAW to 2theta Table
    echo Drag .raw file^(s^) onto this bat icon.
    echo Output: *_table.csv / *.xlsx in the same folder as the RAW file.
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
%PYTHON% "%SCRIPT_DIR%raw_to_table.py" %*
echo.
pause

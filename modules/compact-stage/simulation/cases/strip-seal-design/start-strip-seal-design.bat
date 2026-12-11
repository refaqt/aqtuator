@echo off
REM SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
REM SPDX-License-Identifier: GPL-3.0-or-later
REM Double-click this file: it starts the strip seal designer with the full model
REM and opens it in the browser. Close this window to stop it.
REM For people only. Agents use: python run.py --optimize --out design.json
cd /d "%~dp0"
python -c "import numpy, scipy" 2>nul
if errorlevel 1 (
  echo Installing numpy and scipy for Python ...
  python -m pip install --user numpy scipy
  if errorlevel 1 (
    echo Python with pip is needed. Install Python from python.org and start this file again.
    pause
    exit /b 1
  )
)
python app.py
if errorlevel 1 pause

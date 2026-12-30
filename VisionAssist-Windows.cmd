@echo off
setlocal EnableExtensions DisableDelayedExpansion
title VisionAssist AI - YOLO26s
set "PROJECT=%~dp0"
set "ARCHIVE=%USERPROFILE%\Downloads\VisionAssist-YOLO26s-v1.zip"
if exist "%~dp0VisionAssist-YOLO26s-v1.zip" set "ARCHIVE=%~dp0VisionAssist-YOLO26s-v1.zip"
if not "%~1"=="" set "ARCHIVE=%~f1"
where uv >nul 2>nul
if errorlevel 1 (
    echo Install uv from https://docs.astral.sh/uv/ then reopen this file.
    goto fail
)
if exist "%PROJECT%training\visionassist\restore.py" goto ready
where git >nul 2>nul
if errorlevel 1 (
    echo Git is required to clone the project. Install Git for Windows.
    goto fail
)
set "PROJECT=%~dp0VisionAssist-5090"
if exist "%PROJECT%\training\visionassist\restore.py" goto ready
if exist "%PROJECT%" (
    echo Existing directory left untouched. Choose an empty destination.
    goto fail
)
git clone --single-branch --branch dev https://github.com/abderrazakerrifaouy/VisionAssist-AI.git "%PROJECT%"
if errorlevel 1 goto fail
:ready
cd /d "%PROJECT%"
if errorlevel 1 goto fail
set "MODEL=runs\yolo26s_kaggle_v1_5090\weights\best.pt"
set "VERIFY="
if exist "%MODEL%" set "VERIFY=--verify"
if exist "%ARCHIVE%" (
    uv run --no-project --python 3.12 training\visionassist\restore.py --zip "%ARCHIVE%" %VERIFY%
) else (
    uv run --no-project --python 3.12 training\visionassist\restore.py %VERIFY%
)
if errorlevel 1 goto fail
if not exist ".venv\Scripts\python.exe" (
    uv venv --python 3.12 .venv
    if errorlevel 1 goto fail
)
uv pip install --python .venv\Scripts\python.exe ultralytics==8.4.63
if errorlevel 1 goto fail
.venv\Scripts\python.exe training\visionassist\predict.py
if errorlevel 1 goto fail
echo Verified model: "%CD%\%MODEL%"
where code >nul 2>nul
if errorlevel 1 (
    echo Open this folder in Visual Studio Code: "%CD%"
    pause
) else (
    call code .
)
exit /b 0
:fail
echo Setup stopped. Check the message above. Your existing results were not deleted.
pause
exit /b 1

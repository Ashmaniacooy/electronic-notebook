@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import tkinter, sqlite3" >nul 2>nul && (
        py -3 main.py
        exit /b
    )
)
for /d %%D in ("%ProgramFiles%\WindowsApps\OpenAI.CodexPrimaryRuntime*") do (
    if exist "%%D\dependencies\python\python.exe" (
        "%%D\dependencies\python\python.exe" bundled_launch.py
        exit /b
    )
)
if exist "C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" (
    "C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" bundled_launch.py
    exit /b
)
python main.py
if errorlevel 1 pause

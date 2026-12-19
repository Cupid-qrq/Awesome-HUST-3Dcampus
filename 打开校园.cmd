@echo off
setlocal
cd /d "%~dp0"
if not exist ".work\tmp" mkdir ".work\tmp"
set "TEMP=%CD%\.work\tmp"
set "TMP=%TEMP%"
set "PYTHONDONTWRITEBYTECODE=1"
where.exe python.exe >nul 2>&1
if errorlevel 1 goto useLauncher
python.exe -B "%CD%\serve.py" %*
goto done
:useLauncher
py.exe -3 -B "%CD%\serve.py" %*
:done
if errorlevel 1 (
 echo Unable to launch the offline viewer. Check that Python 3 is available.
 pause
)
endlocal

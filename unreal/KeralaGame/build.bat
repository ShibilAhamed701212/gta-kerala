@echo off
rem Builds the game's code and writes everything it says to build-log.txt.
setlocal
set "ENGINE="
for %%V in (5.8 5.9) do for %%D in (C D E) do (
	if exist "%%D:\Program Files\Epic Games\UE_%%V\Engine\Build\BatchFiles\Build.bat" set "ENGINE=%%D:\Program Files\Epic Games\UE_%%V"
)
if not "%~1"=="" set "ENGINE=%~1"
if "%ENGINE%"=="" (
	echo Unreal was not found. Drag the UE_5.9 folder onto this file to say where it is.
	pause
	exit /b 1
)
echo Building with "%ENGINE%". The first time takes several minutes.
call "%ENGINE%\Engine\Build\BatchFiles\Build.bat" KeralaGameEditor Win64 Development -Project="%~dp0KeralaGame.uproject" -WaitMutex > "%~dp0build-log.txt" 2>&1
if errorlevel 1 (
	echo.
	echo It did not build. These are the first errors. Send Claude the file build-log.txt.
	echo.
	findstr /i /c:"error" "%~dp0build-log.txt"
) else (
	echo.
	echo It built. You can open KeralaGame.uproject now.
)
pause

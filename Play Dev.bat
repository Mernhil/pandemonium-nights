@echo off
rem Dev version: its own save with everything unlocked and a Dev loadout in the hub to switch line, weapon, levels and subclasses.
rem The normal Play.bat keeps the real save for balance tests.
rem Test keys in a run: F1 boss now, F2 boon slot, F3 god mode, F4 +1 minute, F5 back to hub.
set "GODOT="
for %%f in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.*_win64.exe") do set "GODOT=%%f"
if not defined GODOT (
  echo Godot 4.7 was not found. Install it with:  winget install GodotEngine.GodotEngine
  pause
  exit /b 1
)
start "" "%GODOT%" --path "%~dp0." -- --dev

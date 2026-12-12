# Windows build

The submission executable is `SoulLight.exe`. Double-click it on Windows x64. It extracts its bundled runtime to a temporary directory for the play session and removes that directory when the game closes.

To rebuild on a Windows x64 development machine with Python 3.12 and the source requirements installed, run this from the project root:

```powershell
.\source\build-windows.ps1
```

The script uses the Windows .NET Framework C# compiler for the launcher. The game logic and audio remain in Python. Keep the source and game folders together when rebuilding. Close any running instance before replacing the executable.

For a USB check, copy the submission folder to the target Windows PC. Launch `SoulLight.exe`, check the audio and verify that Continue opens the saved journey after relaunch.

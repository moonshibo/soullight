# Windows build

The submission executable is `SoulLight.exe`. Double-click it on Windows x64. It extracts its bundled runtime to a temporary directory for the play session and removes that directory when the game closes.

To rebuild on a Windows x64 development machine with Python 3.12 and the source requirements installed, run this from the project root:

```powershell
.\source\build-windows.ps1
```

The script uses the Windows .NET Framework C# compiler for the launcher. The game logic and audio remain in Python. For a USB check, copy the complete submission folder, launch the copied executable, and open the MP4 on the target Windows PC.

# Windows build

The build script creates `game/SoulLight.exe` locally. Git ignores executable files in this folder. Double-click the finished build on Windows x64 to play.

On Windows x64, follow the [Python 3.12 setup instructions](../README.md#run-the-source) through the dependency installation step. Then run the following command from the project root.

```powershell
.\source\build-windows.ps1
```

The script uses the Windows .NET Framework C# compiler for the launcher. The game logic and audio remain in Python. Keep the source and game folders together when rebuilding. Close any running instance before replacing the executable.

For a USB check, copy the submission folder to the target Windows PC. Launch `SoulLight.exe`, check the audio and verify that Continue opens the saved journey after relaunch.

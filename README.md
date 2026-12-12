# Soul Light — The Last Ember

## USB submission

| Folder | Deliverable |
| --- | --- |
| `game/` | `SoulLight.exe`, the standalone Windows x64 game |
| `source/` | Python and Pygame CE source, audio assets, and Windows build files |
| `docs/` | Game design document |
| `video/` | `SoulLight_60s.mp4`, the one-minute gameplay walkthrough |

Open `game/SoulLight.exe` and press Enter. The executable bundles Python and Pygame CE. Progress is stored in `%LOCALAPPDATA%\SoulLight\progress.json`.

Use Up/Down and Enter in menus, Left/Right on the world map, A/D or Left/Right to move, Space to jump, E to reveal crossings, F to interact, and Esc to pause.

## Run the source

With Python 3.12, create a virtual environment and run these commands from this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r source/requirements.txt
.\.venv\Scripts\python.exe source/main.py
```

The five worlds have distinct map, transition, fragment, burst, lantern, soul, and completion sounds. The video uses the original title music over a scripted walkthrough.

# Soul Light — The Last Ember

Guide Lumi through five darkened worlds, restore the lanterns and lead lost souls home in this single-player puzzle platformer.

## Project files

| Folder | Contents |
| --- | --- |
| `game/` | [Windows build instructions](game/Build.md) and local build output |
| `source/` | Python and Pygame CE source, art and audio assets, and Windows build files |
| `docs/` | [Game Development Documentation](docs/Soul_Light_GDD.md) in Markdown |

[Run the source](#run-the-source) or [build the Windows executable](game/Build.md) locally. Press Enter at the title screen. Progress is stored in `%LOCALAPPDATA%\SoulLight\progress.json`.

## Group 4

Rizal Technological University • Bachelor of Science in Information Technology

ITP313 • Fundamentals of Games Analysis and Design

Professor Reynaldo G. Alvez

| Member | Responsibility |
| --- | --- |
| Henry Jr. Bue, leader | Planning |
| Marc Laurence I. Pabalan | Game initialization |
| Starween D.C. Delos Reyes | Game refinement |
| Joemar M. De Marquez | Testing |

## The lantern road

Choose **New Game** to follow Lumi through five crossings. Light every lantern and guide every lost soul home. Each lantern brightens its world. Press F at the gate to finish a crossing.

| Input | Action |
| --- | --- |
| Mouse or arrows and Enter | Select a menu item or an unlocked world |
| Enter or click | Add the next panel to the comic or continue from the finished page |
| A / D or Left / Right | Move |
| Space | Jump. Release movement in the air to land on a short platform. |
| E | Use a blue orb near the edge to reveal a bridge. Refresh fading bridges with E. |
| F | Light a lantern, rescue a soul or enter the gate |
| H | From the cavern onward, stand still and hide to drain the capture meter. Moving or jumping breaks the cloak. |
| S or Down | Hold to duck. Move while crouched to pass beneath fireballs. You can also hide while ducking. |
| P | Possess a nearby keeper or release the current one. Keepers stay where you leave them. |
| Esc | Pause, back out of a menu or skip a story |

The watcher fills its meter whenever its eye is on screen and Lumi is exposed, even if she stands still. The meter resets when the eye leaves the screen.

Violet seals block Lumi in both directions. Keepers can cross, crouch and jump, but their jumps are shorter and they cannot cloak or burst light.

## Saving and lives

One journey shares three hearts across all five worlds. Every lost heart reduces speed and jump height. Losing the last one resets the entire journey, including unlocked worlds.

Lanterns save checkpoints automatically. Use **Esc > Save Game** to keep discoveries made since the last lantern. Loading starts at the last lantern or the level entrance. Use **Continue > Load Game** to choose an unlocked world. Replaying a world retains other worlds' checkpoints. **Continue > Delete Save** and starting over both require confirmation.

**Esc > Restart Level** clears the current crossing's checkpoint, discoveries and keeper positions after confirmation. Your remaining hearts, unlocked worlds and other checkpoints carry over.

## Run the source

With Python 3.12, create a virtual environment and run these commands from this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r source/requirements.txt
.\.venv\Scripts\python.exe source/main.py
```

Run the campaign tests with `.\.venv\Scripts\python.exe source/test_journey.py`. They use temporary save directories.

The game includes pre-rendered music and three recorded hurt sounds in `source/assets/hurt1.wav` through `hurt3.wav`. To regenerate the five additional melody tracks, victory fanfare and game-over ambience, run `.\.venv\Scripts\python.exe source/score.py` with Python 3.12. Run `.\source\build-windows.ps1` to rebuild the standalone executable.

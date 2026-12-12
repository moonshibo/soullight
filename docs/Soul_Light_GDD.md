# Soul Light — The Last Ember

## Game design document · Python submission build

**Genre and platform**  
Offline, single-player 2D puzzle-platformer for Windows. The player guides Lumi, a small spirit carrying the last ember, through five worlds, rescues lost souls, and restores color to the world. Light powers traversal and rescue.

**Player loop**  
Explore a dark area, collect a fragment, spend light to reveal a route, activate a lantern, rescue a soul, then reach the exit.

| Mechanic | Rule or feedback |
| --- | --- |
| Movement | A/D or Left/Right move. Space jumps. |
| Fragment | Touch to refill energy. The HUD shows the current energy. |
| Burst | E reveals a nearby crossing for one charge. Floating Kingdom crossings fade after about three seconds and can be relit without spending another charge. |
| Lantern | Use F nearby to light the lantern and set a respawn point. Falling before activation returns Lumi to the start. |
| Rescue | Use F beside the lost soul. Lighting the lantern and rescuing the soul restores the forest palette. |
| Exit | Use F at the doorway after lighting the lantern and rescuing the soul. |
| Pause | Esc pauses and resumes play. |

## Five-world prototype

| Level | Design purpose | Status |
| --- | --- | --- |
| Forgotten Forest | Teach movement, fragment, bridge, lantern, and rescue | Playable |
| Crystal Cavern | Reveal two hidden paths and rescue two souls | Playable compact layout |
| Lost Village | Light three lanterns in order and rescue two souls | Playable compact layout |
| Floating Kingdom | Reveal temporary platforms while crossing three gaps | Playable compact layout |
| Heart of Darkness | Combine hidden paths, ordered lanterns, and three rescues | Playable compact layout |

## Art, sound, and accessibility

Lumi uses a pale silhouette and soft amber light against distinct world palettes. Shape changes, prompts, and the HUD supplement color cues. The player selects unlocked worlds through a five-node map. Each transition shows the destination name, subtitle, and an animated ember. Each world has its own musical bed variation and a distinct voice for map selection, crossing activation, fragment pickup, lantern lighting, soul rescue, and completion.

## Implementation and acceptance

Python handles the game loop, collision, and room state. Pygame CE provides input, rendering, and audio. All five compact rooms use Python coordinates. JSON progress lives in the user's local application-data folder. The standalone Windows x64 executable embeds Python, Pygame CE, the game, and its audio assets.

The prototype passes when a player can clear each of the five compact worlds, unlock the next node, fall and return to an activated lantern, resume saved progress after relaunch, and observe a completion beat. Further level art, longer puzzle sequences, and a full finale cutscene remain future work. Multiplayer, combat, and procedural levels are outside this release.

Based on the Soul Light proposal and consolidated Python design. The Silent Hill document serves as a documentation reference.

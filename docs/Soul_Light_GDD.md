# Soul Light — The Last Ember

**Game Development Documentation (GDD)**

Rizal Technological University

Bachelor of Science in Information Technology

ITP313 • Fundamentals of Games Analysis and Design

Professor Reynaldo G. Alvez

**Group 4**

| Team member | Role | Project responsibility |
| --- | --- | --- |
| Henry Jr. Bue | Leader | Planning |
| Marc Laurence I. Pabalan | Member | Game initialization |
| Starween D.C. Delos Reyes | Member | Game refinement |
| Joemar M. De Marquez | Member | Testing |

---

## 1. Project Description

Soul Light follows Lumi, a ghost carrying the last ember through five darkened worlds. In this offline, single-player puzzle-platformer for Windows, the player restores lanterns, guides lost souls home and reaches the bell that once called the village to life.

### What the player does

The player reads the terrain, chooses when to jump or hide, and uses light to reveal paths. Lighting a lantern brightens the scene and sets a checkpoint. Each world ends at a portal that opens only after the player has lit every lantern and rescued every soul in that world.

### Scope of the submission

The five crossings contain 20 lanterns and eight lost souls. A single save tracks the player's remaining hearts, unlocked worlds and discoveries. A completed journey restores the village and ends with a second bell calling to Lumi.

### Documentation responsibilities

| Owner | Sections to prepare and review |
| --- | --- |
| Henry Jr. Bue | Project Description, Story, Theme, Marketing and Funding, and the scope of future updates. |
| Marc Laurence I. Pabalan | Technical Description, original project structure, setup and build instructions. |
| Starween D.C. Delos Reyes | Characters, Story Progression, Gameplay, Art Style, and Music and Sounds. |
| Joemar M. De Marquez | Test evidence, difficulty checks, defect verification and recommendations from playtesting. |

These assignments identify each member’s review responsibility. Group 4 shares the final review of the documentation and build.

---

## 2. Characters

### Lumi

Lumi is the spirit who carries the last ember. The player first sees her beneath a sheet, holding a sign. She lifts the veil and lunges toward the screen. On the main menu, she peeks around the frame, follows the pointer and reacts when clicked.

In play, Lumi floats above the ground. Her silver hair, pale gown and trailing silhouette distinguish her from the terrain. She moves more slowly and jumps less high after each lost heart. She can hide, reveal bridges and possess a nearby keeper.

### Lost souls and keepers

Small turquoise spirits wait along the route. Lumi rescues them with F. Human keepers can cross violet seals in either direction. They can walk, jump and crouch, but their jumps are shorter than Lumi’s and they cannot hide or use a light burst. Pressing P again leaves the keeper where the player releases them.

### The watcher

The watcher is a floating eye that detects an exposed Lumi anywhere on the visible screen. Standing still gives the player time to press H, but does not stop detection by itself. Its capture meter disappears and resets when the entire eye leaves the frame.

---

## 3. Story

The village bell once announced the sunrise. One night, shadows engulf the bell tower and the road goes dark. The dead can no longer find the way home. Lumi finds a single ember and carries it toward the tower, lighting lanterns so the lost can follow.

When the final crossing opens, Lumi rings the bell. The village wakes, the lost spirits return and a child waves to her. Beyond the cemetery, another bell answers. Its red glow leaves the source of the second call unresolved.

## 4. Theme

The game connects light with memory and guidance. A lantern has two meanings. It points the lost spirits home and gives the player a place to return after a fall. The same action helps Lumi and the people she is trying to save.

The watcher adds a different kind of tension. Running may carry Lumi out of danger, but some crossings take longer than the meter allows. The player has to decide when to stop and disappear.

---

## 5. Story Progression

The journey moves from the forest to the buried caverns, through the village and above the clouds, then into the darkened heart of the bell tower. Each crossing adds a constraint to the movement and timing learned earlier.

| Crossing | Lanterns | Souls | Main challenge |
| --- | --- | --- | --- |
| 01 Forgotten Forest | 4 | 1 | Collect the orb, reveal a bridge and learn the cracked floor’s timing. |
| 02 Crystal Cavern | 4 | 1 | Cross gaps while watching the eye’s meter and hiding between movements. |
| 03 Lost Village | 4 | 2 | Borrow a keeper’s body to cross a seal, then release it to regain spirit abilities. |
| 04 Floating Kingdom | 4 | 2 | Cross fading bridges and land on vertically moving steps. |
| 05 Heart of Darkness | 4 | 2 | Combine stealth, possession and timed jumps with a shorter detection window. |

### How difficulty increases

The route grows from 12 sections in the forest to 24 in the final world. At the target 60 updates per second, an empty watcher meter takes about 4.1 seconds to fill in the cavern and 3.1 seconds in the final world. Fewer hearts also reduce the margin for error on jumps.

### Ending

The last portal leads into a three-panel comic. The player adds the final panel to reveal the second tower and the words “To be continued,” then returns to the main menu.

---

## 6. Gameplay

### Controls

| Input | Action |
| --- | --- |
| A / D or left / right | Move. Release the direction key to shorten travel in the air. |
| Space | Jump from a surface. |
| S or down | Hold to duck. Lumi can move while crouched. |
| E | Use a collected orb near its crossing to reveal or refresh a light bridge. |
| F | Light a lantern, rescue a soul or enter a restored portal. |
| H | Toggle the cloak while grounded in spirit form, starting in the cavern. Movement or jumping breaks it. |
| P | Possess a nearby keeper or release the current host. |
| Esc | Pause, go back in menus or skip a comic. |
| Click or Enter | Select an option or reveal the next comic panel. |

### Reading the screen

The upper display shows three heart slots, the world name, lanterns, rescued souls and available orbs. A thin line tracks distance to the gate. The lower strip shows available controls. Near a watcher, a second meter shows how close Lumi is to being caught.

### Timing and traversal

A cracked section retracts once for about three seconds when Lumi jumps near its edge. A short vertical jump can trigger it before the crossing. Thorns can pulse, fireballs pass at head height, and a raft carries a stationary player between the gold docking strips.

### Checkpoints and consequences

Lumi starts with three hearts for the entire journey. A fall, a fireball, thorns or a full capture meter costs one heart. If a heart remains, she returns to the latest lit lantern or the level entrance. Light bursts and rescues already recorded in that crossing remain available.

### Saving and resuming

The game supports one local campaign save. Lanterns save automatically. Save Game records discoveries since the last checkpoint. Loading restores the last lantern or level entrance, rather than an exact mid-jump position.

| Player choice | Result |
| --- | --- |
| Continue → Load Game | Open the world map and choose an unlocked crossing. |
| Pause → Save Game | Store the current world, discoveries, keeper locations and hearts. |
| Pause → Restart Level | Confirm to clear this crossing’s state and return to its entrance. Other worlds and remaining hearts carry over. |
| Continue → Delete Save | Confirm to remove the entire saved journey. |
| New Game | Begin a fresh campaign. An existing save requires confirmation before replacement. |

---

## 7. Art Style

The backgrounds use dark silhouettes to frame lighter landmarks. The forest uses green and teal, the cavern uses blue, the village uses violet and amber, the kingdom opens into a bright sky, and the last crossing shifts toward crimson.

Lumi’s pale outline keeps her visible against dark scenery. Separate floating, traveling and crouching poses communicate changes in movement. The comics reveal one panel per click while keeping earlier panels visible. At zero hearts, a seated Lumi loses her outline as shadows close in and the Game Over title fades into view.

## 8. Music and Sounds

The five worlds pair looping accompaniment with different melodies. The forest has a separate nighttime ambience. Its accompaniment changes when Lumi restores a lantern.

| Event | Audio response |
| --- | --- |
| Collecting light or using E | A pickup cue confirms the orb. A separate burst cue marks the bridge activation. |
| Lighting a lantern or rescuing a soul | Distinct cues confirm which objective changed. |
| Taking damage | The game shuffles three recorded grunts. Each plays once per group of three, with no immediate repeat. |
| Completing a world | A short fanfare accompanies the portal animation. |
| Losing the last heart | A low pulsing ambience accompanies the closing shadows and title fade. |

The team used AI-assisted artwork for the character and scene illustrations. The game renders those assets alongside programmed movement, lighting and interface effects. Its audio combines synthesized music and effects with the supplied voice recordings.

---

## 9. Technical Description

Soul Light runs offline in a 960 × 540 window. The Windows x64 executable contains the Python runtime, Pygame CE and assets. A C# launcher extracts the payload into a temporary directory, starts the game and removes that directory when the process exits.

| Component | Responsibility |
| --- | --- |
| main.py | Menus, input, loading, sound playback, campaign state and JSON saves. |
| journey.py | Level layouts, movement, collisions, watcher logic, keepers, comics and the death sequence. |
| lumi.py | Title reveal, expressive menu character, cursor tracking and farewell effects. |
| audio.py and score.py | Sound loading and offline generation of musical parts and effects. |
| assets folder | Character sprites, comic panels, world artwork, music and recorded grunts. |
| test_journey.py | Automated route, interaction, rendering and save checks. |
| build-windows.ps1 and windows_launcher.cs | Package the source, runtime and assets as a standalone executable. |

### Installation and storage

Players can launch game/SoulLight.exe directly on Windows x64. Developers use Python 3.12 and pygame-ce 2.5.8. The source package includes requirements.txt and build instructions. Each Windows user’s save is stored in %LOCALAPPDATA%\SoulLight\progress.json.

### Verification

The automated suite contains 13 tests. Its route check covers all five worlds at one, two and three hearts. Other checks cover the story sequence, watcher visibility, crouching through the fireball section, moving platforms, possession, seals, restarting, save deletion and randomized hurt sounds.

Automated checks establish that these routes can be completed. Player feedback is still needed to judge difficulty, comfort and sound balance.

---

## 10. Marketing and Funding

### Audience and presentation

The intended audience is players who enjoy short, atmospheric platform games with light horror and environmental puzzles. The opening hook is a playful ghost hiding behind a blanket. The risk becomes clear when the player discovers that losing the third heart erases the journey.

For a classroom demonstration, show Lumi’s menu reaction, a successful light burst and the watcher’s change from exposed to hidden. Follow with the keeper crossing and the final portal. These scenes show the game’s range without requiring a spoken explanation of every control.

### Funding approach

The proposed release is a free academic demonstration. No sales revenue, sponsorship or verified project spending is claimed. If development continues, the first expenses to estimate are additional art and voice work, testing on different computers and any distribution costs. The team should review those costs and asset permissions before a public release.

## 11. Other Ideas (Recommendation)

| Priority | Recommendation | How to evaluate it |
| --- | --- | --- |
| 1 | Offer separate music, ambience and voice controls plus a reduced-scare option. | Ask players to adjust the mix and complete the intro comfortably. |
| 2 | Test an optional practice mode that preserves campaign progress after a failed jump. | Compare retries and completion rates with the current three-heart mode. |
| 3 | Add remappable controls and clearer non-color cues for watcher detection. | Check whether players recognize detection with audio muted and colors reduced. |
| 4 | Develop the second bell tower as the next chapter. | Prototype one crossing and ask players what they expect the second bell to mean. |

These are proposals for a future version. The submitted campaign ends after the fifth world.

---

## Appendix • The second bell

### Final sequence

The light restored by the player reaches the village. A child acknowledges Lumi, and the last panel turns away from the celebration toward the distant tower. The red light leaves one question for the next chapter. Who rang the second bell?

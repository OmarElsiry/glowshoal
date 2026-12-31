# Glowshoal

Twelve blue fish follow an orange leader. Make a ring to free a baby fish, a ribbon to pass a narrow opening, or a V to catch a current. The school has a different silhouette and a different job in each formation.

[Play on itch.io](https://omar-motion.itch.io/glowshoal) · [Learn how the school moves](docs/formations.md) · [HTML5 ZIP](dist/Glowshoal.zip)

[Download the gameplay clip](https://raw.githubusercontent.com/OmarElsiry/glowshoal/main/docs/Glowshoal-gameplay.mp4)

![A school of fish approaching a baby in a bubble](docs/sunbeam.png)

## First swim

Use **Up / Down**, **W / S**, or tap or drag in the water to steer. A second finger can change shape while the first steers. Line up the orange fish with the target. The first three encounters wait for you.

| Key | Formation | Job |
| --- | --- | --- |
| 1 | Ring | Rescue the little fish in bubbles. Bring at least two to the shell. |
| 2 | Ribbon | Thread the opening between two coral pillars. |
| 3 | V | Ride a current and attract pearls for a few seconds. |

Pink jellyfish and a missed opening cost a life. You start with three lives. Finish a reef for a gem, rescue every baby for a second and clear every encounter for the third. Complete all three reefs to unlock a one-life Midnight Run.

Space cycles shapes, **D** slows the water, **M** toggles sound, **P** pauses, **H** opens the guide, **L** opens the reef map, **Home** returns to the title, and **R** restarts the current reef. Use the arrow keys and Enter in menus. Tab opens a set of HTML controls. The game announces menu changes, upcoming encounters and rescue progress to screen readers. Timing and position are still parts of play. Progress stays in this browser if local storage is available.

## Run your own copy

Build with Python 3.10 or newer. The standard library and the checked-in files are enough for the playable ZIP. An HTTP origin lets the browser load the packed assets and WebAssembly.

```sh
python3 src/build.py
python3 -m http.server --bind 127.0.0.1 --directory dist 8020
```

Open [the local game](http://127.0.0.1:8020/) in a browser with WebGL. The package includes the runtime, art, fonts and code. It makes no requests to outside services.

### Reading the code

Start with the [formation lesson](docs/formations.md). The build concatenates six MiniScript files into a single program in the following order.

| File | What to look for |
| --- | --- |
| [main.ms](src/main.ms) | Soda setup, sprites, drawing coordinates and shared state |
| [course.ms](src/course.ms) | Reef charts, pearl placement, three sets of slots and interpolated motion |
| [swim.ms](src/swim.ms) | Steering, collision, scoring, tutorial and particles |
| [paint.ms](src/paint.ms) | Water, fish, encounters and instruments |
| [menus.ms](src/menus.ms) | Title, guide, map, pause and results |
| [loop.ms](src/loop.ms) | Input handling, screen changes and the frame loop |

The [browser bridge](src/bridge.js) buffers input, reads and writes local records, and passes cues to the [original Web Audio score](src/score.js). [access.js](src/access.js) offers matching HTML controls and a live region. Gameplay rules run in MiniScript.

### Rebuilding the illustrations

The PNGs are included. To redraw them, use Python with Pillow, NumPy, Pycairo, PyGObject and the librsvg bindings.

```sh
python3 src/reef.py
python3 src/swimmers.py
python3 src/gates.py
python3 src/cover.py
python3 src/build.py
```

![A V formation near jellyfish in Amethyst Arch](docs/jellies.png)

## Credits and reuse

Created by **Omar Motion** for the SHAPE UP theme of [AI Browser Game Jam 6](https://itch.io/jam/ai-jam-6). OpenAI Codex (Astra, Sol, Terra and Luna) was used extensively for design, code, vector illustrations, animation, music and sound programming, writing, review and testing. Built with [MiniScript](https://miniscript.org/), [Soda](https://github.com/JoeStrout/soda), [raylib-miniscript](https://github.com/JoeStrout/raylib-miniscript) and raylib.

Original code is licensed under [MIT](LICENSE). Original artwork, screenshots and audio are licensed under [CC BY 4.0](LICENSE-CC-BY-4.0). Please credit **Omar Motion — Glowshoal**, link to [this repository](https://github.com/OmarElsiry/glowshoal) and [the license](https://creativecommons.org/licenses/by/4.0/), and note any changes. The fonts, runtime and other dependencies keep their [own licenses](THIRD_PARTY_NOTICES.md).

### Gameplay recording

The clip shows edited footage of an actual run through Sunbeam Bay and the title screen. The original Web Audio track was captured with the browser game and aligned with the edit. OpenAI Codex assisted with capture, editing and review. The clip is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with attribution to Omar Motion.

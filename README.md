# Taz: Wanted Remastered

An unofficial fan remaster with rebuilt scenery, new lighting, modern camera controls and
quicksaves. You’ll need your own installed copy of **Taz: Wanted** for PC (2002).

[Download the latest release](https://github.com/unadamlar/taz-wanted-hd/releases/latest) · [Install](#install) · [Controls](#controls) · [Settings](#settings)

![Taz grinning between the signs at the entrance to Taz Land in Remaster](docs/images/taz-land.jpg)

## Three looks, one key

Press **F11** to cycle through the three looks without leaving the game. Try it during the opening
story, on a loading screen or halfway through a spin.

| Remaster · default | HD | Original 2002 |
|:---:|:---:|:---:|
| ![Grass, trees and Taz’s shadow by the zoo moat](docs/images/zoo-remaster.jpg) | ![The same spot with sharper textures and a smoother Taz](docs/images/zoo-hd.jpg) | ![The zoo moat with the original textures and character model](docs/images/zoo-original.jpg) |
| New scenery, lighting, water and shadows | Classic cartoon outlines, 4× textures and smoother models | Original textures, models and draw distance |

All three keep your screen resolution, widescreen view and controls. Your choice lasts until you quit.

## What’s new in Remaster

| Looney Lagoon | The city at night |
|:---:|:---:|
| ![The pink castle above the clear water of Looney Lagoon](docs/images/looney-lagoon.jpg) | ![Lit shop windows and the Gladiatoons marquee across the grass](docs/images/city.jpg) |

- **Light and shadow.** Shadows follow Taz and moving props. Streetlights cast pools of warm
  light across the pavement. At the water park, the pyramids reflect in the lagoon.
- **Scenery.** Grass and flowers line the zoo paths, snow hangs over the Ice Dome hedges and
  palm fronds arch over Looney Lagoon. The jumps and landing spots are right where you remember them.
- **Characters.** Taz and all his costumes have new models. His fingers curl into fists and his
  ears, fur and tail bounce as he runs. Tweety, Gossamer, the zookeeper and the Elephant Pong
  elephant get new models too.
- **The opening and menus.** New lighting follows the moving sets in the opening story. On the
  menu island, look for the TV’s raised knobs, the brass horn on the gramophone and the hand-drawn
  ACME lettering.

## Playing on a modern PC

- Play at your desktop resolution, including 4K and ultrawide. Wider screens show more of the
  level on either side. Anti-aliasing smooths fences and rails, and distant scenery stays in view longer.
- Fonts, subtitles and map previews stay sharp at high resolutions. Small signs, clocks and ticket
  windows have been redrawn so you can read them up close.
- Move with WASD and steer the camera with the mouse, even mid-spin. The camera moves closer
  near walls and follows Taz down long drops. You can also plug in an Xbox-style controller while playing.
- **F5** quicksaves and **F9** takes you back. Use the game’s normal save slots to keep progress
  between sessions. Leaving the level, quitting or changing resolution, Vsync or anti-aliasing
  clears the quicksave.

## Install

Choose **one ZIP** from [Releases](https://github.com/unadamlar/taz-wanted-hd/releases/latest).
Allow 8 GB of free space for the download, extraction and installation.

### Windows 10 or 11

1. Download `taz-wanted-hd-<version>-setup.zip`, extract it and run the setup EXE inside.
2. Check that the selected folder contains `taz.exe`. Use **Browse** if needed, then click **Install**.
3. Click **Play now** or start the game as usual.

The installer is unsigned, so Windows may show a SmartScreen warning. Setup raises the retail
game’s memory limit from 2 GB to 4 GB on 64-bit Windows. To uninstall and restore the original
limit, run setup again and choose **Uninstall**. Your saved games and settings stay in place.

### Linux and Steam Deck

1. Download `taz-wanted-hd-<version>.zip` and extract it.
2. Open a terminal in the extracted folder and run `./install.sh`.
3. Start the game with Wine or Proton. If the script asks you to set a DLL override, use the
   instructions below.

To uninstall, run `./install.sh --uninstall` from the extracted folder.

<details>
<summary>Wine and Proton launcher settings</summary>

If the old launcher opens, tell Wine to load the mod’s copy of `d3d8.dll` first.

- In **Steam** or on **Steam Deck**, add `taz.exe` as a non-Steam game and select Proton under
  **Properties → Compatibility**. Under **General → Launch Options**, enter
  `WINEDLLOVERRIDES="d3d8=n,b" %command%`.
- In **Lutris**, open **Configure → Runner options → DLL overrides** and add `d3d8` with value `n,b`.
- In **Heroic** or **Bottles**, set the environment variable `WINEDLLOVERRIDES` to `d3d8=n,b`.
- With **Wine**, run `WINEDLLOVERRIDES="d3d8=n,b" wine taz.exe` from the game folder.

</details>

<details>
<summary>Manual install and graphics troubleshooting</summary>

Extract the ZIP without `-setup` in its name. Copy `d3d8.dll` and the `taz-hd` folder next to
`taz.exe`. This leaves the game’s memory limit unchanged. Use Windows setup if your copy still
has the 2 GB limit.

On Windows the full build includes [DXVK](https://github.com/doitsujin/dxvk) for Vulkan graphics.
An existing `d3d9.dll` next to `taz.exe` takes precedence. Wine and Proton use their own renderer
by default. To disable bundled DXVK, set `dxvk=0` under `[taz-hd]` in `taz-hd.ini`.

The [player notes](package/README.txt) list the supported executable and manual uninstall steps.
Include `taz-hd.log` from the game folder when reporting a problem.

</details>

You’ll know the mod is running when the game skips the old launcher and **Game Options** has a
**Graphics** page.

## Controls

| Action | Keyboard and mouse | Xbox-style controller |
|---|---|---|
| Move | WASD or arrow keys | Left stick |
| Turn and tilt the camera | Mouse | Right stick |
| Jump | Space | A |
| Spin | Left Shift or right click | B |
| Bite | Left click | Y |
| Rant | Q | X |
| Tiptoe | Left Ctrl | Either trigger |
| Look around | Middle click | Press right stick |
| Map in levels | Tab | Back |
| Pause | P | Start |

**F5** quicksave · **F9** quickload · **F11** switch looks · **F12** save a screenshot to `taz-hd\shots`

## Settings

Open **Game Options** from the main menu. Changes apply in game and save to `taz-hd.ini`.

- **Graphics** lets you change resolution, Vsync, anti-aliasing, frame cap, draw distance, textures
  and character smoothing. Try [Detailed Cartoon, Soft Shading or Fur Detail](docs/images/taz-style.jpg)
  under **Taz Style**.
- **Controls** lets you rebind keys and mouse buttons, adjust mouse speed or pick **Classic** for
  the original keyboard layout. Optional **Aim Assist** helps with the final boss.
- **Menu Text Speed** controls how quickly the letters slide into place, from the original 1× to 4×.

You can also change textures, Taz Style, draw distance, controls and mouse speed from
**Pause → Options**. To start in HD and cycle only between HD and Original 2002, set `look=0`
under `[taz-hd]` in `taz-hd.ini`.

## Development

<details>
<summary>Build from source, prepare assets and run a development copy</summary>

On Linux, install Make and the 32-bit MinGW-w64 C and C++ compilers. Run `make` to build
`build/d3d8.dll`. The DLL uses the assets in your game’s `taz-hd` folder.

For a full Remaster package, supply a prepared asset folder containing `fingerprints.tsv`,
`textures`, `videos`, `meshes` and `look`, plus an extracted DXVK release containing
`x32/d3d9.dll` and `LICENSE`. Packaging also needs Python 3, zip, `rsvg-convert` and DejaVu Sans Bold.

```sh
tools/package.sh 0.4 /path/to/taz-hd /path/to/dxvk-2.6.2
```

This writes the ZIP and Windows setup EXE to `dist/`. The single-argument form of
`tools/package.sh` uses local assets from `extracted/` and omits the Remaster scenes and DXVK.

To prepare assets from your own game, install NumPy, Pillow, FFmpeg, Blender and
[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan). Put `realesrgan-ncnn-vulkan`
on `PATH` or set `REALESRGAN` to its path.

```sh
GAME=/path/to/taz-wanted
python3 tools/pak.py textures extracted/textures "$GAME"/Paks/*.pc
python3 tools/upscale.py extracted/textures extracted/upscaled
python3 tools/videos.py "$GAME" extracted/videos
```

For a character capture, set `tests=1` under `[taz-hd]` in the development copy’s INI before
launch. In a level, write `60` to `taz-hd/capture` to record 60 frames. Use frames from one run.

```sh
BLENDER=blender tools/models.sh taz "$GAME"/taz-hd/capture-{001,020,040,060}.bin
```

See [character models](MODELS.md), [Remaster scene production](REMASTER.md#how-the-pieces-fit)
and the [scene format](tools/look/FORMAT.md) for the remaining asset work. Keep game files and
extracted assets out of Git.

To launch with `umu-run`, link the development copy’s `d3d8.dll` to your build and create
an untracked `dev.env` in the repository root.

```sh
TAZ_GAME=${TAZ_GAME:-/path/to/dev-game}
WINEPREFIX=${WINEPREFIX:-/path/to/prefix}
# PROTONPATH=/path/to/proton
```

Run `tools/run-dev.sh` or `tools/run-dev.sh --headless`. See [AGENTS.md](AGENTS.md) for engine
notes and testing instructions.

</details>

## License

The mod’s code is released under the [MIT License](LICENSE). Taz: Wanted is © Warner Bros.
Entertainment, developed by Blitz Games and published by Infogrames. This fan project is
unaffiliated with and has no endorsement from them.

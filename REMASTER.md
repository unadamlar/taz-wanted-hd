# Remaster look: plan and state

The running plan for the Remaster look, now on `master`. Update it as work lands: it is how the next session picks up.
AGENTS.md holds the engine facts and test rig; read it first.

## Goal

Make the game look like a modern stylized remake while staying a mod of the player's own copy. The game's
code, levels, collision and animation stay. The direction is `extracted/look/target.jpg` (an AI image of the
zoo hub). It is loose reference: do what looks best for this game, never chase a pixel match.

## Where it stands

- City intro flyover remade (2026-12-19), after the A1 review. The blimp's gold G keeps its game vertex tint
  (new mask-7 `BIND_TINT`), the flat pastel north wall behind the arena is five stepped glass/neon towers, the old
  painted skybox skyline is replaced by a clean procedural starry night sky and stepped 3D glass towers (13 captured
  skyline cluster footprints plus a far ring and a deeper ring of 38 distant mid-rise buildings), and the cyan energy bolt gets a plasma-vein material and glow. Built
  by `city_skyline` and `city_north_row` in `tools/look/buildings.py`, `city_glass`/`city_energy` in `made.py`,
  `city_night_pano` in `bake.py`. Data: `extracted/look/city-remaster/runtime/scene08`. Checked in
  `~/Games/taz-agents/a1-flyover`: full flyover, city hub gameplay views, F11 Remaster/HD/Original, F5/F9, clean
  log, 60 fps at 2880x1800 4x MSAA with other test games running. Report and before/after:
  `extracted/look/reports/city-intro-remake/`. Not installed into `play`; no full playthrough.

- Zooney Tunes entrance roof and carved walls (2026-12-19). Safari and Safari race: a hipped lavender stone roof with
  lapped pale courses, purple stepped frieze, crenellated ridge crest and moss closes the open starting hall above the
  three arches. The interior is modelled throughout: coffered ceiling with beams and corbels, upper walls with framed
  triangle bays, purple fret friezes, diamond courses and pilasters, relief over the game's inner pylon walls, and a
  full-length low dado of alternating stepped-triangle plaques and stone-framed leaf niches with modelled green leaves
  that replaces the flat painted low walls seen at game start. Outer side walls carry two registers of framed
  triangles/diamonds, friezes and pilasters, and the hip ends carry exterior friezes. Built by
  `buildings.safari_temple_roof` in `tools/look/buildings.py`, configured for both levels. Data:
  `extracted/look/safari-roof/runtime/scene05` and `scene29`. Checked in gameplay from the default start view, inside
  toward the EXIT and back toward the gate, low-wall close-ups, looking up, exterior and above; F11 to HD and Original
  and back, F5/F9, scene 29 load and a look reload had no crash or assert. Report:
  `extracted/look/reports/safari-roof/` (`v6/` final screenshots, `notes.md`).
- Zoo destructible trees fixed (2026-12-19). The 19 spin-destroyed trees in the hub are placed stump and canopy
  chunks; static kit-tree replacements stayed after a tree broke and old stump textures leaked under them. A kit
  tree and a new bark stump are now drawn as `solid` replacements keyed to the game's canopy and stump draw chunks,
  so breaking a tree removes its kit tree and leaves the stump. Verified in the Tutorial 1 garden (intact, broken,
  F11 cycles); report and images in `extracted/look/reports/zoo-solid-trees/`.
- F11 coverage (2026-12-13). The Tasmania intro (34) and Zoo new-game story (35) have their own
  lighting, shadows, surface detail and glow. Materials stay in each moving set's coordinates.
  Tasmania uses seven space panels. Three use Planet X artwork under the intro's texture names.
  The four others use the same procedural sky with star counts scaled to the texture area.
  Build with `python3 tools/look/interludes.py <taz-hd>` after scenes 03, 08 and 30.
- Run `python3 tools/look/screens.py <taz-hd>` with the HD textures installed to bake the book
  backdrops, ten map posters, gallery, HUD icons, credits, language backdrop and multiplayer results.
  The four loading screens still use `loadscreens.py`. Keep the whole `look/screens` directory with
  the DLL. Live text, markers, page turns and video previews stay in game coordinates. The three
  logo movies use highlights and ambient light in the margins, preserving their original framing.
  The game lays two moving pages over the book art. The Remaster shades the fold and outside
  edges of those pages with their own vertex colours.
  Checked under Proton at 1920×1080 with F11 on both stories, the Safari map and Museum race
  rules. Checked all three logo movies, menu and loading art. The gallery and results were
  checked as assets. Installed into `play` and verified all 213 file hashes.
  QA captures and install manifest are in `extracted/look/reports/screens-d40b/`.

- Menu props (2026-12-13). `tools/look/frontend.py` builds the TV around the original animated screen.
  All seven TV frames include the blue control panel. The raised knobs follow its painted dials.
  The bezel and dials map to both triangles of the original face. ACME uses raised cream letters shaped by hand
  to match the original decal. The scalloped brass horn has its own tint and painted highlights.
  The ACME case and handle, gramophone cabinet and brass horn each follow their own captured transform.
  The needle, record and winding crank still use the game's models. Export the dressed frontend with
  `tools/look/export.py -- --level frontend` and ship scene01 with the matching DLL. The DLL reshapes
  the corner above the horn in the Remaster copy of the cliff so the rock textures keep their grain.

- Main menu (2026-12-13). The game controls the camera throughout scene 1, so Audio Options shows the
  gramophone and Start Game shows all three slots. Menu text defaults to 1x and keeps saved choices.
  The island now has one continuous grass edge along the bank. The orange teeth are blended out and the
  blue rocks keep their grass on top. The low tree crowns sit below the Two-Player floor.
  Checked Start Game through initials, both options pages, Two-Player, Records and Extras at 1920×1080
  under Proton. Original 2002 paints the save booth interiors black. Remaster now brings out the wall
  textures and shades the floor under Taz. A shallow shelf follows the waterline with patches of foam.
  It replaces the lower pool's automatic foam, which crossed the dock supports. The Controls page uses
  its first row as the heading to avoid overlapping text. Also checked all three save positions, Graphics,
  Controls and Destruction. Captures and export logs are in `extracted/look/reports/menu-1213/`.

- Blender look test, zoo hub, three art passes: `extracted/look/pass3/` is the current best
  (`final-B-pass2-vs-pass3.jpg`, `final-A-pass2-vs-pass3.jpg`, `final-C-strip.jpg`). The user likes the direction.
- Remaster defaults on when the frontend scene pack is installed. `look=0` disables it.
  With `tests=1`, a `taz-hd\look` file changes it live. F11 cycles Remaster, HD and Original 2002.
  The opening story uses scene00 during active scene-zero cutscene playback. To build it run
  `python3 tools/look/opening.py <look-folder>` after scenes 03, 04 and 08. Full packaging
  builds it if absent. The props follow the moving sets and the materials use local coordinates.
  Rebuild scene00 with the DLL when changing the flower anchors or grass masks.
  For cut checks, record the output of the game window. The opening sometimes draws one
  frame between two fixed cameras, exposing the other sets. Remaster holds the previous
  picture for that frame, after the screenshot hook runs.
  Without the pack the opening keeps its lighter scenery and glow pass.
  Other scenes without a lighting pack get a shared
  contrast, saturation and detail pass over the finished frame. The four deep blue loading screens carry
  a gold “remastered” wordmark from `tools/look/remaster.svg`. Rebuild with `tools/look/loadscreens.py` and `rsvg-convert`.
- Windows startup (2026-12-13). Booted a copy of the WinBoat Windows 10 disk directly in QEMU/KVM with
  an RTX 4060 Laptop GPU passed through, driver 595.79 and a virtual display. Retail D3D8 started.
  With the mod, D3D9 device creation left an x87 divide-by-zero pending. The game enabled the exception
  and the next vertex buffer creation crashed in the NVIDIA driver, even in passthrough mode.
  Clearing the pending flags on return from device creation passed three launches, passthrough and AA off.
  At 1280×800 with 4× MSAA the Zoo hub ran at 6.2–6.3 fps on Windows D3D9. With the fixed build and
  DXVK 2.6.2 x32 d3d9.dll beside taz.exe, Remaster ran at 60.6–60.8 fps in the Zoo hub, 61.3–61.8 in
  Looney Lagoon and 60.7–62.1 in City Hub (three 300-frame samples each after loading, vsync on).
  Repeated the Zoo test after a network disk interruption. All 12 quickloads in the complete runs
  worked, as did pause, F11, AA off/on and exiting to Windows. The virtual display offered only
  1280×800. Forced 1024×768 and 1280×720 resets kept the old size. DXVK warned about dithering.
  These results exclude loading stalls and remote display latency. Logs and screenshots are in
  `extracted/look/reports/leb-windows/playtest/`.
- Windows 10 in WinBoat (2026-12-11): the RDP adapter requires borderless presentation and a separate
  R32F shadow target. The full installer enables Large Address Aware on the retail executable. Continue
  from slot one reached Yosemite Zoo, and quicksave, quickload, City Hub and a live display reset worked.
  At 1280×720 with 4× MSAA the software renderer averaged 1089 ms/frame in the Zoo. At 640×360
  without MSAA it averaged 492 ms/frame. GPU-backed Proton held the 60 Hz cap in Zoo and City at
  2880×1800 with 4× MSAA. Physical Windows GPU performance still needs a hardware measurement.
- WinBoat CPU scaling in Yosemite Zoo, same save and camera, 1280×720 and 4× MSAA with 6 GiB guest RAM:
  increasing the VM from 4 to 8 vCPUs reduced Remaster frame time from 1063 to 787 ms. At 8 vCPUs F11 HD
  measured 343 ms and F11 Original measured 143 ms. An isolated shader build that skipped the surface
  shadow lookups while still drawing the shadow maps measured 747 ms. The guest uses Microsoft WARP.
- Step 1 is done (2026-11-21): the whole mod runs on Direct3D 9 through a built-in d3d8to9, and the hub's 5,353 static
  world pieces draw as 832 merged draws. Checked in game: `extracted/look/reports/step1/`.
- Step 2 is done (2026-11-22): the zoo hub draws pass 3's materials, foliage, grass, sky, water, soft shadows, AO, bloom
  and tone mapping in game, with the HUD ungraded. `master`'s camera, level ending and grass fixes are merged in.
  Checked in game: `extracted/look/reports/step2.md`.
- Step 3 is done (2026-11-22): 12 routes across the hub, with fixes for glows burning to white, shadows while walking,
  grass under the player, scenery at the camera, and the game's own screens. Report: `extracted/look/reports/step3.md`.
- Step 4 is done (2026-11-22): the city hub (scene 8) is a moonlit night city through the same pipeline, with street
  lamps, lit windows and signs. Report: `extracted/look/reports/step4.md`.
- Step 5 is done (2026-11-22): the zoo has hard-edged cliffs, finished buildings, a creased elephant, real 3D barbed wire, a stone moat bank
  and a proper water bed. On-screen messages no longer drop the picture to the flat look, and the moat no longer breaks
  up when the camera skims it. Report: `extracted/look/reports/step5.md`.
- Planet X, the room behind the doors between hubs, has its own Remaster look (2026-11-22). It is not a scene: the same model
  sits far below each of the four hubs' levels, so `look.c` swaps to shared look data (`scene30`) while the camera is down there.
  It works from all four hubs, including the west and Taz hubs, which have no Remaster data of their own. Images:
  `extracted/look/reports/step6/planet/`.

Measured on the desktop (RTX 4070, 2880x1800, 4x MSAA, vsync off, 3 runs of 600 frames, fixed view). Zoo hub: Remaster
7.18-7.44 ms per frame, HD 1.63-1.64. City hub: Remaster 5.58-5.67, HD 1.56-1.61.

Memory, measured under Proton: Proton lifts the game's 2 GB limit by default, so normal test runs show about 3,500 MB free.
With the real limit on (`STEAM_COMPAT_CONFIG=noforcelgadd`), 23 level loads across 8 levels never went below 1,435 MB free,
so the game uses about 600 MB. With the 4 GB flag set in the exe, the same walk kept at least 3,485 MB free. Only the two
hubs have Remaster data so far, and real Windows is not measured.

## Step 6 in progress (2026-11-23)

The user's first play-through fix list is merged: floating logs, fence height, Taz's fur and face, a 3D zoo boat, rings, blue
fences, chains and gates, trunks inside their railings, the city's tree, supermarket lights, background buildings, railing and
crane chains, and Planet X (`scene30`) with grass, rock, a round dome, a smooth hull and redrawn space.

- Current dressed scenes: zoo `extracted/look/pass7/zoohub-dressed.blend`, city `extracted/look/city/pass3/cityhub-dressed.blend`,
  Planet X `extracted/look/planet/pass2/planetx-dressed.blend`. Export each with `tools/look/export.py -- --level <level> --runtime <dir> --cpu`:
  a busy GPU can bake black, and the export then stops with an error.
- Character models use a new six-bone format, 138 MB instead of 53 MB. The new DLL skips the old files. The built ones are in the test
  copies' `taz-hd/meshes`; `extracted/meshes/out` is still old, so run `tools/models.sh` for the 20 models before packaging.
- The user's playable copy is `~/Games/taz-agents/play` (Lutris: "Taz: Wanted Remaster"). Its DLL and data are its own copies, so
  update it after each reviewed batch. Tests must not touch it.
- Sound distortion: measured as the game's own files and mix, not the mod. No fix is chosen. Evidence and options:
  `extracted/look/reports/step6/sound/`.
- Checked on the merged build (2026-11-24). Planet X: Taz walked through the real zoo door 6 times and back 5 times, and the look
  switched each way. Costumes: 11 draw in all three looks, but only the zoo's reindeer ran on real Remaster level data, and the ninja
  was not compared on his floor polisher. Lowest free address space with the real 2 GB limit: 1,331 MB over 27 loads of 12 levels.
  Uncapped at 2880x1800, 4x MSAA: zoo 7.56-7.57 ms, city 6.00-6.30 ms. Report: `extracted/look/reports/step7/rig/`.
- Not checked on the merged build: level-complete cutscenes (they could leave static 3D chains or fences behind).

## Step 7 in progress (2026-11-24)

Rolling out the look, two tracks at a time. Track state and resume steps: `extracted/look/reports/step7/RESUME.md`.

- Main menu, loading screens and pause menu have a Remaster version (`extracted/look/reports/step7/screens/`). Copy `scene01` and `screens`
  from `extracted/look/screens/runtime/` into `<game>/taz-hd/look/`. Not yet in the user's playable copy.
- For the user to judge: the deep blue loading screens, and the menu's brown dirt path where the original is flat orange.
- The continue screen (also the game over) has a Remaster version; rules pages (the book before boss levels and bonus races) keep the HD art
  (`extracted/look/reports/step7/screens2/`; data `scene31` and `screens` from `extracted/look/screens2/runtime/`). The rules backdrop goes soft and
  amber behind the unchanged book; the continue room (its own look, number 31, chosen by camera position) is a dark cave with a lamp on the cage.
  Map screens kept: full-screen posters whose colour-coded routes a regrade would fight. Normal levels have no rules page. All in the playable copy.
  User 2026-11-25: keep the continue room; the soft amber rules backdrop was reverted (its stars went blurry).
  Character pale paint is shaded in every level (user's pick, 5277d15): the hold at HD's bright cream read like the flat original.
  AO and bloom run at quarter size only (user saw no difference; about -0.3 ms in the zoo and city hubs). Paused-frame blur slightly softer.
  Saguaros are ribbed and domed, a muted olive with soft grooves (striped like the paint they read as a watermelon); museum, west hub, Grand Canyon,
  canyon race; data `extracted/look/saguaro2/<level>/runtime` (department store's flowers: `extracted/look/saguaro/deptstr/runtime`).
- Not checked: bonus-level loading art, a gamepad in these menus, where `boss.png` and `guide.png` splash images appear, continue screens outside westboss.
- City world done: department store, museum, construction site and city boss (`extracted/look/reports/step7/city-levels/`). Data is in
  `extracted/look/city-levels/<level>/runtime/sceneNN`. Not in the user's playable copy. Not checked: finishing a level, win and lose
  screens, the museum's real entry, the 2 GB limit, uncapped frame time. Museum jumps drop Taz into a fall and city boss jumps crash,
  so test them through the routes in that folder's `notes.md`.
- Zoo world done: ice dome, safari, aquarium and zoo boss (`extracted/look/reports/step7/zoo-levels/`). Data is in `extracted/look/runtime-step7/`.
  Not in the user's playable copy. Safari and the aquarium were mostly seen from fixed cameras, because Taz got stuck early on the test walks.
  Known leftovers: safari's flat tree canopies and palm leaves, painted green edges, a flat cyan water area in one view; faint straight
  lines across the aquarium's sea; slightly hazy ice dome snow.
- Zoo boss F5/F9 across the end-of-match replay: fixed by 084d699 (the replay's end frees the goal-effect texture; freeing a game texture now voids the
  quicksave, so F9 is refused). `master` still crashes 9 of 9 and needs that commit for a release (`extracted/look/reports/step7/crashes/notes.md`).
- Cutscenes use the level's Remaster look and keep their own props (`extracted/look/reports/step7/cutscenes/`). The mod tells a cutscene's textures
  from a level's by the pak they loaded from, so this needs nothing per level. Watched 14 of the 29 cutscenes plus two level endings. Open: the
  Tasmania intro's sky can flash flat lavender (in HD and Original too), and a bark strip crosses the zoo boss pitch in its intro.
- West hub done (`extracted/look/reports/step7/westhub/`, data in `extracted/look/westhub/runtime/scene13`): sunlit desert, 6.56-6.85 ms uncapped. Planet X
  worked through its real door from this hub. Not checked: popping in motion, a full walk on foot, the moving train's new chains, its cutscenes, the 2 GB limit.
  Known leftovers: Taz's cream face and belly are paler than HD, canyon walls keep big flat faces up close, and the arch's green prop is low-poly.
- Taz hub done (`extracted/look/reports/step7/tazhub/`, data in `extracted/look/tazhub/runtime/scene18`): turf, dirt paths, clear ponds with fish, the game's
  sky. 6.25M scattered triangles, 7.93-8.06 ms uncapped. Planet X unchanged from this hub (3 real door trips). Not checked: the intro flyover frame by frame, the
  boss doors, a walk on foot, resize, the 2 GB limit. Step 11 polishes the pink cliffs, pond banks and red-sided huts.
- West levels done: ghost town (night), goldmine (keeps its magenta), Grand Canyon, westboss; hub walls raised in relief, Taz's cream fixed by a
  per-level fill. Grand Canyon is the heaviest level so far (11.7 ms uncapped under load, 7,715 world draws). Westboss starts on its rules page: press Jump.
- Taz bosses done: tazboss1 (Disco Volcano; `glow_add` draws its additive flames as the game does) and tazboss2 (Sam's zeppelin). Taz's cream reads cooler
  than HD in tazboss1. Step 11 brightens the zeppelin's force field.
- Bonus levels done (21-29): eight reuse their story level's block through `_bonus()` in `levels.py`; detasmania has its own on the Taz hub's surfaces.
  rcgoldmine, rcicedome and deconstruct used to drop Taz into an endless fall from the test jump (leftover start point names; fixed in `capture.c` 2026-11-27).
  Deconstruct is dark and Taz reads as a dark shape there; deaqua's flat deep-blue sea is now clear turquoise water over sand.
- Every scene now has Remaster data, and the user's playable copy has all of it (2026-11-24, e1852b5).
- Real 3D objects in place of painted cards so far: safari, Taz hub, west hub, museum (cloth banners, saguaro), department store (one 3D flower per
  painted flower in the beds), safari race, Grand Canyon and its race (saguaros, barrel cacti, signs on boards), zoo boss (leafy bushes), museum race (cloth
  banners), ice dome and its race (real bulbs on a sagging wire), ghost town (round rails with turned balusters, an iron fence of real
  bars), Taz boss 1 (a real red tube truss), goldmine (real sawn plank fences), construction site and deconstruct (real chain links on the crane). The rollout is complete (2026-11-25). The construction site's lit signs and tyres, westboss, goldmine, city boss, aquarium, Taz boss 2, main menu and detasmania were surveyed and left
  alone: their flat art is lit signs, gameplay signs, posters, crates, effects, floor panels or models. The playable copy has these (2026-11-24).
  Candle flames stay the game's animated cards (3D would lose the flicker); burning crates and campfires are 2D sprites the look data can't reach.
  3D train smoke was built and reverted: the puffs are hidden in tunnels and cuttings, and the test camera could never show one to judge.
- What Taz's spin throws (2026-11-28, branch `spinfx`): dust puffs, rock crumbs, and the flowers and leaves torn from plants get Remaster art. User, same day:
  the first flowers (rendered from the beds' 3D model) were too big and read as ten-pointed stars, and the dust was weak; now flowers have four or five round
  petals at 70% of the card, matte and toned down (user: too bright and plastic), and the dust is a soft cloud filling the card (`tools/look/sprites.py` into `<game>/taz-hd/look/sprites/`). Seen in the department store's
  beds; the leaves and the Taz hub's flowers use the same path but were not seen thrown. In the playable copy (8fd8767).
- The 3D flowers in place of painted ones now match (user, 2026-11-28): five round petals in toned-down colour (`props3d.flower(round_=True)`), in the
  department store beds, the Taz hub plants, the title screen and the safari race; the spiky plants keep pointed petals. Data `extracted/look/roundflowers/`
  (re-exported from each installed export's dressed scene; counts unchanged). Seen in the store's beds only. In the playable copy (backup of the four
  scenes: `~/Games/taz-agents/play-backup-2026-11-28-flowers`).
- For the user to judge in the west: the game's painted canyon stripes are kept on its own shapes. The zoo's rebuilt 3D rock would add depth but replace them,
  and the choice carries to ghost town, goldmine, Grand Canyon and westboss.
- For the user to judge in the city levels: real paint replaces baked colour (store's blue, museum's pink floor, construction huts teal to yellow).
- Crashes track (2026-11-25, `extracted/look/reports/step7/crashes/`): Taz boss 1 closed a few seconds after the test win when a non-player touched a
  player-only object (taz.exe+0x23537, also on `master`); `asserts.c` now skips that touch (0 of 5 after, was 1 of 2). A real fight win was not tried.
  Not reproduced in about 60 Continues and 34 level changes: the d3d9.dll +0x1222a6 crash (freed DXVK memory written earlier; seen once on a zoo boss
  Continue and once on an rcsafari retry after about 30 loads and 300 screenshots), and one Continue-room crash in `merge.c` `add_piece` on a freed vertex buffer.
- Playthrough QA (2026-11-25, `extracted/look/reports/step7/playthru/notes.md`): every level and hub on foot, 60 fps throughout. Goldmine sign and menu lawn fixed
  (flatscan); Taz in the goldmine fixed (user pick C). Gamepad not covered.
- Flatscan (2026-11-25, `extracted/look/reports/step7/flatscan/`): the goldmine's candy sign was hidden by raised rock built out in front of it; relief now
  goes flat near gameplay objects (ghost town and Grand Canyon get it on their next export, unchecked). The main menu's right-hand lawn gets lawn and grass.
  Both in the playable copy. User picks, in the playable copy: ice dome coloured 3D firs and icicles; goldmine Taz lit at half strength by the lanterns
  (`char_lamp 0.5`, also the goldmine race). Ranked list of what's still flat: `survey.md`.
- Iceroll (2026-11-25, `extracted/look/reports/step7/iceroll/`): the 3D firs and icicles also in the ice race and the zoo hub's ice gate. The ice dome had
  built 2-6 firs inside each other per painted tree; now one each (122 to 49 firs, ice dome look 2.5 ms a frame, was 2.9). Ghost town, Grand Canyon and
  the canyon race re-exported with relief flat near objects; only rock right beside a cube stack, the RACE board and a door changed. In the playable copy.
- Flat2 (2026-11-25, `extracted/look/reports/step7/flat2/`): Taz boss 1's slotted walkway band is a rounded rail over a deep panel with lit pink channels
  (in the playable copy). Built but held: safari star plants as stacked 3D tiers (lost the paint's sharp outline, read soft) and city boss tube panels
  and truss as real lattice (read duller than the paint); the flat3 track reworks both. The ice dome's "snow drifts" are plain white ground, not cut-outs.
- Flat3 (2026-11-26, `extracted/look/reports/step7/flat3/`): safari star plants rebuilt as crisp faceted star tiers keeping the paint's dark outline
  and pale inner line, and its blue and purple roof fringes as thick zigzag skirts; both in the playable copy. Aquarium palm crowns and zoo boss hedges
  already read fine. For the user: city boss panels in bold lemon and red (`cityboss-colours.jpg`, data `extracted/look/flat3/cityboss-c`, not installed;
  the lattice loses the painted cards' deep blue and glow), and ghost town's rails as real boards (`ghost-rails.jpg`, duller than the paint; superseded
  by flat4's retry). Board fences now use a quarter of the triangles, the goldmine's railing re-exported 2026-11-26: same look, 5,472 to 1,440 triangles, in the playable copy.
- Flat4 (2026-11-26, `extracted/look/reports/step7/flat4/`): the construction site's white picket fences are real pickets and rails in the level's
  night blue, slanted broken pickets leaning, thick posts kept (in the playable copy, +60k triangles). Dropped: chain-link and electric fences (3D wire
  came out coarse, pale and heavy; the paint already reads as fine wire), city hub road barriers (only seen from outside the play area). For the user:
  ghost town rails as boards keeping the paint's stripes and brightness (`ghost-boards.jpg`, matches the paint plus thickness; branch
  `held-ghost-boards`, data `extracted/look/flat4/ghost`). If dropped, the `boards` kind and `board` material in export.py lose their only user.
- Canyon (2026-11-26, `extracted/look/reports/step7/canyon/`): the big flat west walls built out as level rock strata in their own paint, replacing the
  thin relief. Held, not installed (branch `canyon`, data `extracted/look/canyon/`): up close the slabs read patchy with smeared paint, mid distance
  barely changes, and level bands cross the painted stripes the 2026-11-24 decision keeps.
- Westrail (2026-11-26, `extracted/look/reports/step7/westrail/`): Grand Canyon's painted guard rails are lavender steel beams on timber posts with
  bolts, its plank cards (tower X braces, rail fences) real boards, and the rock relief no longer draws its invisible walls as solid brown sheets
  (one hid the steel bridge). In the playable copy (+10.6k triangles, look code about +0.1 ms). For the user: plank ramps in wood grain and blue
  pipes in steel finish instead of sandstone grain (mild; branch `held-ramp-grain`, data `extracted/look/westrail/grandc-c`). Dropped: canyon race
  plank fences (paler or plain blocks as boards), west hub (nothing flat worth it), the Grand Canyon wire gate.
- Review answers (2026-11-26): canyon strata, ghost town boards and Grand Canyon ramp grain dropped. Railfit (`extracted/look/reports/step7/railfit/`):
  Grand Canyon guard rails are one pair of beams with an open gap (the beams on both post faces had filled each other's gap); its boards lost the
  hard dark dashes the paint's grain strokes left (that code deleted); firs in the zoo hub, ice dome and ice race are about a fifth slimmer, sized from
  the painted tree's lower third, so Taz stops in front of the branches as in HD instead of inside them. All in the playable copy. Bosscol
  (`extracted/look/reports/step7/bosscol/`): city boss 3D panels in the cards' own colours, matching the paint in wide views, darker up close; code
  merged; the user kept the 3D panels, data `extracted/look/bosscol/cityboss-h` in the playable copy. Pink Taz boss 1 channels, no sky reorder and
  the dropped fences, hedges and leaves confirmed.
- Optimization pass (2026-11-25): most levels run 1.3-2x faster uncapped at 2880x1800 with 4x MSAA, look code 0.5-2.5 ms a frame (was 3-7), no intended
  look change. The zoo and city hubs are now limited by the GPU (grass is about 1.75 ms there); most other levels by the game's thread. Tables and the
  profiling patch: `extracted/look/reports/step7/optim/`. Not measured: main menu, Planet X, zoo boss and ice dome (their state changed between runs).
  For the user to decide: lower-resolution AO or bloom (0.3-0.5 ms GPU, changes the picture); drawing the sky after the world (most of 0.34 ms GPU,
  changes draw order against the game's own backdrops).

## Step 8 polish (2026-11-29)

- Installed before this session: the zoo safari temple gate and ice palace arch (`c4f8c3b`), stronger tornado ribbons
  (`5a20f41`), watchtower posts seated on stone plinths and vibrant pink-magenta castle paint (`0e726df`), and safari's
  dyed plateau lawns with shaggy hanging moss (`1ce4504`). Evidence: `extracted/look/reports/step8/review-fixes.jpg`.
- Taz hub (scene **18**, not the main menu's scene 1): the six painted cliff-top zigzag bands are shallow rounded sod
  lips with drooping grass. The rock beneath uses companion rock paint, on the original faces at their original height.
  `turf_edges` and `turf_underpaint` in `levels.py` drive the reusable treatment in `props3d.py` and `export.py`.
  Data: `extracted/look/tazedge/runtime/scene18`; about 4.02M exported triangles, below the 8M scatter limit.
- Spin dust: broad, translucent density replaces the strongly shaded scallops, and dust does not write depth.
  The game's late black copies of the white puffs now give a faint underside instead of painting a dark trail over them.
  Sprite textures and temporary state now restore immediately after each draw,
  before the game can change state for another draw. Data: `extracted/look/tazedge/sprites/cloudgrey.dds`.
- Looney Lagoon (scene 6): a separate model of its rotated castle, gate tunnel, terrace, tall keep and side tower, in the
  zoo castle's pink-magenta stone and pale lilac trim. The bridge, chains and EXIT banner stay. Shared stone trim elsewhere
  is preserved through `rebuilt_regions`, which replaces only static draw geometry inside the castle's bounds.
  Data: `extracted/look/aquacastle/runtime/scene06`; castle 14,197 triangles. Reports: `extracted/look/reports/step8/tazedge/`
  and `extracted/look/reports/step8/aquacastle/`.
- Visually verified in the private `tazedge` copy, then installed into `~/Games/taz-agents/play` with a full reflink backup
  at `~/Games/taz-agents/play-backup-2026-11-29-tazedge-aqua`. Review: `extracted/look/reports/step8/tazedge-aqua-review.jpg`.
  Checked: fixed views, running/spinning, F11, pause, quickload, resize and level changes. One uncapped fixed-view spot
  measurement at 2880x1800: 6.95 ms/frame, look code 2.75 ms; no controlled before/after performance comparison.
- Remaining art work: other flat or boxy buildings across the hubs and levels, and ground-level painted lawn/path joins.
- Wild West station (scene 13): its roof now has separate lapped blue metal sheets, folded seams, washers and hex bolts,
  with timber fascia. The ticket office has individual green clapboards and its gold base band. The model follows the
  original roof tiers and splayed walls; the platform, steps, doors, clock tower, signs and train keep their game geometry.
  `buildings.py` builds the 34,725-triangle replacement from captured faces. Named face groups in `export.py` keep each
  roof texture's triangles separate, so neighbouring tiers cannot pair across a seam. Scene total: about 1.26M triangles.
  Data: `extracted/look/station/runtime/scene13`. Verified front, roof, platform and gable views, movement/jump,
  F5/F9, F11, pause, two display resets and a level round trip under Proton. Installed into `play` after visual review;
  backup: `~/Games/taz-agents/play-backup-2026-11-29-station`. Review: `extracted/look/reports/step9/buildings/station-review.jpg`.
- Station texture follow-up: the new roof's generic iron grain read too flat. The panels now use their own procedural
  worn-paint material with soft mottling, scuffs and fine normal grain. Only the station roof uses it; existing material
  tiles match the previous export. Geometry and the 1.26M scene triangle count stay the same. Verified close/wide views,
  F11, level reloads and two display resets, then installed in `play` (backup `play-backup-2026-11-29-station-texture`).
  Comparison: `extracted/look/reports/step9/station-texture/texture-review.jpg` (previous finish left, textured right).
- Remaining moss pass (2026-11-29): the texture and captured-geometry audit found 324 unfinished curtains in the safari
  race and Detasmania, plus three curved ledge runs in the zoo boss arena. The race and Detasmania use `hang_moss()`;
  the zoo boss gets leafy ledge moss and vines along 20 top edges. All seven original curtain textures are hidden.
  This includes 36 angled race pieces the old filter skipped. The shared drip edge finder follows the painted UV top
  along sloping ledges and takes each edge's outward direction from its own face. Curtain parent samples use
  upward-facing ledge surfaces, retaining their original names after lawn materials change during dressing. The race
  has no blue `pestsaf05` plateau material, so its blue curtains use nearby ledges instead.
- Tazland's lower cliffs and island sides now have rounded moss colonies over green paint: 17 used texture families in
  scene 18 and 14 in the menu islands (scene 1). The reusable `paint_moss` rules clip `painted_moss()` geometry to source
  UV masks, add horizontal relief, surface grain and short trailing tufts, and retain the original walkable heights and
  collision surfaces. The six approved upper sod lips and the menu's existing trees and turf remain.
  Data: `extracted/look/moss/<level>/runtime/sceneNN`; scene totals about 5.50M (Tazland), 3.51M (menu), 3.84M (race),
  0.79M (Detasmania), and 2.35M (zoo boss), all below 8M. Reports and coverage inventory: `extracted/look/reports/step9/moss/`.
- Visually checked in the private `moss` copy, including all curtain colours, angled pieces, cliff patches, menu islands
  and zoo ledges. Movement/spin, F5/F9, F11, pause, level round trips and four resolution resets passed under Proton;
  final geometry and hidden-texture checks passed. Installed scenes 1, 7, 18, 26 and 29 into `play`, with file hashes
  matched to the tested data. Backup: `~/Games/taz-agents/play-backup-2026-11-29-moss`. Comparison:
  `extracted/look/reports/step9/moss/review.jpg` (before left, after right). No full playthrough or performance comparison.
- Purple moss follow-up (2026-11-29): the story Safari and Safari race purple ledges use a continuous moss cushion
  with shorter irregular lobes, overlap at card joins, and a finer surface grain. The purple lawn colour and collision
  are retained. The hidden texture sets and material bindings match the previous exports. The scene totals are
  4.20M and 3.82M triangles. Data: `extracted/look/purple-moss/runtime/`. Fixed and moving views, F11, F5/F9 and a
  level round trip checked in-game. Comparison: `extracted/look/reports/step9/purple-moss/review.jpg`.
- Haunted gatehouse and Ghost Town roofs (2026-11-29): modelled overlapping roof courses follow the captured static roof
  faces and their UVs, retaining the painted edges, damage and nail marks. The new material restores fine grain over
  the paint. The courses add 6,370 triangles in the West hub and 1,900 on Ghost Town's slate roof and green shelter.
  Data: `extracted/look/continued-polish/runtime/`.
  Roof comparisons and the City, West hub and Safari gameplay checks are in `extracted/look/reports/step9/continued-polish/` and
  `extracted/look/reports/step9/purple-moss/`.
- After Proton checks, the four updated scenes were installed into `play` and matched against the private test copies by
  file hash. Backup: `~/Games/taz-agents/play-backup-2026-11-29-purple-moss-and-roofs`.

## Step 9 reliability (2026-11-29)

- Fixed the early Taz hub F5/F9 hang. The previous channel-table fix did not cover sound sample buffers owned by
  records in the restored heap. Their resource callbacks now retain buffers needed by a save, clean up newer samples
  before loading, and release retained buffers when the save is replaced or invalidated.
- Verified: 94 successful loads across Taz hub, city hub and Looney Lagoon, including the early-save/spin/F11 sequence
  that hung after two loads on the previous DLL. Save replacement, level changes and two display resets passed;
  invalid saves were refused. Captured audio remained active after loading. No crash or assert in the logs.
- Built without warnings and visually checked in the private `tazedge` copy. Installed the verified DLL into
  `~/Games/taz-agents/play`; backup: `~/Games/taz-agents/play-backup-2026-11-29-quicksave`.
  Evidence: `extracted/look/reports/step9/quicksave/notes.md` and `final-after.jpg`. Tested under Proton only.

## Step 10 terrain edges (2026-11-29)

- Softened the painted grass-to-dirt joins in the Zoo hub, Safari and the Safari race. The new contours use the game's
  terrain UVs and the existing grass and dirt materials.
- Ice Dome and its race have shallow rounded banks on the snow side of the track edges. Looney Lagoon's three yellow
  cliff-cap textures now follow rounded sand ledges, with the painted sawtooth shadows removed from the red strata.
  Geometry follows the captured terrain. Scene totals are 0.49M for Ice Dome, 0.26M for the ice race and 0.09M for Lagoon.
- The exporter writes 36 paint replacements across six scenes. A world-material bind supplies the new paint to the existing
  draw and its material masks. The quick draw restores the game's stage 0 texture immediately, and the merged draw uses its
  existing state block. Data: `extracted/look/terrain-edges/runtime/`. Evidence: `extracted/look/reports/step10/edges/review.jpg`.
- Checked under Proton in two private copies, with fixed views, movement, quickloads, pause, F11, two display resets and level
  round trips. The geometry and bind audits cover all six scenes. Installed into `play` with the tested DLL and verified file hashes.
  Backup: `~/Games/taz-agents/play-backup-2026-11-29-terrain-edges`.

## Step 11 visual polish (2026-11-29)

- Tazland's red huts have shallow lapped siding over the painted plank courses. The pond banks are welded and rounded
  in between their original rims, with fine erosion and a separate earth finish. The cliff detail tile uses soft clay
  layers and matte grain under the original pink paint. The roofs, water surfaces and level collision use the existing data.
- Looney Lagoon's flat palm fans are replaced by 80 stems with drooping leaflets. The existing trunks carry the new crowns.
  The title screen's tree-house canopy keeps its leaf shell and removes the original paint only inside the two crown bounds.
  The lawn shares those textures and stays on its existing material.
- City hub searchlights use the vertex-alpha falloff without flat face normals, reducing brightness steps across the blimp's cone.
  The zeppelin's cyan force-field shell gets a brightness lift in Remaster, with the game's animation, alpha and electric arcs.
- Exported scenes 1, 6 and 18 with CPU Blender. Checked all three plus the two effects under Proton with matched or comparable
  views, and spot-checked movement, F5/F9, F11, pause, two display resets and scene changes. Data: `extracted/look/visual-review/runtime/`.
  After checks, installed the tested DLL and three scenes in `play` and verified their hashes. Backup: `~/Games/taz-agents/play-backup-2026-11-29-visual-polish`.
  Review: `extracted/look/reports/step11/visual/review.jpg`.

## Step 12 visual fixes (2026-11-29)

- The West hub arch prop keeps its green paint with a softer bevel and finer grain. The rebuild covers the 22 captured prop
  triangles by the arch. Other parts of the station that share its texture keep their original geometry.
- The Zoo hub south bank has a shallow layer of soil below its path. At the low camera angles that could see through to the
  green sky backdrop, the soil closes the opening. The change is in the render mesh, with the existing walkable ground and water.
- The tutorial ribbon keeps the fractional part of its fade step and emits at the 60 Hz rate on faster displays. Under Proton,
  eight consecutive frames showed 126–144 visible ribbon particles at 60 fps and 139–144 at 176 fps. The stock uncapped run reached 350.
- Planet X's door leaves cast sun shadows using their most recent game transforms. The renderer retains the last pose of each
  leaf that leaves view. The Tazland round trip verified changing caster matrices through the door swing and a return to the hub.
- Two-player She-Devil uses a 49,824-triangle mesh built from Looney Lagoon captures. The game loaded the replacement in split-screen
  Destruction and drew it during play. The asset is `extracted/meshes/out/8802e2ee3f8c5d75.bin`.
- The verified DLL, three scenes and She-Devil mesh are installed in `play`. The backup is `play-backup-2026-11-29-visual-fixes`.
  Review images, logs and file hashes are in `extracted/look/reports/step12/visual/`. The user's full playtest comes next,
  followed by compatibility, packaging and release.

## Looney Lagoon palms (2026-11-29)

- Rebuilt ten palm crowns around the existing trunk sockets. The 80 mature fronds have tapered stems and broader,
  folded leaflets. Thirty shorter upright fronds fill the centres, and the lower fronds have continuous tips.
- The CPU export has 137,162 scene triangles. The other 379 prototypes, material bindings, textures and settings
  match the previous export byte for byte. Verified under Proton from five matching views and through movement,
  F5/F9, F11, pause and a Zoo hub round trip.
- Installed the verified scene 6 binary in `play`. The comparison, previous binary, log and install hashes are in
  `extracted/look/reports/palm-fronds/`. Runtime export is in `extracted/look/palm-fronds/runtime/`.

## Shadows audit (2026-12-19)

- Look additions (kit trees, fences, rebuilt buildings, flowers, pebbles) never cast: shadow passes cut
  alpha with `tex2D(...).a - cut`, and the look data's DXT1 paints read alpha 0. Opaque materials now skip
  the cut in shadow passes; cards and grass keep their cut.
- Placed world draws only cast for a hard-coded filename whitelist; now every opaque placed draw within
  reach of the near map casts (with its texture alpha cut). Solid replacements also all cast, including
  destructible trees, gates, cacti, ice-dome firs and Water Park slide pieces. The per-frame solid table
  grows instead of stopping at 128.
- The near character map now follows the nearest on-screen character (base 1800, up to 2600 units), picks
  up nearby look geometry and placed props, scales its depth range with its width, guards sampling to its
  bounds, and is skipped when no casters were recorded.
- Static and near shadow sampling compare depths with `step` in both depth-texture and R32F modes (the
  depth-texture path previously summed depths, making shadows weak and depth-dependent), and taps outside
  either map count as lit.
- Verified in zoo hub (fence pickets, pebbles and Taz cast; quickload, pause, F11 and scene round trip),
  Safari (gate leaves cast large shadows), West hub (sign posts and barrels cast), city and Looney Lagoon
  loads. No errors in logs. Look code 3.16 ms/frame in zoo hub (other test games running). Review images
  and notes: `extracted/look/reports/shadows/`.

## How the pieces fit

1. `taz-hd\world` trigger records the level (`capture.c`).
2. `tools/worldview.py` rebuilds it in Blender. Check: it matched the game's frame to 0.18 px on average.
3. `tools/look/dress.py` dresses it through `tools/look/kit.py`. Each level is a block in `tools/look/levels.py`: a table
   of texture-name patterns -> roles, sun, grade, sky, and hand items. Keep those few, since how this scales to 27 levels
   is the main question.
4. `tools/look/export.py` writes the additions to `taz-hd\look\sceneNN\`; `look.c` draws them.

Rerun commands: see the usage lines at the top of `dress.py`. Look data: `blender -b extracted/look/pass7/zoohub-dressed.blend
--factory-startup --python-exit-code 1 -P tools/look/export.py -- --level zoohub` (for `cityhub` use `extracted/look/city/pass3/cityhub-dressed.blend`; Planet X: `extracted/look/planet/pass2/planetx-dressed.blend`, `--level planetx`). Shaders: `src/d3d8/shaders/build.sh`
regenerates the checked-in `look_shaders.h`. In-game: `qa/lookhero.sh`. `blender` here means
`~/.local/share/devtools/blender/blender`.

## Decisions

- Renderer route: translate the game's D3D8 calls to D3D9 in-process (d3d8to9 by crosire, BSD-2,
  github.com/crosire/d3d8to9, approved by the user), and draw the static world as merged buffers. D3D8 blocks
  real instancing, soft shadows, float targets for bloom and proper materials; a separate 64-bit renderer process
  is not worth it unless memory becomes the wall. Compress the HD textures to free address space.
- d3d8to9 is compiled into our DLL under the existing hooks, so the mod's D3D8 code keeps working. Its shader path
  through d3dx9_43.dll is replaced by direct bytecode conversion, since stock Windows doesn't ship that DLL.
- The merge only takes opaque or alpha-tested static world draws. The game still decides each frame which pieces are
  drawn, so a piece it stops issuing disappears as it would have.
- F11 cycles three looks (user, 2026-11-21): Remaster, HD (the `master` look: HD textures and models, no look
  additions or post) and Original 2002. Swaps are instant, with nothing reloaded. Only disabling Remaster limits F11 to HD and Original.
- Stay on D3D9 through step 5 (user, 2026-11-21). Newer APIs would add GPU-simulated grass, BC7, cheaper AO and ray
  tracing, but need a new renderer for everything the game draws. Revisit at step 6 from in-game results; if we jump,
  the candidate is Vulkan in a separate 64-bit process, which also removes the memory limit.
- Step 2 grade, judged in game against pass 3: the art's saturation x1.17, contrast x1.26, bloom x0.3; character albedo
  x0.7 and partly desaturated. Levels 1-3 and the debug views are deleted, so there is one Remaster path.
- Two upscaled game textures (`game_metaledges`, `game_tazcage3`) sit in the look data's `tex/`. Treat that folder as
  game-derived in any packaging.
- Second level is the city hub, not Grand Canyon: a night scene with lamps, pavement and buildings is the harder test of
  what carries over.
- Night levels keep the brightness of the game's baked vertex colours and drop their blue tint. Street lamps come from a
  rule and the baked warm pools, at most 64 per level, looked up through a grid so cost doesn't grow with their number.
- Hand work for the city: 14 texture rules, 12 glow rules, 3 material roles, 2 new CC0 texture sets, 1 hand exception,
  about 25 tuned numbers, nothing placed by hand. Estimate, not measured: 1 to 2 hours of agent time per further level of
  this size plus about 15 minutes of review, and 30 to 60 minutes more for a new surface type.
- Frame rate is a later pass. Don't let it block the look, but don't build anything that can't be made fast.
- The remaster targets modern hardware (user, 2026-11-22). Older PCs are not a reason to avoid a feature or graphics API.
- The Windows installer sets the 4 GB flag on the player's own retail `taz.exe` and uninstalling restores it. We never ship
  a `taz.exe`: it is the game's copyrighted program, and the mod only works on the player's own copy.
- Stay on D3D9 unless a measurement shows a newer API would make the game meaningfully faster after D3D9's own fixes, or
  gives an effect we want (user, 2026-11-22).
- Measured after step 5: frame time is the same from 1920x1200 to 2880x1800 (zoo 7.19-7.21 vs 7.18-7.44 ms, city 5.63-5.96
  vs 5.58-5.67), so the CPU sets the frame rate. The Remaster code on the game's thread is 60-70% of the frame. In the city
  at 2880x1800 with 4x MSAA the GPU also reaches 94-97%. No case to switch API yet: cut that CPU work on D3D9 in step 6, then
  measure again. How much of it is the API's own cost is not separated, and real Windows is not measured.
- Hand work for the zoo art: 21 texture rules, 1 path change, no new assets, no hand exceptions, about 19 tuned numbers.
- Hand work for Planet X: 1 hide rule, 2 dome rules, 1 ground rule, 9 gameplay rules, 4 relief rules, 5 material roles from existing
  CC0 sets, a table of the 10 painted planets, nothing placed by hand, about 50 tuned numbers (estimate). The round dome (a superellipse
  containing every vertex of the game's), its ribs and the smooth hull ring are generated from the game's own rings. The hull ring is laid
  just over the game's faceted one, so collision and everything else stays. Space is the game's three panels redrawn by `tools/look/space.py`
  (original procedural work) at 4096 px: same layout, lit planets, more stars, still turning with the game's own transform.
  Painted surfaces there keep their HD colour through the tone curve (`hold`), and light only shades them.
- Sun is per level and placed for looks; baked vertex shadows are dropped.
- User, 2026-11-24: the goal is a reimagined look, so flat 2D objects (painted cards, bushes, flowers, signs, low-poly props) become real 3D
  objects. Rounded or thickened copies of the painted cards were tried and rejected ("don't look great"). Gameplay objects stay readable.
- User, 2026-11-24: keep the deep blue loading screens and the menu's dirt path. West levels keep the game's painted canyon stripes on its
  own shapes, with depth added only on the biggest flat walls. City store and museum keep their real paint; the construction site gets some of
  its night blue back. The playable copy now has everything merged up to f52df7b (backup: `~/Games/taz-agents/play-backup-2026-11-24`).
- Never move a game surface. Walkable tops keep their height; replacements must contain the collision shape.
- Gameplay objects (books, signs, crates, trampolines, pickups) stay readable and clear of grass.

## Roadmap

1. (Done 2026-11-21) Renderer: move to D3D9 and merge the static world in one go. Everything the mod already does must still work:
   HD textures and models, Taz styles, MSAA, resolution change, F5/F9, F11, menus, map previews, paper books, video,
   screenshots, gamepad. Handle device reset for the new targets.
2. (Done 2026-11-22) Bring pass 3 in game: materials on ground, brick and cliffs, foliage cards, sky and clouds, water, soft shadows,
   AO, bloom, tone mapping, character lighting that fits the world (Taz's outline look clashes with it now), a grade
   that leaves the HUD alone, and grass that fades instead of popping.
3. (Done 2026-11-22) Walk the whole zoo hub and fix what shows in motion: popping, sorting against particles and blended draws, feet in
   grass, hidden pickups, the camera passing through trees and fences, level transitions, quickload.
4. (Done 2026-11-22) Second level (city hub, scene 8) to prove what carries over; measure hand work per level.
5. (Done 2026-11-22) More zoo hub art: sharper cliffs, buildings, the elephant, painted leftovers (zigzag moat bank, barbed wire).
6. (Done 2026-11-25) Rollout to all levels, screens and cutscenes; optimization pass. The Remaster stays in this repo (user, 2026-11-25).

## Known problems

- Taz hub early quickload hang fixed 2026-11-29: sample buffers now survive as long as the snapshot needs them.
  See Step 9 and `extracted/look/reports/step9/quicksave/notes.md` for the reproduction and verification.
- Fixed 2026-11-25 (`extracted/look/reports/step7/fixes/`): rules pages lost their HD and Remaster art after a resolution change (textures that
  survive a Reset now keep their replacements), and the map's Video preview now gets the Remaster pass. Not checked: the preview without MSAA, in
  maps other than Ghost Town's, or through a resolution change while it plays (it should fall back to HD).
- The fade for scenery by the camera is not checked in motion, and the water only along one run beside the moat. A sprite
  closer to the camera than fading scenery may draw behind it.
- City hub leftovers fixed 2026-11-28 (`extracted/look/reports/step8/cityfix/`): shop door glare, lamp-lit grass, searchlight cones, dark close-up
  walls, painted lawn edges and pavement lines. Lawn edge: slabs run up to the real blades (the painted teeth as soil read as brown shards).
  The hub's ground ambient rose (0.054/0.065/0.110 to 0.170/0.137/0.121). The 2026-11-29 canopy and arched-door glare fix
  (`589b5ef`) matches the installed data and was checked in close views, a plaza walk, pause, quickload and two resolution resets.
  Step 11 reduces the blimp beam's facets. The city intro flyover still needs review.
- Title screen and menu fixed 2026-11-28 (`extracted/look/reports/step8/menufix/`): the three trees are real leafy trees (canopies were ruled as
  lawn and grew grass), orange shore, saturated water, clock, pizza box, fridge and Taz no longer washed out. The menu sets `desaturate 0`,
  no bloom and `hold_shade 0.5`. Step 11 removes the big tree's old canopy from under the leaf shell. Tutorial book: ribbon as bright as HD's, halo quad
  not drawn. Not checked: sub-menus, the attract demo, other levels' books and other `powerupglow` uses, levels that hold paint (Planet X, bosses).
  `qa/tomenu.sh` overshoots the new menu; use `step8/menufix/mf.sh`.
- City levels' coloured light is back (user pick 2026-11-28, `extracted/look/reports/step8/citycolour/`): blue store, red lamp and tint round the
  museum display, yellow hut and warm pools on the site. Level data only. Fresh exports on 2026-11-29 confirmed that bonus scenes
  21, 23 and 25 already use the approved lighting: each installed `scene.bin` and `level.ini` matches its new export.
  All three loaded and reached their start countdowns in-game. The store's lower floors and bonus endings are still unreviewed.
- User picks 2026-11-28 (`extracted/look/reports/step8/sheets/`): deep blue loading screens stay; the menu's brown dirt path and lawn stay.
- The first frame of a Remaster loading screen can be a patchwork of old and new art for about 0.2 s (1 of 4 loads;
  `extracted/look/reports/step8/raw/loading-first-frame-patchwork.jpg`). Not fixed.
- The zoo's Planet X door opens only once levels 4, 5, 6 and 7 are won, and `qa/save.city` has only 5 and 6. Mark them with
  `taz-hd\complete`, reload the hub and approach the door from the front. Doors into ordinary levels were not tested deliberately.
- The walking-shadow fix is in but not measured. Jumping scenes with the test trigger during the boss intro closes the
  game, with the look off too; plain `master` was not tried.
- Looningdale's level ending still shows 0.9 s of black, on plain `master` too (measured 0.87 s there, 0.92 s here).
- One crash on returning from an alt-tab (2026-11-22, 3840x2160, level 11, Proton CachyOS, NVIDIA 620.73), cause unknown and
  not reproduced. A graphics thread aborted on a double free while the main thread destroyed DXVK semaphores, and Wine ended
  the game with exit code 3, past our crash log. About 1.18 GB of address space was free, so it was not the memory limit.
  130 real alt-tabs in that level at that size under a private KWin did not crash. The device never reported lost, so the
  game's reset path did not run. Test builds now log focus, device state and exits the game did not ask for.
- Not tested on the D3D9 build: real Windows, Wine without DXVK, a physical gamepad, an alt-tab on a real monitor, `config.exe`,
  a full `tools/package.sh` run, a world piece first seen after the merge is built, a world buffer rewritten mid-scene.
- At level 0, 3.9% of pixels differ from the D3D8 build by more than 16 levels, on thin edges and foliage. It looks
  the same side by side; the cause is not isolated.
- Zoo art fixed 2026-11-28 (`extracted/look/reports/step8/zoofix/`, data `extracted/look/zoofix/v2`, elephant `extracted/look/zoofix/meshes`):
  cliffs have their own rock colour and soft moss cushions, the elephant is a modelled one (`tools/elephant.py`), the moat bed shows through the water,
  the ice has more grain, and a warm fill keeps Taz's back readable with the sun behind him. In the playable copy (backup `play-backup-2026-11-28-zoo`).
  The zoo buildings were subsequently rebuilt; the safari temple gate, ice palace arch, watchtower post seating and
  aquarium castle colours were verified and installed by 2026-11-29 (see Step 8).
- Returning from Planet X reloads the hub's look, with a pause of about 0.5 s in the zoo.
- The elephant's hide goes on any untextured character's mid-grey parts. An 18-leg walk found only the elephant, but did
  not cover the whole hub.
- One test visit to the city drew no grass, trees or other added scenery (`extracted/look/checks/screens-ab1`), in a session using live
  shader reloads. It did not repeat in about 16 later checks or 25 clean zoo-to-city visits. Cause unknown.
- Requesting screenshots about every 90 ms through level changes crashes the game after 4-5 changes, on the build before the screens too.
- The pause menu's Exit Game prompt draws over the Exit Game row. Not compared with the build before the screens.
- Tazboss2: one Remaster frame showed Taz's helmeted head and claws without his body (2026-11-24, 4 s after entering). Not reproduced in ~80 same-moment
  pairs and three bursts; a probe saw the HD model drawn every frame. Cause unknown.
- Tazboss2: one crash on entry through the test trigger (jump to 0x01000006). The game's set-texture function (0x5737d0) called the callback of a texture
  record whose memory had been freed and reused, from its flat 2D quad drawer (FUN_004dd8f0, used by the map screen and map preview). Not repeated in 21
  entries; the mod's code paths don't touch the game's texture records (read from code, not tested). Likely the known boss-intro test-trigger crash.
- Costume pieces the game attaches to characters (helmets, hats, the skateboard) now take the character paint (2026-11-25): tazboss2 helmet 204,32,34
  against HD 221,33,33 (was 216,56,45). Only Taz's four costumes and the canyon cowboy hat were looked at; other characters' attached pieces were not.
- Boss levels set themselves up on the first frame of play, and their cleanup assumes that ran. Leaving with the QA scene trigger from a rules page
  before pressing Jump therefore crashes: westboss at taz.exe+0x15f785 (null marker arrow), zoo boss after a Continue at taz.exe+0x9abae (stale freed
  camera case at 0x736374). A second entry after such an exit crashes on a freed texture in the 2D quad drawer, probably the same family. Players can't
  reach it: Escape does nothing on rules pages, setup runs within 0.25 s of Jump, and a quicksave from a rules page is refused once play starts.
  Clean: 11 zoo boss F5/F9-then-exit runs over 3 processes, 2 Taz boss 1, 2 city boss, 15 westboss real exits. The QA trigger now waits until the level is in play (`qa/s4.sh scene` presses Jump while it waits); 5 westboss and 6 zoo boss trigger exits from rules pages were clean after it.
  The city boss trigger entry crashes at taz.exe+0x1140a6; enter it the game's way. One d3d9.dll crash during a zoo boss Continue reload (5th visit
  in one process) did not repeat. Notes: `extracted/look/reports/step7/cutscenes/notes.md`.
- A 240-frame full-size screenshot burst crashed in d3d9.dll after 156 frames (`extracted/look/reports/step7/tazhub/burst-crash-taz-hd.log`). Smaller bursts are fine.
- Test-camera shots differ between runs where the game places sprites on screen from its real camera (the safari waterfall's splash, a pink sprite in zoo-b).
- Test runs load any shader files left in `taz-hd\shaders` over the built-in ones. `qa/fast.sh start` now clears them.

## Working rules

- Work is on `master` (`look-test` was merged into it on 2026-11-28). Commit often, in plain English. Don't push, tag or release unless the user asks.
- Test only in `~/Games/taz-agents/<name>` copies. Never launch or change `~/Games/taz-wanted` or
  `~/Games/taz-wanted-prefix`: on Lebus that is the user's own Lutris install, with their save.
- Game-derived files stay in ignored folders (`extracted/`, `qa/`, `re/`). Downloads: CC0 assets into
  `../asset-library/` with licence recorded; d3d8to9 is the only approved outside code.
- After each milestone, save a before/after image and a short note to `extracted/look/reports/`.
- The NVIDIA driver hung and froze the whole desktop on 2026-11-23 with five tracks running, cause unproven. Run at most two test
  games at once, keep Blender off the GPU (`dress.py` without `--camera`, `export.py --cpu`), and keep scatter under `dress.py`'s 8M triangle limit.

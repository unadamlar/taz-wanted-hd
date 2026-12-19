"""Per-level data for the look: what a new level has to supply. Shared code is dress.py, kit.py, export.py."""

# texture (material base name) -> role. First match wins. Unmatched -> "lit".
ZOO_RULES = [
    # gameplay objects keep the game's own look (lit, textured), never dressed or buried
    ("zoohub/textures/tazbook*", "gameplay"), ("zoohub/textures/tazwanted", "gameplay"),
    ("zoohub/textures/tazanted02", "gameplay"), ("zoohub/textures/animalcrate*", "gameplay"),
    ("zoohub/textures/bananacrate*", "gameplay"), ("zoohub/textures/dinghy*", "gameplay"),
    ("zoohub/textures/hitsignexplan", "gameplay"), ("zoohub/textures/zoosign*", "gameplay"),
    ("zoohub/textures/tazcagelock*", "gameplay"), ("zoohub/extras/tazcagelock*", "gameplay"),
    ("resobjs/*", "gameplay"),
    # ground: path strips carry the lawn's jagged fringe painted in their texture
    ("zoohub/textures/zoohubpathaqua", "lit"), ("zoohub/textures/zoohubpathice", "lit"),
    ("zoohub/textures/zoohubpathisaf", "lit"),
    ("zoohub/textures/zoohubbankedge", "ground"),   # the moat's zigzag bank is the same paint as the path strips
    ("zoohub/textures/zoohubpath*", "ground"), ("zoohub/textures/zoopathjoiner", "ground"),
    ("zoohub/textures/hubpath02", "ground"),
    ("zoohub/textures/zoohubgrass*", "lawn"), ("zoohub/textures/hubflowers04", "lawn"),
    ("zoohub/textures/grassjoiner", "lawn"), ("zoohub/textures/grassedge*", "lawn"),
    ("zoohub/textures/tazcagegrass", "lawn"),
    ("zoohub/textures/safrockcream*", "cliff"),
    ("zoohub/textures/safrock[0-9]*", "lit"),       # the lilac mountain keeps its own lilac look
    ("zoohub/textures/zoohubwall2", "lit"),         # cream lamp globes / caps: not brick, not trim
    ("zoohub/textures/zoohubpiller*", "brick"), ("zoohub/textures/zoohubwall*", "brick"),
    ("zoohub/textures/hutbrick*", "brick"), ("zoohub/textures/tower", "brick"),
    ("zoohub/textures/safariwater", "water"), ("zoohub/textures/water", "water"),
    # replaced: cards and props swapped for kit geometry
    ("zoohub/textures/grassy", "hide"),            # drip cards -> kit vines along cliff tops
    ("zoohub/textures/snowbeam07", "fence_rail"),   # rail cards -> kit fences along their top edge
    ("zoohub/textures/metaledges", "fence_post"), ("zoohub/textures/tazcage3", "fence_cap"),
    ("zoohub/textures/tazwood02a", "tree"), ("zoohub/textures/tazfern05*", "tree"),
    ("zoohub/skybox/*", "sky"),                     # kept as a far hill band; its painted sky is cut away
    ("resTex/shadowsub", "hide"),                  # baked blob shadow: real shadows now
]

# Hand-placed / hand-tuned items. Keep this short and count it in the report.
ZOO_HAND = {
    "camera_B": dict(loc=(6.0, -8.0, -15.3), look_at=(4.0, -19.5, -15.8), lens=15.0),
    "taz_offset_B": (13.3, 7.4, 0.0),  # move Taz onto the path in front of camera B
    "elephant_offset_B": (0.0, 0.0, 0.0),
    "camera_C": dict(loc=(2.8, -4.0, -13.8), look_at=(-4.5, -13.5, -17.4), lens=17.0),  # water view
}
# Per-level look settings (one block per level). Sun: compass angle it shines FROM
# (0 = +X, 90 = +Y). Pass 1 followed the baked shadows (280/40); pass 2 puts it on
# camera B's side, upper left, so faces toward the player are lit.
ZOO_LOOK = dict(
    sun=dict(sun_azimuth=45.0, sun_elevation=38.0, sun_strength=5.2, sun_color="#fff0d6"),
    grade=dict(exposure=0.45, look="AgX - Punchy", saturation=1.28, bloom=0.4, fog=0.07, fog_start=30.0, fog_depth=160.0,
               ambient_strength=1.0),
    sky=dict(zenith="#1257e6", horizon="#8fd0ff", horizon_warm="#fff4e2", sky_strength=1.3, cloud_white=1.35,
             ambient="#cdd8ea"),
    cliff=dict(top_min_z=-15.2, dilate=0.35, band=(0.8, 1.7), ledge=0.6, erosion=0.2, top_break=0.22),
)
ZOO_HDRI = "polyhaven/ph-kloofendal_48d_partly_cloudy_puresky/content/kloofendal_48d_partly_cloudy_puresky_4k.hdr"
ZOO_PASS1 = dict(sun=dict(sun_azimuth=280.0, sun_elevation=40.0),
             grade=dict(exposure=0.3, ambient_strength=1.1, fog_start=22.0, fog_depth=120.0), sky={})

# Game paint kept, with a tiling material's relief and grain multiplied in: scenery no rule replaces.
ZOO_DETAIL = [
    ("zoohub/textures/orangerock*", "d_rock"), ("zoohub/textures/orangeextra*", "d_rock"),
    ("zoohub/textures/safrock[0-9]*", "d_rock"), ("zoohub/textures/sharprock*", "d_rock"),
    ("zoohub/textures/safaritemple*", "d_stone"), ("zoohub/extras/aquasandcas*", "d_stone"),
    ("zoohub/textures/aquasandcas*", "d_stone"), ("zoohub/textures/aquaseawall*", "d_stone"),
    ("zoohub/textures/icecubed*", "d_ice"), ("zoohub/textures/igloo*", "d_ice"),
    ("zoohub/textures/sdomestrip*", "d_ice"), ("zoohub/textures/snowxmas*", "d_ice"), ("zoohub/textures/icewalkway", "d_ice"),
    ("zoohub/textures/aquasandjoiner*", "d_stone"), ("zoohub/textures/snowbeam*", "d_stone"), ("zoohub/textures/zoohubwall2", "d_stone"),
    ("zoohub/textures/tower*", "d_stone"), ("zoohub/textures/electricfencewall*", "d_stone"),
]
ZOO_TILES = {
    "d_rock": dict(set="rock061", period=3.0, px=1024, detail=0.75, triplanar=True, rough=0.85),
    "d_stone": dict(set="old_sandstone", period=2.6, px=1024, detail=0.7, triplanar=True, rough=0.8),
    "d_ice": dict(set="boulder_dry", period=4.5, px=1024, detail=0.12, triplanar=True, rough=0.35, normal=0.35),
    "rockmass": dict(set="rock061", period=3.4, px=1024, detail=0.3, triplanar=True, rough=0.9, normal=0.7),  # the zoo's rebuilt cliffs: grain over their own vertex colour
}

# ---- city hub (scene 8): night. The game's colour is blue light baked into vertices over pale textures.
CITY_RULES = [
    ("resobjs/*", "gameplay"), ("cityhub/textures/tazbook*", "gameplay"), ("cityhub/textures/tazcage*", "gameplay"),
    ("cityhub/extras/*", "gameplay"), ("cityhub/textures/tazwanted", "gameplay"), ("cityhub/textures/tazanted02", "gameplay"),
    ("cityhub/textures/bombbit*", "transient"),      # debris caught mid-air in the capture: must not keep grass away
    ("cityhub/textures/citytarmac6", "lit"),         # kerb sides, not road
    ("cityhub/textures/citytarmac*", "road"), ("cityhub/textures/citypave*", "ground"),
    ("cityhub/textures/citybloom*", "lawn"), ("cityhub/textures/lampostcurl", "lamp"),
    ("cityhub/skybox/*", "sky"), ("resTex/shadowsub", "hide"),
]
CITY_HAND = {
    "camera_B": dict(loc=(-9.0, 2.0, -20.6), look_at=(14.0, 8.0, -19.0), lens=16.0),   # across the junction to the museum
    "camera_C": dict(loc=(8.0, -8.0, -21.0), look_at=(-8.0, 12.0, -18.5), lens=16.0),  # along the street
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
CITY_LOOK = dict(
    sun=dict(sun_azimuth=242.0, sun_elevation=35.0, sun_strength=1.45, sun_color="#a9c0ff"),  # from the painted moon's side, raised
    grade=dict(exposure=0.3, look="AgX - Punchy", saturation=1.2, bloom=0.9, fog=0.25, fog_start=40.0, fog_depth=200.0,
               ambient_strength=0.5),
    sky=dict(zenith="#0a1540", horizon="#20366f", horizon_warm="#31407a", sky_strength=1.0, cloud_white=0.3, ambient="#7a8fc8"),
    cliff=dict(),
)
CITY_LAMPS = dict(color="#ffd08a", power=5.5, radius=14.0, drop=0.7, cone=0.8, pool_power=1.0, pool_radius=8.0, pool_height=3.2, pool_cone=-0.2,
                  extra=((-34.5, 4.0, -19.2, 13.0, "#e6f0ff", 3.0),))  # the supermarket's forecourt: white light the warm-pool rule misses
CITY_GLOW = [  # texture pattern, strength, brightness range that glows (None = the whole texture)
    ("cityhub/textures/chubdept01", 0.5, None), ("cityhub/textures/glass01", 0.3, None), ("cityhub/textures/market0*", 0.4, None),
    ("cityhub/textures/chubsamshop01.gif", 0.55, None), ("cityhub/textures/chubsafe0[6-9]", 0.55, None),  # the supermarket: signs, windows, giant cart
    ("cityhub/textures/deptlight*", 0.55, (0.55, 0.8)),   # big flat shop doors: a full glow reads as a white wall
    ("cityhub/textures/wineon*", 0.5, (0.4, 0.75)),       # glass doors, caught by the neon rule below: at its strength they were white arches
    ("cityhub/textures/showlights", 1.5, (0.7, 0.95)),    # a canopy's ceiling of bulbs: the bulbs glow, the panel between them only faintly
    ("cityhub/textures/*neon*", 2.2, None), ("cityhub/textures/*light*", 2.4, (0.45, 0.7)), ("cityhub/textures/*bulb*", 2.6, (0.4, 0.65)),
    ("cityhub/textures/winstar*", 0.45, (0.3, 0.6)),  # a whole yellow door: more burns it to cream
    ("cityhub/textures/*window*", 0.9, (0.45, 0.75)),
    ("cityhub/textures/chblock*", 2.4, (-0.25, 0.6)), ("cityhub/textures/signtaxi*", 1.2, (0.5, 0.75)), ("cityhub/textures/*tv*.gif", 1.1, None),
    ("cityhub/textures/gladiatoons.gif", 1.1, None), ("cityhub/textures/marvinwash.gif", 1.1, None),
    ("cityhub_Intro/crispbutton02", 0.65, None),   # the cyan energy bolt in the city intro
]
# The buildings' painted walls keep their paint and get a plaster grain: up close they were flat colour.
CITY_DETAIL = [(f"cityhub/textures/{p}", "d_wall") for p in (
    "chubdept0[2-4]", "chubflannel*", "chubglad0[68]", "chubglad1[23]", "chubgreen0[1-5]", "chubice0[1-46]", "chubred", "chubtunnel*", "chubyellow*",
    "chubsafe0[2-5]", "chubmus02", "ctblue01", "entryblue", "greyconcrete", "wall", "wall[2-9]", "pillar[12]", "marbwall*", "lorryarch")]

# ---- Planet X, where the doors between hubs lead: one small model far below all four hubs' levels. Exported where it sits
# in the Taz hub; look.c shifts the additions to the hub it is entered from.
PLANET_RULES = [
    ("resTex/shadowsub", "hide"), ("tazhub/textures/spacestation", "dome"), ("tazhub/textures/safarigrill01", "dome"),
    ("tazhub/textures/planetxgrass", "ground"),
    ("tazhub/extras/*hubxdoor", "gameplay"), ("tazhub/extras/metaledges", "gameplay"), ("tazhub/extras/tazcage?*", "gameplay"),
    ("tazhub/extras/safwarmwood*", "gameplay"), ("tazhub/textures/safwarmwood", "gameplay"), ("tazhub/extras/snowbeam*", "gameplay"),
    ("tazhub/extras/spookystake05", "gameplay"), ("tazhub/textures/planetflag", "gameplay"), ("tazhub/textures/chrome", "gameplay"),
]
PLANET_DETAIL = [("tazhub/textures/planetx?", "d_rock"), ("tazhub/textures/planetx", "d_rock"), ("tazhub/extras/aquasandcas2", "d_metal"), ("tazhub/extras/tazcage", "d_metal")]
PLANET_TILES = {
    "d_rock": dict(set="rock061", period=2.4, px=1024, detail=0.6, triplanar=True, rough=0.8, normal=0.9),
    "d_metal": dict(set="asphalt", period=1.2, px=1024, detail=0.1, triplanar=True, rough=0.32, normal=0.2),
    "red_ground": dict(set="rock061", period=1.8, px=2048, sat=1.0, val=1.0, tint=(1.9, 0.2, 0.14), rough=0.86),
}
PLANET_HAND = {
    "camera_B": dict(loc=(19.5, -3.0, -703.2), look_at=(16.5, 1.4, -705.0), lens=16.0),
    "camera_C": dict(loc=(13.0, 6.0, -703.5), look_at=(17.0, 1.0, -705.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
PLANET_LOOK = dict(
    sun=dict(sun_azimuth=215.0, sun_elevation=48.0, sun_strength=2.26, sun_color="#fff1e0"),
    grade=dict(exposure=0.454, look="AgX - Punchy", saturation=1.3, bloom=0.5, fog=0.01, fog_start=400.0, fog_depth=400.0, ambient_strength=1.0),
    sky=dict(zenith="#070a24", horizon="#141a48", horizon_warm="#1c2258", sky_strength=1.0, cloud_white=0.2, ambient="#a29fb0"), cliff=dict(),
)

# Where the game paints its planets on the three space panels (1024 px): centre, radius, atmosphere. Read by space.py.
_BLUE = (0.07, 0.32, 1.0)
PLANET_SPACE = {
    "space01": [dict(c=(666, 458), r=141, atm=_BLUE, reach=1.34, paint=1.42), dict(c=(778, 573), r=55, atm=_BLUE, reach=1.3, paint=1.26, freq=5),
                dict(c=(444, 253), r=31, atm=_BLUE, reach=1.45, paint=1.42, freq=6)],
    "space02": [dict(c=(221, 228), r=70, atm=(1, 0.08, 0.05), reach=1.22, paint=1.2), dict(c=(131, 306), r=26, paint=1.16, freq=7),
                dict(c=(311, 203), r=9, atm=(0.05, 0.25, 1), reach=1.6, paint=1.5), dict(c=(608, 653), r=52, atm=(0.2, 1, 0.05), reach=1.32, paint=1.3),
                dict(c=(682, 573), r=21, atm=(0.05, 0.5, 0.05), reach=1.3, paint=1.2)],
    "space03": [dict(c=(577, 356), r=143, atm=_BLUE, reach=1.42, paint=1.42, gloss=0.3), dict(c=(790, 507), r=44, paint=1.12, freq=6)],
}

# ---- Taz hub (scene 18): floating islands. Its pak also holds Planet X's model, whose textures no rule here may name.
TAZHUB_RULES = [
    ("resobjs/*", "gameplay"), ("tazhub/extras/*", "gameplay"), ("tazhub/textures/tazbook*", "gameplay"),
    ("tazhub/textures/danger*", "gameplay"), ("tazhub/textures/exp_*", "gameplay"), ("tazhub/textures/dynamite*", "gameplay"),
    ("tazhub/textures/fuse", "gameplay"), ("tazhub/textures/plunger*", "gameplay"), ("tazhub/textures/blade_door_switch", "gameplay"),
    ("tazhub/textures/tazplacard*", "gameplay"), ("tazhub/textures/logwantednew", "gameplay"), ("tazhub/textures/tlandshot*", "gameplay"),
    ("tazhub/textures/samhq*", "gameplay"), ("tazhub/textures/samhideout0[45]", "gameplay"), ("tazhub/textures/crateside01", "gameplay"),
    ("tazhub/textures/tazfern0[89]*", "ground"), ("tazhub/textures/tazfern1[23]", "ground"), ("tazhub/textures/tazsoil01", "ground"),
    ("tazhub/textures/path05", "ground"),
    ("tazhub/textures/tazflowers*", "painted_lawn"), ("tazhub/textures/tazfern1[01]", "rock_lawn"),  # flowers and rocks painted on grass stay
    ("tazhub/textures/tazfern0[1-7]*", "lawn"), ("tazhub/textures/tazfern14", "lawn"), ("tazhub/textures/grass_new*", "lawn"),
    ("tazhub/textures/safariwater", "water"), ("tazhub/skybox/*", "sky"), ("resTex/shadowsub", "hide"),
]
TAZHUB_DETAIL = [
    ("tazhub/textures/tazwall*", "d_cliff"), ("tazhub/textures/tazunder*", "d_cliff"), ("tazhub/textures/tazvolc[0-9]*", "d_cliff"),
    ("tazhub/textures/rock_big*", "d_cliff"), ("tazhub/textures/tazwood*", "d_bark"), ("tazhub/textures/loggin*", "d_bark"),
    ("tazhub/textures/tazmill*", "d_stone"), ("tazhub/textures/taznest01", "d_bark"),
]
TAZHUB_TILES = {
    "d_cliff": dict(set="boulder_dry", period=5.5, px=1024, detail=0.34, triplanar=True, rough=0.85, normal=1.7),  # broad painted-rock planes
    "d_stone": dict(set="old_sandstone", period=2.6, px=1024, detail=0.45, triplanar=True, rough=0.8),
    "d_bark": dict(set="bark", period=1.6, px=1024, detail=0.45, triplanar=True, rough=0.75, normal=0.7),
}
TAZHUB_HAND = {
    "camera_B": dict(loc=(-35.0, -30.0, 16.0), look_at=(-5.0, -8.0, 14.0), lens=16.0),
    "camera_C": dict(loc=(60.0, -20.0, 26.0), look_at=(25.0, 15.0, 18.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
TAZHUB_LOOK = dict(
    sun=dict(sun_azimuth=40.0, sun_elevation=42.0, sun_strength=4.6, sun_color="#fff0d6"),
    grade=dict(exposure=0.45, look="AgX - Punchy", saturation=1.28, bloom=0.4, fog=0.05, fog_start=60.0, fog_depth=300.0, ambient_strength=1.0),
    sky=dict(zenith="#0a33d0", horizon="#59b8ff", horizon_warm="#c9ecff", sky_strength=1.0, cloud_white=1.0, ambient="#c8d8f0"),
    cliff=dict(),
)

# ---- ice dome (scene 4): a Christmas shop frozen inside a dome. Its snow is painted white with blue zigzag edges.
ICE_RULES = [
    ("resobjs/*", "gameplay"), ("icedome/extras/*", "gameplay"), ("icedome/textures/tazbook*", "gameplay"),
    ("icedome/textures/tazwanted", "gameplay"), ("icedome/textures/tazanted02", "gameplay"), ("icedome/textures/icetreetaz*", "gameplay"),
    ("icedome/textures/sign*", "gameplay"), ("icedome/textures/xmaspressie*", "gameplay"), ("icedome/textures/cheesemouse*", "gameplay"),
    ("icedome/textures/snowboard*", "gameplay"), ("icedome/textures/electricfencesign", "gameplay"),
    ("icedome/skybox/*", "sky"), ("resTex/shadowsub", "hide"),
    ("icedome/textures/snowturf*", "snow"), ("icedome/textures/snowpud*", "snow"), ("icedome/textures/snowtile", "snow"),
    ("icedome/textures/snowdecal*", "snow"), ("icedome/textures/snowfoot*", "snow"),
]
ICE_DETAIL = [
    ("icedome/textures/icecubed*", "d_ice"), ("icedome/textures/igloo*", "d_ice"), ("icedome/textures/sdomestrip*", "d_ice"),
    ("icedome/textures/snowxmas*", "d_ice"), ("icedome/textures/bluetree*", "d_ice"), ("icedome/textures/purptree*", "d_ice"),
    ("icedome/textures/snowtree", "d_ice"), ("icedome/textures/frozentreats*", "d_ice"), ("icedome/textures/snowplant*", "d_ice"),
    ("icedome/textures/snowbeam*", "d_stone"), ("icedome/textures/palmbark", "d_stone"), ("icedome/textures/trunk*", "d_stone"),
]
ICE_TILES = dict(
    snowfield=dict(made="snow", period=3.2, px=1024, triplanar=True, rough=0.55, normal=0.8),
    d_ice=ZOO_TILES["d_ice"], d_stone=ZOO_TILES["d_stone"],
)
ICE_HAND = {
    "camera_B": dict(loc=(0.0, -20.0, -4.0), look_at=(0.0, 0.0, -8.0), lens=16.0),
    "camera_C": dict(loc=(20.0, 0.0, -4.0), look_at=(0.0, 0.0, -8.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
ICE_LOOK = dict(
    sun=dict(sun_azimuth=62.0, sun_elevation=52.0, sun_strength=3.5, sun_color="#fff4e6"),
    grade=dict(exposure=0.2, look="AgX - Punchy", saturation=1.3, bloom=0.3, fog=0.05, fog_start=70.0, fog_depth=320.0, ambient_strength=1.05),
    sky=dict(zenith="#3f8fe8", horizon="#cfeaff", horizon_warm="#f2f8ff", sky_strength=1.2, cloud_white=1.2, ambient="#c7dfff"), cliff=dict(),
)

# ---- safari (scene 5): jungle islands in a river, a hot bright day. Same grass, dirt and water as the zoo hub.
SAFARI_RULES = [
    ("resobjs/*", "gameplay"), ("safari/extras/*", "gameplay"), ("safari/textures/tazbook*", "gameplay"), ("safari/textures/tazwanted", "gameplay"),
    ("safari/textures/tazanted02", "gameplay"), ("safari/textures/*crate*", "gameplay"), ("safari/textures/sign*", "gameplay"),
    ("safari/textures/safsign*", "gameplay"), ("safari/textures/samdoor*", "gameplay"), ("safari/textures/samgates*", "gameplay"),
    ("safari/textures/trunkwanted", "gameplay"), ("safari/textures/monkeytyre", "gameplay"), ("safari/textures/safhelipad", "gameplay"),
    ("safari/skybox/*", "sky"), ("resTex/shadowsub", "hide"), ("safari/textures/safariwater", "water"),
    ("safari/textures/pestsaf01", "lawn"), ("safari/textures/pestsaf02", "lawn"), ("safari/textures/tazfern02", "lawn"), ("safari/textures/tazfern06", "lawn"),
    ("safari/textures/tazwood02a", "tree"), ("safari/textures/tazfern05*", "tree"), ("safari/textures/safarifruitree9", "palm"),
    ("safari/textures/safarifruitree1[01]", "palm"), ("safari/textures/safarifringe", "drip"), ("safari/textures/safarifringe02", "drip"), ("safari/textures/vine*", "vine"), ("safari/textures/purpvine*", "vine"), ("safari/textures/safaribannervines*", "vine"),  # green only: 03 and 04 are purple and blue roofs
    ("safari/textures/pestsaf03", "ground"), ("safari/textures/pestsaf06", "ground"), ("safari/textures/pestsaf07", "ground"),
    ("safari/textures/grassedge*", "ground"), ("safari/textures/grassjoiner*", "ground"),
]
SAFARI_DETAIL = [
    ("safari/textures/safrock*", "d_rock"), ("safari/textures/sharprock*", "d_rock"), ("safari/textures/cagewall", "d_rock"),
    ("safari/textures/safaritemple*", "d_stone"), ("safari/textures/safwall*", "d_stone"), ("safari/textures/bunker*", "d_stone"),
    ("safari/textures/electricfencewall*", "d_stone"), ("safari/textures/guardtower*", "d_stone"), ("safari/textures/bridgepiller", "d_stone"),
    ("safari/textures/trunk*", "d_bark"), ("safari/textures/safwarmwood*", "d_bark"), ("safari/textures/tazwood*", "d_bark"),
    ("safari/textures/treeinternal", "d_bark"), ("safari/textures/palmbark", "d_bark"), ("safari/textures/hutwood", "d_bark"),
    ("safari/textures/pestsaf0[45]", "d_turf"),  # the purple and blue plateaus: flat paint, grown over through paint_lawns
]
SAFARI_TILES = dict(d_rock=dict(ZOO_TILES["d_rock"], detail=0.38), d_stone=dict(ZOO_TILES["d_stone"], detail=0.45),
                    d_bark=dict(set="bark", period=1.6, px=1024, detail=0.6, triplanar=True, rough=0.8),
                    d_turf=dict(made="turf", period=2.4, px=1024, detail=0.5, rough=0.92, normal=0.8))
SAFARI_HAND = {
    "camera_B": dict(loc=(0.0, -20.0, 2.0), look_at=(0.0, 0.0, -2.0), lens=16.0),
    "camera_C": dict(loc=(20.0, 0.0, 2.0), look_at=(0.0, 0.0, -2.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
SAFARI_LOOK = dict(
    sun=dict(sun_azimuth=130.0, sun_elevation=48.0, sun_strength=5.2, sun_color="#ffedcf"),
    grade=dict(exposure=0.45, look="AgX - Punchy", saturation=1.28, bloom=0.4, fog=0.06, fog_start=50.0, fog_depth=240.0, ambient_strength=1.0),
    sky=dict(zenith="#1257e6", horizon="#8fd0ff", horizon_warm="#fff4e2", sky_strength=1.3, cloud_white=1.35, ambient="#cdd8ea"), cliff=dict(),
)

# ---- aquarium (scene 6): a beach and water park on islands in the sea, entered down a long slide.
AQUA_HUB = (-96.0, -79.0, 116.0, 127.0)
AQUA_RULES = [
    ("resobjs/*", "gameplay"), ("aqua/extras/*", "gameplay"), ("aqua/textures/tazbook*", "gameplay"), ("aqua/textures/tazwanted", "gameplay"),
    ("aqua/textures/tazanted02", "gameplay"), ("aqua/textures/*crate*", "gameplay"), ("aqua/textures/treasurechest*", "gameplay"),
    ("aqua/textures/stopbarrier*", "gameplay"), ("aqua/textures/pyratesign", "gameplay"), ("aqua/textures/aquaarrow*", "gameplay"),
    ("aqua/textures/aquaslidesign", "gameplay"), ("aqua/textures/sign*", "gameplay"), ("aqua/textures/target*", "gameplay"),
    ("aqua/skybox/*", "sky"), ("resTex/shadowsub", "hide"), ("aqua/textures/safariwater", "water"),
]
AQUA_DETAIL = [
    ("aqua/textures/pestisand*", "d_sand"), ("aqua/textures/aquasandjoiner*", "d_sand"),
    ("aqua/textures/orangerock*", "d_rock"), ("aqua/textures/orangeyelle*", "d_rock"), ("aqua/textures/orangeextra*", "d_rock"),
    ("aqua/textures/orangesandbase*", "d_rock"), ("aqua/textures/aquasandcas*", "d_stone"), ("aqua/textures/aquaseawall*", "d_stone"),
    ("aqua/textures/lighthouse*", "d_stone"), ("aqua/textures/lifehut*", "d_stone"), ("aqua/textures/marbtiles*", "d_stone"),
    ("aqua/textures/pyrateship*", "d_bark"), ("aqua/textures/aquaplanks", "d_bark"), ("aqua/textures/aquadecking*", "d_bark"),
    ("aqua/textures/beachhut*", "d_bark"), ("aqua/textures/palmbark", "d_bark"), ("aqua/textures/woodblock*", "d_bark"),
    ("aqua/textures/slide*", "d_gloss"), ("aqua/textures/wastepipes*", "d_gloss"), ("aqua/textures/aquapoles*", "d_gloss"),
    ("aqua/textures/washcase*", "d_gloss"), ("aqua/textures/sinkedge", "d_gloss"),
]
AQUA_TILES = dict(d_rock=SAFARI_TILES["d_rock"], d_stone=SAFARI_TILES["d_stone"], d_bark=SAFARI_TILES["d_bark"],
                  d_sand=dict(made="sand", period=2.4, px=1024, detail=0.8, triplanar=True, rough=0.9, normal=0.7),
                  d_gloss=dict(made="smooth", period=4.0, px=64, detail=0.01, rough=0.16, normal=0.0))
AQUA_HAND = {
    "camera_B": dict(loc=(20.0, -20.0, -8.0), look_at=(30.0, 20.0, -14.0), lens=16.0),
    "camera_C": dict(loc=(60.0, 20.0, -8.0), look_at=(30.0, 20.0, -14.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
AQUA_LOOK = dict(
    sun=dict(sun_azimuth=150.0, sun_elevation=55.0, sun_strength=5.0, sun_color="#fff2dc"),
    grade=dict(exposure=0.42, look="AgX - Punchy", saturation=1.28, bloom=0.4, fog=0.05, fog_start=70.0, fog_depth=340.0, ambient_strength=1.0),
    sky=dict(zenith="#1257e6", horizon="#8fd0ff", horizon_warm="#fff4e2", sky_strength=1.3, cloud_white=1.35, ambient="#dedad7"), cliff=dict(),
)

# ---- zoo boss (scene 7): elephant football on a clay pitch inside the zoo's walls, at sunset. Zoo hub brick, grass and trees.
ZOOBOSS_RULES = [
    ("resobjs/*", "gameplay"), ("zooboss/extras/*", "gameplay"), ("zooboss/textures/tazbook*", "gameplay"), ("zooboss/textures/tazwanted", "gameplay"),
    ("zooboss/textures/tazanted02", "gameplay"), ("zooboss/textures/zepp*", "gameplay"), ("zooboss/textures/sheild*", "gameplay"),
    ("zooboss/textures/truck*", "gameplay"), ("zooboss/textures/van*", "gameplay"), ("zooboss/textures/postbox*", "gameplay"),
    ("zooboss/textures/sign*", "gameplay"), ("zooboss/textures/safwheel*", "gameplay"),
    ("zooboss/skybox/*", "sky"), ("resTex/shadowsub", "hide"), ("zooboss/textures/safariwater", "water"),
    ("zooboss/textures/zoohubgrass*", "lawn"), ("zooboss/textures/hubflowers*", "lawn"), ("zooboss/textures/zoo_road", "lawn"),
    ("zooboss/textures/zoo_road05", "lawn"), ("zooboss/textures/zoo_road06", "lawn"),
    ("zooboss/textures/zoohubpath*", "ground"), ("zooboss/textures/zoohubbankedge", "ground"),
    ("zooboss/textures/tazwood02a", "tree"), ("zooboss/textures/tazfern05*", "tree"),
    ("zooboss/textures/zoohubwall2", "lit"), ("zooboss/textures/zoohubpiller*", "brick"), ("zooboss/textures/zoohubwall*", "brick"),
    ("zooboss/textures/tower", "brick"), ("zooboss/textures/tower0*", "brick"),
]
ZOOBOSS_DETAIL = [
    ("zooboss/textures/soccer_*", "d_sand"), ("zooboss/textures/zoo_citblock*", "d_stone"), ("zooboss/textures/safrock*", "d_rock"),
    ("zooboss/textures/sharprock*", "d_rock"), ("zooboss/textures/farm_plot*", "d_bark"), ("zooboss/textures/jhuthatch*", "d_bark"),  # plain white jhut also paints the intro's light beam
]
ZOOBOSS_TILES = dict(d_sand=dict(AQUA_TILES["d_sand"], period=1.5, detail=0.35, normal=0.3), d_stone=SAFARI_TILES["d_stone"], d_rock=SAFARI_TILES["d_rock"], d_bark=SAFARI_TILES["d_bark"])
ZOOBOSS_HAND = {
    "camera_B": dict(loc=(0.0, -9.0, 3.0), look_at=(0.0, 8.0, 0.5), lens=16.0),
    "camera_C": dict(loc=(14.0, 0.0, 3.0), look_at=(0.0, 0.0, 0.5), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
ZOOBOSS_LOOK = dict(
    sun=dict(sun_azimuth=230.0, sun_elevation=30.0, sun_strength=4.6, sun_color="#ffd2a0"),
    grade=dict(exposure=0.4, look="AgX - Punchy", saturation=1.25, bloom=0.45, fog=0.05, fog_start=60.0, fog_depth=320.0, ambient_strength=0.9),
    sky=dict(zenith="#c2301a", horizon="#ffb060", horizon_warm="#ffd890", sky_strength=1.0, cloud_white=1.0, ambient="#e0c0b4"), cliff=dict(),
)
# ---- the frontend (scene 1): the diorama behind the menus. Its flat poster colours are the point, so they are held.
FRONT_RULES = [
    ("resTex/shadowsub", "hide"), ("resobjs/*", "gameplay"), ("frontend/skybox/*", "sky"),
    ("frontend/textures/safariwater", "water"), ("frontend/textures/tazfern0[1289]*", "ground"), ("frontend/textures/path*", "ground"),
]
FRONT_HAND = {
    "camera_B": dict(loc=(-5.5, -7.2, -1.3), look_at=(4.0, 8.0, 0.0), lens=16.0),
    "camera_C": dict(loc=(20.0, 2.0, 2.0), look_at=(10.0, 16.0, 0.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
FRONT_LOOK = dict(
    sun=dict(sun_azimuth=75.0, sun_elevation=42.0, sun_strength=2.25, sun_color="#fff0d6"),  # from the painted sun's side
    grade=dict(exposure=-0.134, look="AgX - Punchy", saturation=1.05, bloom=0.2, fog=0.01, fog_start=200.0, fog_depth=400.0, ambient_strength=1.0),
    sky=dict(zenith="#1257e6", horizon="#8fd0ff", horizon_warm="#fff4e2", sky_strength=1.3, cloud_white=1.0, ambient="#cdd8ea"), cliff=dict(),
)

# ---- department store (scene 9): a shop at night. Like the city, its colour is blue light baked over pale paint.
DEPT_RULES = [
    ("resobjs/*", "gameplay"), ("deptstr/extras/*", "gameplay"), ("deptstr/textures/tazbook*", "gameplay"), ("deptstr/textures/tazcage*", "gameplay"),
    ("deptstr/textures/tazwanted", "gameplay"), ("deptstr/textures/tazanted02", "gameplay"), ("deptstr/textures/bombbit*", "transient"),
    ("resTex/shadowsub", "hide"),
]
DEPT_HAND = {
    "camera_B": dict(loc=(20.0, 0.0, -10.0), look_at=(40.0, 10.0, -12.0), lens=16.0),
    "camera_C": dict(loc=(60.0, 0.0, -10.0), look_at=(40.0, 10.0, -12.0), lens=16.0),
    "taz_offset_B": (0.0, 0.0, 0.0), "elephant_offset_B": (0.0, 0.0, 0.0),
}
DEPT_LOOK = dict(
    sun=dict(sun_azimuth=242.0, sun_elevation=52.0, sun_strength=1.1, sun_color="#a9c0ff"),
    grade=dict(exposure=0.3, look="AgX - Punchy", saturation=1.2, bloom=0.4, fog=0.1, fog_start=80.0, fog_depth=300.0, ambient_strength=1.0),
    sky=CITY_LOOK["sky"], cliff=dict(),
)
DEPT_GLOW = [(f"deptstr/textures/{p}", g, r) for p, g, r in (
    ("*neon*", 2.0, None), ("winstar*", 1.6, (0.3, 0.6)), ("deptlight*", 0.45, (0.55, 0.8)), ("light.frame*", 2.2, (0.45, 0.7)), ("lightstrip", 1.6, (0.45, 0.7)),
    ("road_barrier_light*", 2.2, (0.4, 0.65)), ("racecarheadlight", 1.8, None), ("shoptvflash*", 0.9, None), ("tvsnow*", 0.8, None), ("tv0*", 0.8, None),
    ("littletv*", 0.8, None), ("blackholemonitors*", 0.8, None), ("scoreboardanim*", 1.3, None), ("glass01", 0.18, None))]  # the glass keeps its teal under the blue
# Paint kept, with a fine relief: glazed floor tile, painted plaster on the walls and fittings.
DEPT_DETAIL = [(f"deptstr/textures/{p}", m) for p, m in (
    ("ceramictile*", "d_tile"), ("shopblackfloor*", "d_tile"), ("citypave*", "d_tile"), ("leading*", "d_wall"), ("walljoiner*", "d_wall"), ("toywall*", "d_wall"),
    ("barsblue*", "d_wall"), ("shopbowl*", "d_wall"), ("shopbed*", "d_wall"), ("shopdanger*", "d_wall"), ("racetrak*", "d_wall"), ("sportsnfl*", "d_wall"),
    ("pestmart*", "d_wall"), ("toybricks", "d_wall"), ("toycastle*", "d_wall"), ("shopdough*", "d_wall"))]
DEPT_TILES = {
    "d_tile": dict(set="paving", period=2.2, px=1024, detail=0.14, triplanar=True, rough=0.34, normal=0.22),
    "d_wall": dict(set="old_sandstone", period=2.6, px=1024, detail=0.22, triplanar=True, rough=0.72, normal=0.4),
}


def room_lamps(rooms, height, radius, color, power):
    """Indoor light: rows of ceiling lamps over each room (game x0, z0, x1, z1, floor y, columns, rows), as `extra` lamps.
    Lamps ignore floors, and a grid cell keeps its four nearest, so don't stack rooms' lamps over each other."""
    out = []
    for x0, z0, x1, z1, floor, nx, nz in rooms:
        for i in range(nx):
            for k in range(nz):
                out.append(((x0 + (x1 - x0) * (i + 0.5) / nx) / 250, (z0 + (z1 - z0) * (k + 0.5) / nz) / 250, (floor + height) / 250, radius, color, power))
    return tuple(out)


DEPT_ROOMS = (
    (-11800, -5200, 1000, 6200, -2800, 4, 4), (-10500, 4200, 1000, 6400, -300, 3, 1),  # main hall and its balcony
    (-1000, -6000, 10000, 8000, -800, 3, 4),    # the upper floor: start, toys
    (12500, -3500, 19500, 7000, -1300, 2, 3),   # round room
    (20000, 500, 40000, 4500, -1300, 5, 1),     # long gallery
    (-22000, -6000, -14000, 7000, -2800, 2, 3), # sports arena
    (-12000, 6600, 1500, 12500, -2800, 3, 1),   # back of the hall
    (2000, -8600, 11000, -6800, -1800, 3, 1), (12500, -6200, 17500, -4600, -1800, 2, 1),  # service street
)
DEPT_LAMPS = dict(color="#ffd9a8", power=0.0, radius=13.0, drop=0.7, cone=0.8, pool_power=0.0, pool_radius=8.0, pool_height=3.2, pool_cone=-0.2,
                  extra=room_lamps(DEPT_ROOMS, 1700, 13.0, "#91bcff", 2.5))  # blue light: the store's mood in the game

# ---- museum (scene 10): the same night treatment and indoor recipe as the store, on three floors (100, 1900, 5000).
MUSE_RULES = [
    ("resobjs/*", "gameplay"), ("museum/extras/*", "gameplay"), ("museum/textures/tazbook*", "gameplay"), ("museum/textures/tazcage*", "gameplay"),
    ("museum/textures/tazwanted", "gameplay"), ("museum/textures/tazanted02", "gameplay"), ("museum/textures/bombbit*", "transient"), ("resTex/shadowsub", "hide"),
]
MUSE_GLOW = [(f"museum/textures/{p}", g, r) for p, g, r in (
    ("tvmuseum*", 0.8, None), ("tvsnow*", 0.8, None), ("tv", 0.8, None), ("compmont*", 0.7, None), ("light.frame*", 2.2, (0.45, 0.7)), ("lightbulbflashing*", 1.2, (0.5, 0.8)),
    ("uplights", 1.2, (0.45, 0.7)), ("labtanklight", 1.8, None), ("lightstrip", 1.6, (0.45, 0.7)), ("window*", 0.5, (0.5, 0.8)),
    ("removal_truck_lights", 1.8, None))]
MUSE_DETAIL = [(f"museum/textures/{p}", m) for p, m in (
    ("marbtiles*", "d_tile"), ("modfloor*", "d_tile"), ("woodfloor*", "d_tile"), ("ancientfloor*", "d_tile"), ("industfloor*", "d_tile"), ("haringfloor*", "d_tile"),
    ("floorsteel*", "d_tile"), ("*carpet*", "d_wall"), ("marbwall*", "d_wall"), ("lightbluewall*", "d_wall"), ("yellowwall*", "d_wall"), ("modwall*", "d_wall"),
    ("wall*", "d_wall"), ("pillar*", "d_wall"), ("fineartmarb*", "d_wall"), ("industwalls*", "d_wall"), ("industmarb*", "d_wall"), ("libarywall*", "d_wall"),
    ("tornwallpaper*", "d_wall"), ("newmoneywall*", "d_wall"), ("roofpanels*", "d_wall"))]
MUSE_ROOMS = (
    (-15000, -8000, -11500, 1000, 100, 1, 3), (-11500, -8000, -3000, -5000, 100, 3, 1), (-10500, -2000, -6500, 1500, 100, 1, 1),  # west ring, octagon
    (-13500, -4700, -9500, -2000, 100, 1, 1), (-7000, 1500, -5000, 4500, 100, 1, 1), (-5000, 5000, -3000, 9000, 100, 1, 1), (-4000, -9000, -1000, -5000, 100, 1, 1),
    (1000, -13000, 5000, -2500, 1900, 1, 3), (-2000, 1000, 4000, 5000, 1900, 2, 1), (5000, -3500, 8000, -500, 1900, 1, 1), (6000, 2000, 9500, 6000, 1900, 1, 1),  # middle floor
    (12500, -6000, 16500, 7000, 1900, 1, 3), (5000, -11000, 9500, -8000, 1900, 1, 1), (5000, 6500, 8000, 10000, 1900, 1, 1),
    (-6000, 0, -500, 4000, 5000, 2, 1), (-1000, 2000, 2500, 5000, 5000, 1, 1), (3000, 0, 5500, 6000, 5000, 1, 2), (6000, 2000, 9500, 6000, 5000, 1, 1),  # top floor
    (2000, 8000, 7000, 16000, 5000, 1, 2), (12500, -3000, 16500, 8000, 5000, 1, 3), (1000, -8000, 5000, -3000, 5000, 1, 1), (5000, -7500, 16000, -5000, 5000, 2, 1),
)
# The game's coloured light, as lamps (game x, y, z, radius): red around the centre display, warm spots on the giant boots, orange in the art room.
MUSE_MOOD = tuple((x / 250, z / 250, y / 250, r / 250, c, p) for x, y, z, r, c, p in (
    (3000, 2500, -8200, 3800, "#ff677d", 1.7), (3270, 3300, -6000, 2600, "#ffe3a3", 3.0),
    (4900, 5900, 2000, 3200, "#ffa95a", 2.4), (4900, 5900, 4800, 3200, "#ffa95a", 2.4)))
MUSE_LAMPS = dict(DEPT_LAMPS, extra=room_lamps(MUSE_ROOMS, 1400, 13.0, "#ffd9a8", 1.8) + MUSE_MOOD)
MUSE_HAND = dict(DEPT_HAND, camera_B=dict(loc=(12.0, -40.0, 11.0), look_at=(12.0, -20.0, 8.0), lens=16.0), camera_C=dict(loc=(-40.0, -20.0, 3.0), look_at=(-30.0, -5.0, 1.0), lens=16.0))

# ---- construction site (scene 11): outdoors at night, the city hub's moon and lamps on a tower of steel floors.
CONS_RULES = [
    ("resobjs/*", "gameplay"), ("contruct/extras/*", "gameplay"), ("contruct/textures/tazbook*", "gameplay"), ("contruct/textures/tazcage*", "gameplay"),
    ("contruct/textures/tazwanted", "gameplay"), ("contruct/textures/tazanted02", "gameplay"), ("contruct/textures/bombbit*", "transient"),
    ("contruct/textures/postlamp", "lamp"), ("resTex/shadowsub", "hide"),
]
CONS_GLOW = [(f"contruct/textures/{p}", g, r) for p, g, r in (
    ("signgreen*", 1.6, None), ("signred*", 1.6, None), ("contubesigns*", 1.4, (0.3, 0.6)), ("contowersign", 1.2, (0.4, 0.7)), ("conexitsign*", 1.2, (0.4, 0.7)), ("esign_*", 1.2, (0.4, 0.7)),
    ("trafficlight*", 1.8, (0.4, 0.7)), ("beacon_lamp", 2.2, (0.4, 0.7)), ("latern_light", 2.2, (0.4, 0.7)), ("cblight", 2.0, (0.4, 0.7)), ("digger_lamp", 1.8, (0.4, 0.7)), ("window01", 0.9, (0.45, 0.75)))]
CONS_DETAIL = [(f"contruct/textures/{p}", m) for p, m in (
    ("ground*", "d_conc"), ("concrete*", "d_conc"), ("greyconcrete*", "d_conc"), ("woodplanks*", "d_wall"), ("workhutwall*", "d_wall"),
    ("gurder*", "d_steel"), ("c_metal*", "d_steel"), ("digger_metal*", "d_steel"), ("oilbarrel*", "d_steel"), ("const_barrel*", "d_steel"), ("skip*", "d_steel"), ("ironrods*", "d_steel"))]
CONS_TILES = {
    "d_conc": dict(set="paving", period=3.0, px=1024, detail=0.35, triplanar=True, rough=0.85, normal=0.6),
    "d_wall": DEPT_TILES["d_wall"],
    "d_steel": dict(set="asphalt", period=1.2, px=1024, detail=0.12, triplanar=True, rough=0.4, normal=0.25),
}
CONS_LOOK = dict(CITY_LOOK, sun=dict(CITY_LOOK["sun"], sun_strength=1.82, sun_color="#7ea2ff"),  # bluer moonlight: it still reads as night
                 grade=dict(CITY_LOOK["grade"], ambient_strength=0.52), sky=dict(CITY_LOOK["sky"], ambient="#c8d4fa"))  # near-neutral fill: the night blue comes from the kept baked tint, so yellow paint stays yellow
CONS_HAND = dict(DEPT_HAND, camera_B=dict(loc=(0.0, -40.0, -46.0), look_at=(0.0, 0.0, -40.0), lens=16.0), camera_C=dict(loc=(-30.0, 20.0, 14.0), look_at=(0.0, 10.0, 12.0), lens=16.0))

# ---- city boss (scene 12): a lit TV arena. Its colour is painted into the vertices, so it is kept (no unbake) and held through the tone curve.
BOSS_RULES = [("resobjs/*", "gameplay"), ("cityboss/extras/*", "gameplay"), ("resTex/shadowsub", "hide")]
BOSS_GLOW = [(f"cityboss/textures/{p}", g, r) for p, g, r in (
    ("scoreboardanim*", 1.3, None), ("stadedgeani*", 0.9, None), ("trafficlights*", 1.6, (0.4, 0.7)), ("lightcolours", 1.4, None), ("podlights", 1.4, None),
    ("cbfloodlights*", 1.8, (0.45, 0.75)), ("cbfloorlights", 1.2, (0.4, 0.7)), ("greenlight", 1.6, None), ("redlight", 1.6, None), ("yellowlight", 1.6, None), ("truck_headlights*", 1.6, (0.4, 0.7)))]
BOSS_DETAIL = [(f"cityboss/textures/{p}", m) for p, m in (
    ("cbfloor", "d_tile"), ("cbfloorspecial", "d_tile"), ("magfloor*", "d_tile"), ("stadwall*", "d_wall"), ("stadstairs*", "d_wall"), ("stadtunnel*", "d_wall"),
    ("cbtunnel*", "d_wall"), ("seats*", "d_wall"), ("stadseats*", "d_wall"), ("billboardedges", "d_wall"), ("tunneledges", "d_wall"))]
BOSS_LOOK = dict(
    sun=dict(sun_azimuth=75.0, sun_elevation=62.0, sun_strength=1.62, sun_color="#fff0d6"),
    grade=dict(exposure=-0.134, look="AgX - Punchy", saturation=1.08, bloom=0.3, fog=0.01, fog_start=200.0, fog_depth=400.0, ambient_strength=0.68),
    sky=dict(zenith="#1257e6", horizon="#8fd0ff", horizon_warm="#fff4e2", sky_strength=1.3, cloud_white=1.0, ambient="#cdd8ea"), cliff=dict(),
)
BOSS_HAND = dict(DEPT_HAND, camera_B=dict(loc=(0.0, -20.0, -2.0), look_at=(0.0, 10.0, -7.0), lens=16.0), camera_C=dict(loc=(20.0, 0.0, -2.0), look_at=(-5.0, 0.0, -7.0), lens=16.0))

# ---- west hub (scene 13): a sunlit desert canyon. WEST_TILES and WEST_LOOK are the base for the other Wild West levels.
WEST_RULES = [
    ("resobjs/*", "gameplay"), ("westhub/extras/*", "gameplay"), ("westhub/textures/westcube*", "gameplay"), ("westhub/textures/exp_*", "gameplay"),
    ("westhub/textures/crateside*", "gameplay"), ("westhub/textures/tnt", "gameplay"), ("westhub/textures/dynamite*", "gameplay"),
    ("westhub/textures/*sign*", "gameplay"), ("westhub/textures/warning*", "gameplay"), ("westhub/textures/arrowbend", "gameplay"),
    ("westhub/textures/roadnarrows", "gameplay"), ("westhub/textures/barrier*", "gameplay"), ("westhub/textures/train_barrier*", "gameplay"),
    ("westhub/textures/train_waring_sign", "gameplay"), ("westhub/textures/tazshapedhole*", "gameplay"), ("westhub/textures/tumble", "gameplay"),
    ("westhub/skybox/*", "sky"), ("resTex/shadowsub", "hide"), ("westhub/textures/sand", "ground"), ("westhub/textures/sandrock*", "ground"),
]
WEST_DETAIL = [(f"westhub/textures/{p}", m) for p, m in (
    ("vert_strips*", "d_cliff"), ("wwrock*", "d_canyon"), ("wwsml*", "d_canyon"), ("wwroad", "d_road"), ("roadstart", "d_road"),
    ("sleeper", "d_plank"), ("track_wood", "d_plank"), ("mine_wood*", "d_plank"), ("spookhouse_wood", "d_plank"), ("spookhouse_side*", "d_plank"),
    ("spookhouse_newroof*", "d_plank"), ("spookhouse_roof_tile", "d_plank"), ("station_side*", "d_plank"), ("station_backside", "d_plank"),
    ("station_floor", "d_plank"), ("station_stair*", "d_plank"), ("station_roof*", "d_plank"), ("hut_*", "d_plank"), ("teepee_wood", "d_plank"),
    ("ammodump_woodbase*", "d_plank"), ("ammo_dump_*wall*", "d_plank"), ("totem*", "d_plank"),
    ("train0*", "d_iron"), ("train1*", "d_iron"), ("train2*", "d_iron"), ("train3*", "d_iron"), ("track", "d_iron"), ("kannon*", "d_iron"), ("bearing*", "d_iron"))]
WEST_TILES = dict(
    d_sand=dict(made="sand", period=2.6, px=1024, detail=0.7, triplanar=True, rough=0.92, normal=0.65),
    d_canyon=dict(set="old_sandstone", period=4.2, px=1024, detail=0.55, triplanar=True, rough=0.88, normal=0.9),
    d_cliff=dict(set="rock061", period=7.5, px=1024, detail=0.5, triplanar=True, rough=0.9, normal=1.6),  # the big flat walls: broad relief
    d_road=dict(set="asphalt", period=3.0, px=1024, detail=0.3, triplanar=True, rough=0.85, normal=0.5),
    d_plank=dict(set="bark", period=1.6, px=1024, detail=0.45, triplanar=True, rough=0.78, normal=0.7),
    d_iron=dict(set="asphalt", period=1.2, px=1024, detail=0.1, triplanar=True, rough=0.38, normal=0.2),
)
WEST_HAND = dict(DEPT_HAND, camera_B=dict(loc=(10.0, 40.0, 16.0), look_at=(20.0, 60.0, 14.0), lens=16.0), camera_C=dict(loc=(-20.0, 10.0, 16.0), look_at=(10.0, 30.0, 14.0), lens=16.0))
WEST_LOOK = dict(
    sun=dict(sun_azimuth=250.0, sun_elevation=52.0, sun_strength=5.0, sun_color="#fff0d8"),
    grade=dict(exposure=0.26, look="AgX - Punchy", saturation=1.25, bloom=0.35, fog=0.05, fog_start=80.0, fog_depth=380.0, ambient_strength=1.22),
    sky=dict(zenith="#1a68e0", horizon="#a6dcff", horizon_warm="#ffe9c8", sky_strength=1.3, cloud_white=1.3, ambient="#e8d8cc"), cliff=dict(),
)

# ---- ghost town (scene 14): the west at night. Its blue is baked into the vertices like the city's, so the city's night recipe
# (unbake, moon, glows) goes over the west hub's surfaces.
GHOST_RULES = [
    ("resobjs/*", "gameplay"), ("ghost/extras/*", "gameplay"), ("ghost/textures/tazwanted", "gameplay"), ("ghost/textures/tazanted02", "gameplay"),
    ("ghost/textures/*crate*", "gameplay"), ("ghost/textures/tumblebox*", "gameplay"), ("ghost/textures/plasticbox*", "gameplay"),
    ("ghost/textures/cardbox", "gameplay"), ("ghost/textures/*sign*", "gameplay"), ("ghost/textures/noentrydoor*", "gameplay"),
    ("ghost/textures/donotenter", "gameplay"), ("ghost/textures/gongwanted", "gameplay"), ("ghost/textures/wantedtrainposter", "gameplay"),
    ("ghost/textures/ghlamp*", "lamp"), ("ghost/skybox/*", "sky"), ("resTex/shadowsub", "hide"), ("resTex/haar", "hide"),
    ("ghost/textures/spookyfloor*", "ground"), ("ghost/textures/spookypath*", "ground"), ("ghost/textures/spookycob*", "ground"),
]
GHOST_DETAIL = [(f"ghost/textures/{p}", m) for p, m in (
    ("spookyrock*", "d_canyon"), ("ghostrockroof", "d_canyon"), ("spookyentrance*", "d_canyon"), ("bh_slates*", "d_canyon"), ("gh_roof*", "d_canyon"),
    ("ghostiles*", "d_tile"), ("ghtilefloor*", "d_tile"), ("labtunfloor*", "d_tile"), ("saloonfloor", "d_plank"), ("bh_floor", "d_plank"), ("ghlibaryfloor", "d_plank"),
    ("spookyboards*", "d_plank"), ("spookystake*", "d_plank"), ("ghrafters*", "d_plank"), ("gh_wood", "d_plank"), ("ghplanks*", "d_plank"), ("mine_wood*", "d_plank"),
    ("bh_*planks*", "d_plank"), ("saloonwalls*", "d_plank"), ("saloonvara*", "d_plank"), ("ghroofedge", "d_plank"), ("gh_green_wood*", "d_plank"),
    ("spookytree*", "d_plank"), ("spookytrunk*", "d_plank"), ("slippytree", "d_plank"), ("treeinternal", "d_plank"), ("ghtreestump", "d_plank"),
    ("spookytrack*", "d_iron"), ("gold_*", "d_iron"), ("labpipe*", "d_iron"), ("ghostspinnycog*", "d_iron"), ("boiler_side", "d_iron"), ("gh_boilder*", "d_iron"),
    ("knight_armour", "d_iron"), ("scarymetalplank", "d_iron"), ("gh_metaldoor", "d_iron"), ("labtank*", "d_iron"),
    ("ghostwalls*", "d_plaster"), ("ghwallpaper*", "d_plaster"), ("ghpanels*", "d_plaster"), ("labroom*", "d_plaster"), ("labtunnel*", "d_plaster"),
    ("ghcellerwall", "d_plaster"), ("ghatticwall", "d_plaster"), ("ghbeamwall", "d_plaster"), ("bh_anc_wall", "d_plaster"), ("ghlibarypanels*", "d_plaster"))]
GHOST_TILES = dict(d_cobble=dict(set="stone_wall", period=2.2, px=1024, detail=0.45, triplanar=True, rough=0.85, normal=0.7),
                   d_canyon=WEST_TILES["d_canyon"], d_plank=WEST_TILES["d_plank"], d_iron=WEST_TILES["d_iron"],
                   d_tile=DEPT_TILES["d_tile"], d_plaster=DEPT_TILES["d_wall"])
GHOST_GLOW = [(f"ghost/textures/{p}", g, r) for p, g, r in (
    ("spookyneon*", 2.0, None), ("spookyeyes*", 1.6, None), ("spookywindows*", 1.2, None), ("spookypunkin*", 1.6, None), ("candleflame*", 2.2, None),
    ("ghwindows*", 0.9, (0.45, 0.75)), ("saloonwindows", 0.9, (0.45, 0.75)), ("twwindow", 0.9, (0.45, 0.75)), ("ghlamp*", 2.2, (0.4, 0.7)),
    ("lablight*", 2.0, (0.45, 0.75)), ("labtanklight", 1.8, None), ("lab*bubbly*", 1.4, None), ("labtankswitch*", 1.0, None), ("datacomp*", 0.8, None),
    ("spookycpu*", 0.8, None), ("labcomputer*", 0.8, None), ("flashblue", 1.6, None), ("pumkin*", 1.2, (0.45, 0.75)), ("ghchandal*", 1.6, (0.45, 0.75)),
    ("ghfireplace*", 1.2, (0.4, 0.7)), ("juke*", 1.0, None))]
GHOST_LOOK = dict(
    sun=dict(sun_azimuth=200.0, sun_elevation=40.0, sun_strength=2.4, sun_color="#c8c0ff"),  # moonlight from the painted skull moon's side
    grade=dict(exposure=0.8, look="AgX - Punchy", saturation=1.15, bloom=0.5, fog=0.2, fog_start=40.0, fog_depth=220.0, ambient_strength=0.95),
    sky=dict(zenith="#120a38", horizon="#2a1d68", horizon_warm="#3a2a80", sky_strength=1.0, cloud_white=0.3, ambient="#9a88e8"), cliff=dict(),
)
GHOST_HAND = dict(DEPT_HAND, camera_B=dict(loc=(20.0, -10.0, 10.0), look_at=(24.0, 2.0, 8.0), lens=16.0), camera_C=dict(loc=(5.0, 45.0, -4.0), look_at=(13.0, 51.0, -6.0), lens=16.0))

# ---- goldmine (scene 15): an underground mine lit by lanterns and glowing crystals. Its magenta light is baked into the vertices.
GOLD_RULES = [
    ("resobjs/*", "gameplay"), ("goldmine/extras/*", "gameplay"), ("goldmine/textures/*crate*", "gameplay"), ("goldmine/textures/*sign*", "gameplay"),
    ("goldmine/textures/tazwanted", "gameplay"), ("goldmine/textures/westhub", "gameplay"), ("goldmine/textures/exp_*", "gameplay"),
    ("goldmine/textures/dyna-might", "gameplay"), ("goldmine/textures/gm_barrier*", "gameplay"), ("goldmine/textures/barrierstart", "gameplay"),
    ("goldmine/textures/arrow_orange", "gameplay"), ("goldmine/textures/trac_*", "gameplay"), ("goldmine/textures/lantern*", "lamp"),
    ("resTex/shadowsub", "hide"), ("goldmine/textures/minefloor*", "ground"), ("goldmine/textures/minejoiner*", "ground"), ("goldmine/textures/gm_soil", "ground"),
]
GOLD_DETAIL = [(f"goldmine/textures/{p}", m) for p, m in (
    ("minerock*", "d_canyon"), ("specminerock*", "d_canyon"), ("stalatites*", "d_canyon"), ("minetunn*", "d_canyon"), ("sandrock*", "d_canyon"), ("wwrock*", "d_canyon"),
    ("mineunderground*", "d_canyon"), ("minemodedge*", "d_canyon"),
    ("supportwood*", "d_plank"), ("plank_01", "d_plank"), ("12gaugeplanks*", "d_plank"), ("beam_support", "d_plank"), ("wood_*", "d_plank"), ("bench_plank*", "d_plank"),
    ("gmbridgewood", "d_plank"), ("gm_bluey_wood*", "d_plank"), ("sleeper*", "d_plank"), ("supportbase", "d_plank"), ("minehut*", "d_plank"), ("track_wood", "d_plank"),
    ("vat_support", "d_plank"), ("gm_tabletop", "d_plank"),
    ("minerailside", "d_iron"), ("minemodtrack", "d_iron"), ("track", "d_iron"), ("vat_panel*", "d_iron"), ("mc_*", "d_iron"), ("mcart_wheel*", "d_iron"),
    ("newcart_side", "d_iron"), ("turntable*", "d_iron"), ("maglift_panel", "d_iron"), ("minesafe*", "d_iron"), ("lift_top", "d_iron"), ("cargo_*", "d_iron"),
    ("crystal*", "d_gloss"), ("minewater", "d_gloss"))]
GOLD_TILES = dict(d_minefloor=dict(set="rocky_trail", period=2.6, px=1024, detail=0.5, triplanar=True, rough=0.9, normal=0.8),
                  d_canyon=WEST_TILES["d_canyon"], d_plank=WEST_TILES["d_plank"], d_iron=WEST_TILES["d_iron"], d_gloss=AQUA_TILES["d_gloss"])
GOLD_GLOW = [(f"goldmine/textures/{p}", g, r) for p, g, r in (
    ("crystal*", 0.7, None), ("goldglint*", 1.2, None), ("gm_taz_lightbeam", 1.0, None), ("lantern*", 2.2, (0.4, 0.7)), ("conveyor.gif", 0.3, None),
    ("gb_shine", 1.0, None), ("crystal_sheen*", 1.2, None))]
GOLD_LOOK = dict(
    sun=dict(sun_azimuth=210.0, sun_elevation=60.0, sun_strength=0.9, sun_color="#ffd9b0"),
    grade=dict(exposure=1.4, look="AgX - Punchy", saturation=1.15, bloom=0.6, fog=0.15, fog_start=40.0, fog_depth=260.0, ambient_strength=1.3),
    sky=dict(zenith="#1a0a24", horizon="#3a1040", horizon_warm="#4a1a40", sky_strength=1.0, cloud_white=0.2, ambient="#b090c8"), cliff=dict(),
)
GOLD_HAND = dict(DEPT_HAND, camera_B=dict(loc=(0.0, -1.0, -10.0), look_at=(0.0, -11.0, -11.0), lens=16.0), camera_C=dict(loc=(20.0, 10.0, -10.0), look_at=(28.0, 16.0, -11.0), lens=16.0))

# ---- Grand Canyon (scene 16): the west hub's desert by day, with roads. Its baked shade is a warm brown: mostly dropped for real shadows.
GRANDC_RULES = [
    ("resobjs/*", "gameplay"), ("grandc/extras/*", "gameplay"), ("grandc/textures/westcube*", "gameplay"), ("grandc/textures/exp_*", "gameplay"),
    ("grandc/textures/*sign*", "gameplay"), ("grandc/textures/billboard*", "gameplay"), ("grandc/textures/1000ring", "gameplay"),
    ("grandc/textures/catapult*", "gameplay"), ("grandc/textures/anvil*", "gameplay"), ("grandc/textures/tire_tred", "gameplay"),
    ("grandc/textures/tazwanted", "gameplay"), ("grandc/textures/tazanted02", "gameplay"), ("grandc/textures/popup_wall*", "gameplay"),
    ("grandc/skybox/*", "sky"), ("resTex/shadowsub", "hide"),
    ("grandc/textures/road_b17_new*", "shoulder"), ("grandc/textures/road_single_lane", "shoulder"),
    ("grandc/textures/sand*", "ground"), ("grandc/textures/basesand", "ground"),
]
GRANDC_DETAIL = [(f"grandc/textures/{p}", m) for p, m in (
    # first match wins: painted wood among the iron and rock names, cloth teepees, steel bridge plates
    ("girder0[34]", "d_plank"), ("train14", "d_plank"), ("train22", "d_plank"), ("train3[124]", "d_plank"), ("watertank_wood", "d_plank"),
    ("pestwest0[12347]", "d_plank"), ("pestwest0[56]", "d_iron"), ("bridge_large*", "d_iron"), ("guard_hut_tesslacoil", "d_iron"),
    ("wwrock*", "d_canyon"), ("vert_strips*", "d_canyon"), ("monolith*", "d_canyon"), ("tunrock*", "d_canyon"), ("pestwest*", "d_canyon"), ("stonewall*", "d_canyon"),
    ("road_*", "d_road"), ("sleeper", "d_plank"), ("hut_*", "d_plank"), ("guard_hut_wall", "d_plank"), ("wood_ramp*", "d_plank"), ("sam_moving_buildboard_wood", "d_plank"),
    ("totem*", "d_plank"), ("trough01", "d_plank"), ("teepee_wood", "d_plank"),
    ("train0*", "d_iron"), ("train1*", "d_iron"), ("train2*", "d_iron"), ("train3*", "d_iron"), ("track01", "d_iron"), ("girder*", "d_iron"),
    ("watertank*", "d_iron"), ("ufo_floor*", "d_iron"), ("powerplant", "d_iron"), ("pestyoilcan*", "d_iron"))]
GRANDC_HAND = dict(DEPT_HAND, camera_B=dict(loc=(-2.0, -22.0, -18.0), look_at=(-2.0, -32.0, -19.0), lens=16.0), camera_C=dict(loc=(40.0, 20.0, -18.0), look_at=(48.0, 26.0, -19.0), lens=16.0))

# ---- westboss (scene 17): Yosemite Sam's dynamite warehouse, seen from above. Its skylight pools are baked into the vertices and kept;
# the roof would shade a sun, so ceiling lamps over the maze do the modelling.
WBOSS_RULES = [
    ("resobjs/*", "gameplay"), ("westboss/extras/*", "gameplay"), ("westboss/textures/exp_bigbomb*", "gameplay"), ("westboss/textures/exp_crate_tnt*", "gameplay"),
    ("westboss/textures/exp_dynamite", "gameplay"), ("westboss/textures/exp_crate_fire*", "gameplay"), ("westboss/textures/special_crate*", "gameplay"),
    ("westboss/textures/dynamite*", "gameplay"), ("westboss/textures/red_cross*", "gameplay"), ("resTex/shadowsub", "hide"),
]
WBOSS_DETAIL = [(f"westboss/textures/{p}", m) for p, m in (
    ("pallet*", "d_plank"), ("ware_floor*", "d_plank"), ("exp_crate*", "d_plank"), ("exp_tall_crate*", "d_plank"), ("exp_mini_crate", "d_plank"),
    ("exp_barrel*", "d_iron"), ("exp_torpedo*", "d_iron"), ("exp_rocket*", "d_iron"), ("wood_strut*", "d_plank"), ("ware_main_door*", "d_plank"), ("ware_arch*", "d_plank"),
    ("warehouse wall*", "d_plaster"), ("ware_window*", "d_plaster"))]
WBOSS_TILES = dict(d_plank=WEST_TILES["d_plank"], d_iron=WEST_TILES["d_iron"], d_plaster=DEPT_TILES["d_wall"])
WBOSS_GLOW = [(f"westboss/textures/{p}", g, r) for p, g, r in (
    ("exp_crate", 0.58, (0.72, 0.96)), ("volume_light", 0.6, None), ("warehouse_light", 2.2, (0.45, 0.75)), ("sky_light0*", 0.8, None), ("skylight_window", 0.8, None), ("window_wb_big", 0.8, None))]
WBOSS_LOOK = dict(
    sun=dict(sun_azimuth=215.0, sun_elevation=60.0, sun_strength=1.0, sun_color="#fff0d8"),
    grade=dict(exposure=0.2, look="AgX - Punchy", saturation=1.15, bloom=0.4, fog=0.01, fog_start=200.0, fog_depth=400.0, ambient_strength=1.0),
    sky=dict(zenith="#1a68e0", horizon="#a6dcff", horizon_warm="#ffe9c8", sky_strength=1.0, cloud_white=1.0, ambient="#e0d4c8"), cliff=dict(),
)
WBOSS_HAND = dict(DEPT_HAND, camera_B=dict(loc=(-17.9, -9.7, -1.8), look_at=(-11.0, -2.6, -11.5), lens=16.0), camera_C=dict(loc=(-17.9, -9.7, -1.8), look_at=(-11.0, -2.6, -11.5), lens=16.0))

# ---- Taz boss 1 (scene 19): Disco Volcano, a dance floor over lava inside the hub's volcano. Fogless; lit by its painted lava light.
TB1_RULES = [
    ("resobjs/*", "gameplay"), ("tazboss1/extras/*", "gameplay"), ("tazboss1/textures/plunger*", "gameplay"), ("tazboss1/textures/exp_*", "gameplay"),
    ("tazboss1/textures/dynamite*", "gameplay"), ("tazboss1/textures/fuse", "gameplay"), ("tazboss1/textures/crateside01", "gameplay"),
    ("tazboss1/textures/electricwarning", "gameplay"), ("tazboss1/textures/70'strip*", "gameplay"), ("tazboss1/textures/walkway_pillar*", "gameplay"),
    ("resTex/shadowsub", "hide"),
]
TB1_GLOW = [(f"tazboss1/textures/{p}", g, r) for p, g, r in (
    ("lavabubble*", 0.7, None), ("lavalampglass", 1.3, None), ("torch", 2.2, (0.45, 0.75)), ("walkway_rim*", 1.8, (0.55, 0.8)),
    ("walkwaytop", 1.8, (0.55, 0.8)), ("lightcolours", 1.4, None), ("tv02", 0.8, None))]
TB1_DETAIL = [(f"tazboss1/textures/{p}", m) for p, m in (
    ("volcano*", "d_cliff"), ("walkway0*", "d_steel"), ("walkway_platform*", "d_steel"), ("companel*", "d_steel"), ("gurderendgrey", "d_steel"),
    ("camera06", "d_steel"), ("cbfloodstand", "d_steel"), ("drainpipeend", "d_steel"), ("lavalampbase", "d_gloss"))]
TB1_TILES = dict(d_cliff=TAZHUB_TILES["d_cliff"], d_steel=CONS_TILES["d_steel"], d_gloss=AQUA_TILES["d_gloss"])
TB1_HAND = dict(TAZHUB_HAND, camera_B=dict(loc=(0.0, -18.0, 2.0), look_at=(0.0, 0.0, -5.0), lens=16.0), camera_C=dict(loc=(18.0, 0.0, 2.0), look_at=(0.0, 0.0, -5.0), lens=16.0))
TB1_LOOK = dict(
    sun=dict(sun_azimuth=60.0, sun_elevation=68.0, sun_strength=1.5, sun_color="#ffd8b0"),  # down the volcano's mouth
    grade=dict(exposure=-0.1, look="AgX - Punchy", saturation=1.12, bloom=0.22, fog=0.01, fog_start=200.0, fog_depth=400.0, ambient_strength=0.72),
    sky=dict(zenith="#3a1030", horizon="#a03040", horizon_warm="#ff8050", sky_strength=1.0, cloud_white=1.0, ambient="#e8c0c8"), cliff=dict(),
)

# ---- Taz boss 2 (scene 20): inside Sam's zeppelin, blue painted steel over the hub's sky. Fogless; its baked purple shading is kept.
TB2_RULES = [
    ("resobjs/*", "gameplay"), ("tazboss2/extras/*", "gameplay"), ("crashhelmet/*", "gameplay"), ("tazboss2/textures/zepp_taz_crate*", "gameplay"),
    ("tazboss2/textures/crate_t*", "gameplay"), ("tazboss2/textures/warning_sign", "gameplay"), ("tazboss2/textures/zepp_switch", "gameplay"),
    ("tazboss2/textures/final_backdoor*", "gameplay"), ("tazboss2/textures/doorhandle01", "gameplay"), ("tazboss2/textures/zepp_chart", "gameplay"),
    ("tazboss2/skybox/*", "sky"), ("resTex/shadowsub", "hide"),
]
TB2_GLOW = [(f"tazboss2/textures/{p}", g, r) for p, g, r in (
    ("zepp_light", 1.6, None), ("light", 1.2, (0.5, 0.8)), ("pestizepp0*", 0.9, (0.55, 0.85)), ("greenred03.gif", 1.2, None), ("elecloop", 1.4, None),
    ("zepp_powerbox*", 0.5, (0.6, 0.85)))]
TB2_DETAIL = [(f"tazboss2/textures/{p}", "d_steel") for p in (
    "zepp_wall*", "zepp_room*", "zepp_panels*", "zepp_plates", "floor_bolt*", "end_room*", "zepp_girder*", "girder0*", "zepp_floor*", "floor_new",
    "floor_stripes", "floor_trap_door", "zepp_mag*", "zepp_pipe*", "zepp_door*", "wall_taz_entry*", "zepp_coveyer*", "zepp_big_door*", "back_door*",
    "zepp_bay_door", "zepp_flaps", "zepp_test", "fan", "panel")]
TB2_TILES = dict(d_steel=CONS_TILES["d_steel"])
TB2_HAND = dict(TAZHUB_HAND, camera_B=dict(loc=(0.0, -36.0, 2.0), look_at=(0.0, -20.0, -1.0), lens=16.0), camera_C=dict(loc=(0.0, 20.0, 2.0), look_at=(0.0, 40.0, -1.0), lens=16.0))
TB2_LOOK = dict(TAZHUB_LOOK, sun=dict(TAZHUB_LOOK["sun"], sun_color="#ffffff", sun_strength=3.93), grade=dict(TB1_LOOK["grade"], ambient_strength=0.8, saturation=1.0), sky=dict(TAZHUB_LOOK["sky"], ambient="#d8d8dd"))  # neutral: blue light turned Taz lilac, warm light orange

# ---- the continue screen (look data 31, an unused scene number): the game-over room every level shares, placed by the game
# at (75000, 75293, 75000). Taz hangs caged over a pool in a painted purple cave; a lamp over the cage lights it like a stage.
CONT_RULES = [("resTex/shadowsub", "hide")]  # the pool keeps the game's own: the shark swims inside its tank
CONT_DETAIL = [("continue/spooky*", "d_rock"), ("continue/truck_crate*", "d_iron"), ("continue/continue01", "d_iron")]
CONT_TILES = dict(d_rock=dict(PLANET_TILES["d_rock"], period=3.2, detail=0.5), d_iron=WEST_TILES["d_iron"])
CONT_LOOK = dict(
    sun=dict(sun_azimuth=250.0, sun_elevation=70.0, sun_strength=0.6, sun_color="#e8e0ff"),
    grade=dict(exposure=0.2, look="AgX - Punchy", saturation=1.1, bloom=0.4, fog=0.01, fog_start=200.0, fog_depth=400.0, ambient_strength=0.5),
    sky=dict(zenith="#2a1a6a", horizon="#4a3aa0", horizon_warm="#8070c0", sky_strength=1.0, cloud_white=1.0, ambient="#c8c0ff"), cliff=dict(),
)
CONT_HAND = dict(DEPT_HAND, camera_B=dict(loc=(299.6, 297.0, 303.5), look_at=(299.6, 299.4, 303.0), lens=16.0),
                 camera_C=dict(loc=(299.6, 297.0, 303.5), look_at=(299.6, 299.4, 303.0), lens=16.0))

# ---- zoo hub buildings (tools/look/buildings.py): modelled stand-ins, and the game textures each one replaces
ZOO_BUILDINGS = dict(watchtower={}, kennel={}, castle={}, temple=dict(faces=("zoohub/textures/safaritemple*",)), ice_gate={})
ZOO_REBUILT = ("zoohub/textures/tower*", "zoohub/textures/hutwallcolours", "zoohub/textures/jhut*", "zoohub/textures/aquasandcas", "zoohub/extras/aquasandcas2",
               "zoohub/textures/safaritemple*", "zoohub/textures/safaribannervines1",
               "zoohub/textures/safarifruitree2a", "zoohub/textures/safarifruitreea", "zoohub/textures/trunk1")
ZOO_REBUILT_KEEP = {"zoohub/extras/aquasandcas2": (((-2600, -4500, 5100), (-800, -4250, 7640)),)}  # the drawbridge's edges share the castle's stone paint
ZOO_FRUIT_TREES = dict(canopies=("zoohub/textures/safarifruitree2a", "zoohub/textures/safarifruitreea"),
                       centres=((-6440.0, -4660.0), (-4900.0, -5930.0)), spread=0.95)  # replace the two low-poly orchard trees, their capture bounds
ZOO_PAVING = (dict(kind="patio", label="zoohub/textures/zoohubpath7"),  # brick lawn in front of the keeper's cottage
              dict(kind="edging", label="zoohub/textures/zoohubpath8"))  # brick lining round the tree garden
# The zoo's destructible trees are drawn as a permanent stump and a removable leafy top in placed chunks (spin destroys the top).
ZOO_SOLID_TREES = dict(base=("zoohub/textures/safwarmwoodposttop", "zoohub/textures/tazwood02a"),
                       canopy=("zoohub/textures/tazfern05", "zoohub/textures/tazfern05a"))

LEVELS = {
    "zoohub": dict(scene=3, pak="zoohub", blend="zoohub.blend", out="pass5", captures=("world-hero.bin", "world-sweep.bin"), rules=ZOO_RULES, hand=ZOO_HAND, look=ZOO_LOOK,
                   hdri=ZOO_HDRI, hdri_rotation=0.0, hub=(-31.5, -31.5, 18.5, 19.5), dress_characters=True,
                   tiles=ZOO_TILES, detail=ZOO_DETAIL, skin=dict(tile=520.0, grain=0.18),
                   binds={"ground": (("lawn", 0, 0.0, 1.0), ("dirt", 1, -0.14, -0.05))},
                   flats={"steel": ((0.20, 0.17, 0.15), 0.4), "link": ((0.62, 0.68, 0.74), 0.35), "iron": ((0.045, 0.045, 0.05), 0.4)},
                   wire="zoohub/textures/barbed_wire", chain="zoohub/textures/chain", grill="zoohub/textures/safarigrill01",
                   solids=dict(cards={t: dict(mat="iron", size=(560.0, 1128.0), depth=5.0, tol=1.2, area=25.0)
                                      for t in ("zoohub/textures/gate", "zoohub/textures/zoohubgate")},
                               soft=("zoohub/textures/dinghy2", "zoohub/textures/lilo3"))),
    "cityhub": dict(scene=8, pak="cityhub", blend="city/cityhub.blend", out="city/pass1", rules=CITY_RULES, hand=CITY_HAND,
                    look=CITY_LOOK, hdri=None, hdri_rotation=0.0, hub=(-66.0, -50.0, 72.0, 82.0), sky_panels="clean", clutter=False,
                    materials=("lawn", "asphalt", "paving", "paint", "grass", "flat", "flat_wind", "bark", "leaf_core", "leaves", "link", "d_wall",
                               "d_tower_glass", "d_tower_glass_warm", "d_tower_metal", "d_tower_trim", "city_neon", "d_energy"), detail=CITY_DETAIL,
                    flats={"link": ((0.42, 0.44, 0.5), 0.4), "city_neon": ((3.6, 3.6, 3.6), 0.25)},
                    captures=("city/world-hero.bin", "city/world-sweep.bin", "city/world-sweep-a.bin", "city/world-sweep-b.bin"),
                    solids=dict(cards={"cityhub/textures/safarigrill01": dict(size=(90.0, 345.0), depth=4.5, tol=1.4, area=30.0, repeat=2, each_draw=True,
                                                                              tint=(2.1, 1.9, 1.35)),
                                       "cityhub/textures/chain2": dict(mat="link", links=True)}, soft=()),
                    trees=("cityhub/textures/tazwood02a", "cityhub/textures/tazfern05*"), fog_color="#20366f",
                    buildings=dict(city_skyline={}, city_north_row={}), rebuilt=("cityhub/textures/chblock*",),
                    tint_keep=("cityhub/textures/chubgladcheck01*", "cityhub/textures/chubgladcheck02*"),
                    texture_binds=(("cityhub_Intro/crispbutton02", "d_energy", 0, 0.0, 1.0),),
                    tints={"leaves": (2.0, 2.4, 1.6), "leaf_core": (2.0, 2.4, 1.6), "bark": (2.4, 1.8, 1.5),  # readable under moonlight
                           "d_tower_glass": (1.10, 1.25, 1.45), "d_tower_glass_warm": (1.35, 1.15, 0.95),
                           "d_tower_metal": (1.5, 1.65, 1.9), "d_tower_trim": (2.0, 1.55, 0.72), "d_energy": (2.8, 3.6, 4.2)},
                    tiles={"asphalt": dict(period=4.0, px=2048, sat=0.75, val=1.2, tint=(0.82, 0.86, 0.95), rough=0.75),
                           "paving": dict(period=4.5, px=2048, sat=0.55, val=1.35, tint=(0.95, 0.96, 1.0), rough=0.82),
                           "d_wall": dict(set="old_sandstone", period=3.2, px=1024, detail=0.4, triplanar=True, rough=0.72, normal=0.9),
                           "d_tower_glass": dict(made="city_glass", period=3.4, px=1024, triplanar=True, rough=0.28, normal=0.75),
                           "d_tower_glass_warm": dict(made="city_glass_warm", period=3.4, px=1024, triplanar=True, rough=0.28, normal=0.75),
                           "d_tower_metal": dict(made="painted_metal", period=2.0, px=512, triplanar=True, rough=0.42, normal=0.7),
                           "d_tower_trim": dict(made="painted_metal", period=2.4, px=512, triplanar=True, rough=0.38, normal=0.7),
                           "d_energy": dict(made="city_energy", period=1.2, px=512, triplanar=True, rough=0.25, normal=0.5)},
                    binds={"ground": (("paving", 0, 0.0, 1.0),),  # all slab: the painted joints missed the slabs' own, and the painted grass teeth lay flat beside real blades
                           "lawn": (("lawn", 0, 0.0, 1.0),),
                           "road": (("asphalt", 3, 0.42, 0.56), ("paint", 3, 0.86, 0.93))},
                    glow=CITY_GLOW, lamps=CITY_LAMPS, unbake=0.5, sky_gain=2.4, char_fill=(0.24, 0.26, 0.32),
                    beams=tuple((f"cityhub/textures/{n}", 1.6) for n in ("taxi_edges", "ceilingtiles", "paper")),  # the searchlights' cones: plain swatches with fading vertex alpha
                    ground_tint=(1.75, 1.0, 0.42)),  # the lit streets' warm bounce: under the blue sky alone, red and yellow walls went black
    "planetx": dict(scene=30, pak=("tazhub", "cityhub"),  # the city has its own copies of three door paintings
                    blend="planet/planetx.blend", out="planet/pass2", rules=PLANET_RULES, hand=PLANET_HAND, look=PLANET_LOOK,
                    hdri=None, hdri_rotation=0.0, hub=(11.2, -3.9, 21.8, 6.8), clutter=False, game_sky=True, clear_islands=True,
                    materials=tuple(PLANET_TILES) + ("lawn", "grass"), tiles=PLANET_TILES, detail=PLANET_DETAIL,
                    tints={"lawn": (0.16, 1.45, 0.4), "red_ground": (1.45, 1.2, 1.2)}, binds={"ground": (("lawn", 0, 0.0, 1.0), ("red_ground", 1, -0.14, -0.05))},
                    grass_opts=dict(height=(0.09, 0.22), flowers=0.0, weeds=0.0), dome="dome", space=PLANET_SPACE, flats={"hull": ((3.2, 3.2, 3.25), 0.42)}, hold=1.0, contrast=1.0, bloom_threshold=25.0, char_fill=(0.16, 0.16, 0.22)),
    "tazhub": dict(scene=18, pak="tazhub", blend="tazhub/tazhub.blend", out="tazhub/pass1", rules=TAZHUB_RULES, hand=TAZHUB_HAND, look=TAZHUB_LOOK,
                   hdri=None, hdri_rotation=0.0, hub=(-125.0, -60.0, 140.0, 60.0), sky_panels=True, clutter=False, grass_density=28.0, grass_opts=dict(blades=6, blade_width=0.12),
                   captures=("planet/world-hero.bin", "planet/world-sweep-a.bin", "planet/world-sweep-b.bin"),
                   materials=tuple(TAZHUB_TILES) + ("lawn", "dirt", "water", "water_bed", "pond_bank", "foam", "grass", "flat", "flat_wind"),
                   tiles=dict(TAZHUB_TILES, d_cliff=dict(TAZHUB_TILES["d_cliff"], made="weathered_clay", detail=0.58, rough=0.96, normal=1.3)),
                   detail=TAZHUB_DETAIL, fog_color="#7fc4f4", rounded_banks=True,
                   siding_courses={f"tazhub/textures/tazmill0{i}": (1, 7, 13.0) for i in (1, 3, 4)},
                   turf_edges=("tazhub/textures/tazwall0[1-6]a",),
                   turf_underpaint={"tazhub/textures/tazwall%02da" % n: "tazhub/textures/tazwall%02d" % (2 if n == 3 else n) for n in range(1, 7)},
                   rebuilt=("tazhub/textures/tazwall0[1-6]a",),
                   tints={"dirt": (1.5, 1.05, 0.62), "lawn": (0.32, 1.6, 0.3), "grass": (0.95, 1.5, 0.5), "water_bed": (0.85, 0.6, 0.42)}, night_sky=False, sky_gain=1.05, unbake=1.0, triplanar=("lawn",), island_boxes=True, water_flat=True, water_depth=2.5, water_color="#1c62d8", water_clarity=0.6, foam=0, water_walls=False,
                   binds={"ground": (("lawn", 0, 0.0, 1.0), ("dirt", 1, -0.30, 0.08)), "painted_lawn": (("lawn", 3, 0.085, 0.045),), "rock_lawn": (("lawn", 1, 0.0, -0.1),)},
                   card_models=(("tazhub/textures/flower*", "flower"), ("tazhub/textures/bigtazleaf", "leaf"), ("tazhub/textures/tazplacard*", "sign"),
                                ("tazhub/textures/tlandshot*", "sign"), ("tazhub/textures/safarifruitree12", "leaf"), ("tazhub/textures/grass02", "leaf"))),
    "icedome": dict(scene=4, pak="icedome", blend="zoo-levels/icedome/icedome.blend", out="zoo-levels/icedome/pass1", rules=ICE_RULES, hand=ICE_HAND,
                    look=ICE_LOOK, hdri=None, hdri_rotation=0.0, hub=(-71.0, -58.0, 71.0, 50.0), sky_panels=True, clutter=False,
                    captures=("zoo-levels/icedome/world-hero.bin", "zoo-levels/icedome/world-sweep-a.bin", "zoo-levels/icedome/world-sweep-b.bin"),
                    materials=tuple(ICE_TILES) + ("flat",), tiles=ICE_TILES, detail=ICE_DETAIL, fog_color="#cfe6fb", card_models=(("icedome/textures/snowbulbs*", "bulbs"),),
                    binds={"snow": (("d_ice", 4, -1.0, 0.0), ("snowfield", 3, 0.66, 0.82))},
                    lumps=dict(roles=("snow",), density=0.2, colour="#f4f9ff"), island_boxes=True, sky_gain=1.35, night_sky=False, ground_tint=(0.74, 0.67, 0.59), tints={"snowfield": (0.88, 0.9, 0.94)}),
    "safari": dict(scene=5, pak="safari", blend="zoo-levels/safari/safari.blend", out="zoo-levels/safari/pass1", rules=SAFARI_RULES, hand=SAFARI_HAND,
                   look=SAFARI_LOOK, hdri=None, hdri_rotation=0.0, hub=(-79.0, -64.0, 71.0, 80.0), sky_panels=True, night_sky=False, grass_density=30.0, island_boxes=True, sea="#0f6f9a", sea_plane=450.0,
                   paint_lawns={"safari/textures/pestsaf04": "9c20e0", "safari/textures/pestsaf05": "448fda"},
                   card_models=(("safari/textures/*bush*", "bush"), ("safari/textures/plantspike*", "flower"), ("safari/textures/bigtazleaf", "leaf"),
                                ("safari/textures/leaf01", "leaf"), ("safari/textures/*sign*", "sign"), ("safari/textures/american_arrow", "sign")),
                   captures=("zoo-levels/safari/world-hero.bin", "zoo-levels/safari/world-sweep-a.bin", "zoo-levels/safari/world-sweep-b.bin"),
                   materials=tuple(SAFARI_TILES) + ("lawn", "dirt", "grass", "flat", "flat_wind", "water", "water_bed", "foam", "bark", "leaves", "leaf_core", "ivy"), tiles=SAFARI_TILES,
                   detail=SAFARI_DETAIL, binds={"ground": (("lawn", 0, 0.0, 1.0), ("dirt", 1, -0.14, -0.05))}, sky_gain=1.3,
                   trees=("safari/textures/tazwood02a", "safari/textures/tazfern05*")),  # placed old trees: the swap drops their bark at that tree
    "aqua": dict(scene=6, pak="aqua", blend="zoo-levels/aqua/aqua.blend", out="zoo-levels/aqua/pass1", rules=AQUA_RULES, hand=AQUA_HAND,
                 look=AQUA_LOOK, hdri=None, hdri_rotation=0.0, hub=AQUA_HUB, sky_panels=True, night_sky=False, clutter=False, island_boxes=True,
                 shadow_bounds=AQUA_HUB,  # distant backdrop palms otherwise stretch the static shadow map to 183k units
                 captures=("zoo-levels/aqua/world-hero.bin", "zoo-levels/aqua/world-sweep-a.bin", "zoo-levels/aqua/world-sweep-b.bin"),
                 materials=tuple(AQUA_TILES) + ("dirt", "water", "water_bed"), tiles=AQUA_TILES, detail=AQUA_DETAIL, sky_gain=1.3, foam=0, water_walls=False, sea="#5f9a9c", sea_horizon="#58aab8", sea_plane=0.0, ground_tint=(0.69, 0.6, 0.47)),
    "zooboss": dict(scene=7, pak="zooboss", blend="zoo-levels/zooboss/zooboss.blend", out="zoo-levels/zooboss/pass1", rules=ZOOBOSS_RULES, hand=ZOOBOSS_HAND,
                    look=ZOOBOSS_LOOK, hdri=None, hdri_rotation=0.0, hub=(-30.0, -30.0, 30.0, 27.0), sky_panels=True, night_sky=False, clutter=False,
                    island_boxes=True, grass_density=40.0, skin=dict(tile=520.0, grain=0.18), char_keep=0.8, fog_color="#ffc090", ground_tint=(0.72, 0.6, 0.5), sky_gain=1.25,
                    captures=("zoo-levels/zooboss/world-hero.bin", "zoo-levels/zooboss/world-sweep-a.bin", "zoo-levels/zooboss/world-sweep-b.bin"),
                    materials=tuple(ZOOBOSS_TILES) + ("lawn", "dirt", "brick", "trim", "bark", "leaves", "leaf_core", "grass", "flat", "flat_wind", "water", "water_bed", "foam", "skin"),
                    tiles=ZOOBOSS_TILES, detail=ZOOBOSS_DETAIL, binds={"ground": (("lawn", 0, 0.0, 1.0), ("dirt", 1, -0.14, -0.05))},
                    trees=("zooboss/textures/tazwood02a", "zooboss/textures/tazfern05*"),  # placed old trees
                    card_models=(("zooboss/textures/gbush", "bush"),)),
    "frontend": dict(scene=1, pak="frontend", blend="screens/capture/frontend.blend", out="screens/pass1", rules=FRONT_RULES, hand=FRONT_HAND,
                     look=FRONT_LOOK, hdri=None, hdri_rotation=0.0, hub=(-25.0, -10.0, 62.0, 42.0), clutter=False, game_sky=True,
                     captures=("screens/capture/world-sweep.bin",), materials=("lawn", "dirt", "grass", "flat", "flat_wind", "water", "water_bed", "foam"),
                     binds={"ground": (("lawn", 0, 0.0, 1.0), ("dirt", 1, -0.14, -0.05))}, grass_opts=dict(height=(0.08, 0.2), flowers=0.0, weeds=0.0), grass_min=0.7, tints={"dirt": (1.75, 1.2, 0.62)},
                     hold=1.0, contrast=1.0, bloom_threshold=3.0, char_fill=(0.12, 0.12, 0.14)),
    "deptstr": dict(scene=9, pak="deptstr", blend="city-levels/deptstr/deptstr.blend", out="city-levels/deptstr/pass1", rules=DEPT_RULES, hand=DEPT_HAND,
                    look=DEPT_LOOK, hdri=None, hdri_rotation=0.0, hub=(-90.0, -44.0, 162.0, 53.0), game_sky=True, clutter=False,
                    materials=tuple(DEPT_TILES) + ("flat",), tiles=DEPT_TILES, detail=DEPT_DETAIL, tints={"d_tile": (1.5, 1.5, 1.58)}, captures=("city-levels/deptstr/world-hero.bin", "city-levels/deptstr/world-sweep.bin"),
                    rebuilt_regions={"deptstr/textures/kiosk_panel": dict(bounds=((-9450, -2970, 2090), (-7140, -1800, 5140)), bevel=26)},
                   card_models=tuple((f"deptstr/textures/{n}", "flower") for n in ("fred", "fpurp", "fblu")),
                    fog_color="#20366f", glow=DEPT_GLOW, lamps=DEPT_LAMPS, unbake=0.5, unbake_keep=0.45, sky_gain=2.4, char_fill=(0.24, 0.26, 0.32)),
    "museum": dict(scene=10, pak="museum", blend="city-levels/museum/museum.blend", out="city-levels/museum/pass1", rules=MUSE_RULES, hand=MUSE_HAND,
                   look=DEPT_LOOK, hdri=None, hdri_rotation=0.0, hub=(-79.0, -68.0, 79.0, 68.0), game_sky=True, clutter=False,
                   materials=tuple(DEPT_TILES) + ("flat",), tiles=DEPT_TILES, detail=MUSE_DETAIL, tints={"d_tile": (1.5, 1.5, 1.58)},
                   captures=tuple(f"city-levels/museum/world-{c}.bin" for c in ("hero", "sweep1", "sweep2", "sweep3", "sweep4", "sweep5")),
                   card_models=(("museum/textures/banner*", "banner"),), solids=dict(cards={}, soft=("museum/textures/cactus05",)), cacti=("museum/textures/cactus05",), armed_cacti=("museum/textures/cactus05",),
                   fog_color="#20366f", glow=MUSE_GLOW, lamps=MUSE_LAMPS, unbake=0.5, unbake_keep=0.6, sky_gain=2.4, char_fill=(0.24, 0.26, 0.32)),
    "contruct": dict(scene=11, pak="contruct", blend="city-levels/contruct/contruct.blend", out="city-levels/contruct/pass1", rules=CONS_RULES, hand=CONS_HAND,
                     look=CONS_LOOK, hdri=None, hdri_rotation=0.0, hub=(-121.0, -108.0, 105.0, 68.0), game_sky=True, clutter=False,
                     materials=tuple(CONS_TILES) + ("flat", "link"), tiles=CONS_TILES, detail=CONS_DETAIL, tints={"d_conc": (1.25, 1.25, 1.35)}, captures=("city-levels/contruct/world-hero.bin",),
                     rebuilt_regions={f"contruct/textures/workhutwall{i}": dict(bounds=((1300, -12800, -7200), (3600, -10900, -4800)), fill=(0.86, 0.83, 0.85)) for i in (2, 4)},
                     flats={"link": ((0.42, 0.44, 0.5), 0.4)}, solids=dict(cards={"contruct/textures/chain2": dict(mat="link", links=True)}, soft=()),  # the crane's chain: real links
                     fog_color="#20366f", glow=CONS_GLOW, lamps=dict(CITY_LAMPS, color="#ffdc7a", power=1.7, cone=0.35, pool_power=1.5, extra=()), unbake=0.5, unbake_keep=0.75, sky_gain=2.4, char_fill=(0.24, 0.26, 0.32)),
    "cityboss": dict(scene=12, pak="cityboss", blend="city-levels/cityboss/cityboss.blend", out="city-levels/cityboss/pass1", rules=BOSS_RULES, hand=BOSS_HAND,
                     look=BOSS_LOOK, hdri=None, hdri_rotation=0.0, hub=(-73.0, -73.0, 73.0, 72.0), game_sky=True, clutter=False,
                     materials=tuple(DEPT_TILES) + ("flat",), tiles=DEPT_TILES, detail=BOSS_DETAIL, tints={"d_tile": (1.7, 1.7, 1.7)},
                     captures=("city-levels/cityboss/world-hero.bin",), glow=BOSS_GLOW, hold=0.75, contrast=1.0, bloom_threshold=14.0, char_fill=(0.42, 0.36, 0.3), char_keep=1.0),
    "westhub": dict(scene=13, pak="westhub", blend="westhub/westhub.blend", out="westhub/pass1", rules=WEST_RULES, hand=WEST_HAND,
                    look=WEST_LOOK, hdri=None, hdri_rotation=0.0, hub=(-70.0, -35.0, 72.0, 95.0), sky_panels=True, night_sky=False, clutter_opts=dict(leaves=0.0, pebbles=5.0, stones=0.7), island_boxes=True,
                    captures=("westhub/world-hero.bin", "westhub/world-sweep-a.bin", "westhub/world-sweep-b.bin", "westhub/world-sweep-c.bin"),
                    materials=tuple(WEST_TILES) + ("flat", "link", "station_metal"),
                    tiles=dict(WEST_TILES, station_metal=dict(made="painted_metal", period=1.1, px=1024, detail=0.6, triplanar=True, rough=0.62, normal=0.45)),
                    detail=WEST_DETAIL, binds={"ground": (("d_sand", 4, -1.0, 0.0),)},
                    flats={"link": ((0.42, 0.4, 0.38), 0.4)},
                    solids=dict(cards={"westhub/textures/train_chain": dict(mat="link", links=True),
                                       "westhub/textures/safarigrill01": dict(size=(90.0, 345.0), depth=4.5, tol=1.4, area=30.0, repeat=2, each_draw=True)},
                                soft=tuple(f"westhub/textures/{n}" for n in ("cactus05", "cactus06", "cactus07", "cactus_bit", "cactus_bit2"))),
                    card_models=(("westhub/textures/plantspike*", "flower"), ("westhub/textures/cactus04", "cactus")) + tuple((f"westhub/textures/{n}", "sign") for n in (
                        "sign_landscape", "sign_dynamite", "ammo_dumpsign", "arrowbend", "plainsigndiamond", "ticket_sign_04", "warning_sign", "speedsign", "barrierstart")),
                    hung_signs=("westhub/textures/sign_dynamite",),  # on the ammo dump's wall: no post to the ground
                    cacti=("westhub/textures/cactus*",),
                    buildings=dict(station=dict(faces=dict(roof=("westhub/textures/station_roof_[1-4]*",),
                                                           siding=("westhub/textures/station_side_front", "westhub/textures/station_side_frn_top")))),
                    rebuilt=("westhub/textures/station_roof_[1-4]*", "westhub/textures/station_side_front", "westhub/textures/station_side_frn_top"),
                    rebuilt_regions={"westhub/textures/station_backside": dict(bounds=((-8300, 4180, 4380), (-7400, 5030, 6100)), whole_faces=True, bevel=36.0)},
                    relief=dict(textures=("westhub/textures/vert_strips*", "westhub/textures/wwrock*"), tint=(0.9, 1.075, 1.25), min_area=6.0, cell=0.4, depth=0.3, band=1.1, block=1.6, foot=1.8, border=0.8),
                    fog_color="#f4d8b0", ground_tint=(0.82, 0.62, 0.42), sky_gain=1.3, char_keep=0.55, char_fill=(-0.65, -0.6, -0.5), tints={"d_sand": (2.0, 1.66, 1.05), "d_canyon": (1.8, 2.15, 2.5), "d_cliff": (1.8, 2.15, 2.5), "flat": (1.3, 0.86, 0.7)}),
    "ghost": dict(scene=14, pak="ghost", blend="westhub/ghost/ghost.blend", out="westhub/ghost/pass1", rules=GHOST_RULES, hand=GHOST_HAND,
                  look=GHOST_LOOK, hdri=None, hdri_rotation=0.0, hub=(-62.0, -93.0, 62.0, 96.0), sky_panels=True, island_boxes=True,
                  captures=tuple(f"westhub/ghost/world-{n}.bin" for n in ("hero", "sweep-a", "sweep-b", "sweep-c")),
                  materials=tuple(GHOST_TILES) + ("flat",), tiles=GHOST_TILES, detail=GHOST_DETAIL, binds={"ground": (("d_cobble", 4, -1.0, 0.0),)},
                  clutter_opts=dict(leaves=1.6, pebbles=3.0, stones=0.4), grass_min=2.0, glow=GHOST_GLOW, lamps=dict(CITY_LAMPS, color="#ffcf8a", power=4.0, extra=()),
                  card_models=(("ghost/textures/ghbanister", "banister"), ("ghost/textures/ghspookfence", "iron")),
                  relief=dict(textures=("ghost/textures/spookyrock*",), min_area=6.0, cell=0.4, depth=0.3, band=1.1, block=1.6, foot=1.8, border=0.8),
                  fog_color="#2a1d5c", unbake=0.5, sky_gain=2.0, char_fill=(0.2, 0.2, 0.3)),
    "goldmine": dict(scene=15, pak="goldmine", blend="westhub/goldmine/goldmine.blend", out="westhub/goldmine/pass1", rules=GOLD_RULES, hand=GOLD_HAND,
                     look=GOLD_LOOK, hdri=None, hdri_rotation=0.0, hub=(-286.0, -316.0, 74.0, 64.0), game_sky=True, island_boxes=True,
                     captures=tuple(f"westhub/goldmine/world-{n}.bin" for n in ("hero", "sweep-a", "sweep-b")),
                     materials=tuple(GOLD_TILES) + ("flat",), tiles=GOLD_TILES, detail=GOLD_DETAIL, binds={"ground": (("d_minefloor", 4, -1.0, 0.0),)},
                     clutter_opts=dict(leaves=0.0, pebbles=4.0, stones=0.6), grass_min=2.0, glow=GOLD_GLOW, lamps=dict(CITY_LAMPS, color="#ffc27a", power=4.0, extra=()),
                     relief=dict(textures=("goldmine/textures/minerock*",), min_area=6.0, cell=0.4, depth=0.3, band=1.1, block=1.6, foot=1.8, border=0.8),
                     card_models=(("goldmine/textures/wood_fence*", "wood"),),  # painted plank fences
                     fog_color="#3a1040", char_fill=(0.06, 0.13, 0.19), char_keep=0.5, char_lamp=0.5),  # the baked magenta light is the mine's mood: kept; the pink lanterns at half on characters keep Taz brown (user pick C)
    "grandc": dict(scene=16, pak="grandc", blend="westhub/grandc/grandc.blend", out="westhub/grandc/pass1", rules=GRANDC_RULES, hand=GRANDC_HAND,
                   look=dict(WEST_LOOK, grade=dict(WEST_LOOK["grade"], exposure=0.1, fog=0.02, fog_start=140.0, fog_depth=600.0)),  # wider views than the hub
                   hdri=None, hdri_rotation=0.0, hub=(-65.0, -85.0, 85.0, 65.0), sky_panels=True, night_sky=False, island_boxes=True,
                   captures=tuple(f"westhub/grandc/world-{n}.bin" for n in ("hero", "sweep-a", "sweep-b")),
                   materials=tuple(WEST_TILES) + ("flat",), tiles=WEST_TILES, detail=GRANDC_DETAIL,
                   binds={"ground": (("d_sand", 4, -1.0, 0.0),),
                          "shoulder": (("d_road", 4, -1.0, 0.0), ("d_sand", 1, 0.025, 0.18))},
                   clutter_opts=dict(leaves=0.0, pebbles=5.0, stones=0.7), grass_min=2.0, unbake=0.2,
                   solids=dict(cards={}, soft=tuple(f"grandc/textures/{n}" for n in ("cactus04", "cactus06", "cactus07"))),  # the barbed wire stays the game's: its strips are not the zoo's pairs
                   cacti=("grandc/textures/cactus0[467]",), armed_cacti=tuple(f"grandc/textures/{n}" for n in ("cactus06", "cactus07", "smallcack")),
                   card_models=(("grandc/textures/smallcack", "cactus"), ("grandc/textures/plantspike*", "flower")) + tuple((f"grandc/textures/{n}", "sign") for n in (
                       "plainsigndiamond", "wood_keepout", "wood_keepout02", "sign_landscape_wood", "telephone_pole_sign", "telephone_pole_sign02", "sign_rocks")),
                   hung_signs=("grandc/textures/sign_rocks",),  # the train poster hangs in the game's own frame; its back was a black panel
                   relief=dict(textures=tuple(f"grandc/textures/{p}" for p in ("wwrock*", "vert_strips*", "monolith*")), tint=(0.9, 1.075, 1.25), min_area=6.0,
                               cell=0.32, depth=0.42, band=0.84, block=1.35, foot=1.25, border=0.6),
                   fog_color="#f4d8b0", ground_tint=(0.82, 0.62, 0.42), sky_gain=1.3, char_keep=0.55, char_fill=(-0.65, -0.6, -0.5),
                   tints={"d_sand": (2.0, 1.66, 1.05), "d_canyon": (1.8, 2.15, 2.5), "d_cliff": (1.8, 2.15, 2.5), "flat": (1.3, 0.86, 0.7)}),
    "westboss": dict(scene=17, pak="westboss", blend="westhub/westboss/westboss.blend", out="westhub/westboss/pass1", rules=WBOSS_RULES, hand=WBOSS_HAND,
                     look=WBOSS_LOOK, hdri=None, hdri_rotation=0.0, hub=(-42.0, -49.0, 42.0, 49.0), game_sky=True, clutter=False, island_boxes=True, grass_min=2.0,
                     captures=("westhub/westboss/world-hero.bin", "westhub/westboss/world-sweep-a.bin"),
                     materials=tuple(WBOSS_TILES) + ("flat",), tiles=WBOSS_TILES, detail=WBOSS_DETAIL, glow=WBOSS_GLOW,
                     lamps=dict(DEPT_LAMPS, extra=room_lamps(((-6000, -4000, 2000, 4000, -2100, 3, 3),), 1900, 13.0, "#ffe2b8", 1.6)),
                     char_fill=(0.12, 0.12, 0.14), char_keep=1.0),
    "tazboss1": dict(scene=19, pak="tazboss1", blend="tazhub/tazboss1/tazboss1.blend", out="tazhub/tazboss1/pass1", rules=TB1_RULES, hand=TB1_HAND,
                     look=TB1_LOOK, hdri=None, hdri_rotation=0.0, hub=(-25.0, -19.5, 25.5, 19.5), game_sky=True, clutter=False,
                     captures=("tazhub/tazboss1/world-hero.bin", "tazhub/tazboss1/world-sweep-a.bin"), materials=tuple(TB1_TILES) + ("flat",),
                     tiles=TB1_TILES, detail=TB1_DETAIL, glow=TB1_GLOW, hold=0.6, contrast=1.0, bloom_threshold=14.0, glow_add=1.0, char_fill=(1.0, 1.5, 2.0), char_keep=1.0,
                     card_models=(("tazboss1/textures/cbfloodstand", "iron"),)),  # the red truss round the dance floor
    "tazboss2": dict(scene=20, pak="tazboss2", blend="tazhub/tazboss2/tazboss2.blend", out="tazhub/tazboss2/pass1", rules=TB2_RULES, hand=TB2_HAND,
                     look=TB2_LOOK, hdri=None, hdri_rotation=0.0, hub=(-14.0, -39.5, 14.5, 52.0), sky_panels=True, night_sky=False, sky_gain=1.05, clutter=False,
                     captures=("tazhub/tazboss2/world-hero.bin", "tazhub/tazboss2/world-sweep-a.bin", "tazhub/tazboss2/world-sweep-b.bin"),
                     materials=tuple(TB2_TILES) + ("flat",), tiles=TB2_TILES, detail=TB2_DETAIL, glow=TB2_GLOW, fog_color="#7fc4f4",
                     hold=0.6, contrast=1.0, bloom_threshold=14.0, char_fill=(1.6, 1.75, 2.0), char_keep=1.0),
}


# ---- bonus levels (scenes 21-29): each is a story level's variant in its own pak. Its block is the twin's, with the twin's texture
# paths pointed at the bonus pak; `first` adds rules ahead of the twin's (they win), anything else replaces the twin's value.
def _bonus(twin, pak, scene, captures, first=(), **extra):
    L, old = LEVELS[twin], LEVELS[twin]["pak"] + "/"
    re = lambda p: pak + "/" + p[len(old):] if p.startswith(old) else p
    B = dict(L, scene=scene, pak=pak, blend=f"westhub/bonus/s{scene}/{pak}.blend", out=f"westhub/bonus/s{scene}/pass1",
             captures=tuple(f"westhub/bonus/s{scene}/world-{c}.bin" for c in captures), rules=list(first) + [(re(p), r) for p, r in L["rules"]])
    for k in ("detail", "glow"):
        if k in L:
            B[k] = [(re(p), *rest) for p, *rest in L[k]]
    for k in ("wire", "chain", "grill"):
        if k in L:
            B[k] = re(L[k])
    if "trees" in L:
        B["trees"] = tuple(re(p) for p in L["trees"])
    if "solids" in L:
        B["solids"] = dict(cards={re(p): v for p, v in L["solids"]["cards"].items()}, soft=tuple(re(p) for p in L["solids"]["soft"]))
    if "card_models" in L:
        B["card_models"] = tuple((re(p), kind) for p, kind in L["card_models"])
    for k in ("cacti", "armed_cacti"):
        if k in L:
            B[k] = tuple(re(p) for p in L[k])
    if "relief" in L:
        B["relief"] = dict(L["relief"], textures=tuple(re(p) for p in L["relief"]["textures"]))
    B.update(extra)
    return B


LEVELS["vrgrandc"] = _bonus("grandc", "vrgrandc", 22, ("hero", "sweep-0"), first=[("vrgrandc/textures/goarrow*", "gameplay")],
                            hub=(-115.0, -174.0, 233.0, 75.0))
_RACE_SIGNS = ("goarrow*", "tazstop*", "destructioncrate*")  # the bonus courses' own arrows, stop boards and smash crates: gameplay paint
LEVELS["rcgoldmine"] = _bonus("goldmine", "rcgoldmine", 28, ("hero", "sweep-0", "sweep-1", "sweep-2"),
                              first=[(f"rcgoldmine/textures/{p}", "gameplay") for p in _RACE_SIGNS], hub=(-50.0, -69.0, 50.0, 66.0))
LEVELS["rcgoldmine"]["detail"] += [("rcgoldmine/textures/crystals", "d_gloss"), ("rcgoldmine/textures/spookhouse_wood", "d_plank"),
                                   ("rcgoldmine/textures/loggin*", "d_plank")]
LEVELS["rcgoldmine"]["glow"] += [("rcgoldmine/textures/minelights*", 2.0, (0.4, 0.7)), ("rcgoldmine/textures/crystals", 0.7, None)]
LEVELS["rcsafari"] = _bonus("safari", "rcsafari", 29, ("hero", "sweep-0", "sweep-1", "sweep-2"), hub=(-53.0, -61.0, 60.0, 60.0),
                            first=[(f"rcsafari/textures/{p}", "gameplay") for p in _RACE_SIGNS] + [
                                ("rcsafari/textures/sunsetwater", "water"), ("rcsafari/textures/grassblue*", "lawn"), ("rcsafari/textures/hubflowers04", "lawn"),
                                ("rcsafari/textures/grassjoiner*", "ground"), ("rcsafari/textures/pathrock", "ground")], grass_density=24.0,
                            card_models=tuple((f"rcsafari/textures/{n}", k) for n, k in (  # the safari's, without the race's stop boards
                                ("*bush*", "bush"), ("plantspike*", "flower"), ("fred", "flower"), ("fpurp", "flower"), ("palmleaf", "leaf"),
                                ("safsign*", "sign"), ("sign[0-9]*", "sign"), ("wardensign*", "sign"), ("electricfencesign*", "sign"), ("hitsignexplan", "sign"))))
# Its blend was dressed before the safari's trees, palms, drips and vines were: those cards stay the game's.
LEVELS["rcsafari"]["rules"] = [(p, r) for p, r in LEVELS["rcsafari"]["rules"] if r not in ("tree", "palm", "drip", "vine")]
LEVELS["rcsafari"].pop("trees", None)
LEVELS["rcicedome"] = _bonus("icedome", "rcicedome", 27, ("hero", "sweep-0", "sweep-1", "sweep-2"), hub=(-68.0, -53.0, 64.0, 39.0),
                             first=[(f"rcicedome/textures/{p}", "gameplay") for p in _RACE_SIGNS])
LEVELS["vrmuseum"] = _bonus("museum", "vrmuseum", 21, ("hero", "sweep-0", "sweep-1"), hub=(-14.0, -32.0, 20.0, 32.0),
                            first=[(f"vrmuseum/textures/{p}", "gameplay") for p in _RACE_SIGNS],
                            lamps=dict(DEPT_LAMPS, extra=room_lamps(((-3300, -7800, 4800, 7800, -2400, 2, 4),), 1400, 13.0, "#ffd9a8", 1.8)))
LEVELS["vrdeptstr"] = _bonus("deptstr", "vrdeptstr", 23, ("hero", "sweep-0", "sweep-1"), hub=(-52.0, -38.0, 121.0, 52.0),
                             first=[(f"vrdeptstr/textures/{p}", "gameplay") for p in _RACE_SIGNS])
LEVELS["deaqua"] = _bonus("aqua", "deaqua", 24, ("hero", "sweep-0", "sweep-1", "sweep-2"), hub=(-93.0, -87.0, 93.0, 87.0),
                          first=[(f"deaqua/textures/{p}", "gameplay") for p in _RACE_SIGNS + ("sign*",)])
LEVELS["deaqua"]["detail"] += [("deaqua/textures/wash*", "d_gloss")]

# ---- detasmania (scene 26): Tasmania under a blood-red spooky sky, smashing crates. No story twin: the Taz hub's rock and bark
# over its own painted ground, lit warm-red from its painted sky.
DETAS_RULES = [("resobjs/*", "gameplay"), ("detasmania/extras/*", "gameplay")] + [(f"detasmania/textures/{p}", "gameplay") for p in _RACE_SIGNS] + [
    ("detasmania/textures/poof*", "ground"), ("detasmania/textures/mountaincloud*", "lit"), ("detasmania/skybox/*", "sky"), ("resTex/shadowsub", "hide")]
DETAS_DETAIL = [(f"detasmania/textures/{p}", m) for p, m in (
    ("spookyrock*", "d_cliff"), ("tazvolc*", "d_cliff"), ("loggin*", "d_bark"), ("oldwood*", "d_bark"), ("gh_*wood*", "d_bark"), ("tazwood*", "d_bark"),
    ("saloonvara*", "d_bark"), ("spookytrack*", "d_bark"), ("gh_roof*", "d_stone"), ("ghwallpaper*", "d_stone"), ("grave*", "d_stone"))]
DETAS_LOOK = dict(
    sun=dict(sun_azimuth=200.0, sun_elevation=38.0, sun_strength=3.4, sun_color="#ffc8a8"),
    grade=dict(exposure=0.35, look="AgX - Punchy", saturation=1.2, bloom=0.5, fog=0.06, fog_start=60.0, fog_depth=300.0, ambient_strength=1.0),
    sky=dict(zenith="#600010", horizon="#ff3020", horizon_warm="#ff8060", sky_strength=1.0, cloud_white=0.6, ambient="#e0b0b8"), cliff=dict())
LEVELS["detasmania"] = dict(scene=26, pak="detasmania", blend="westhub/bonus/s26/detasmania.blend", out="westhub/bonus/s26/pass1", rules=DETAS_RULES,
                            hand=TAZHUB_HAND, look=DETAS_LOOK, hdri=None, hdri_rotation=0.0, hub=(-40.0, -20.0, 41.0, 63.0), sky_panels=True, night_sky=False,
                            clutter_opts=dict(leaves=0.0, pebbles=4.0, stones=0.6), grass_min=2.0, island_boxes=True,
                            captures=tuple(f"westhub/bonus/s26/world-{c}.bin" for c in ("hero", "sweep-0", "sweep-1", "sweep-2")),
                            materials=tuple(TAZHUB_TILES) + ("flat",), tiles=TAZHUB_TILES, detail=DETAS_DETAIL, binds={"ground": (("d_stone", 4, -1.0, 0.0),)},
                            fog_color="#a03030", ground_tint=(0.8, 0.5, 0.5), sky_gain=1.1, char_keep=1.0)  # the werewolf costume's pale blue went grey under the red light
LEVELS["deconstruct"] = _bonus("contruct", "deconstruct", 25, ("hero", "sweep-0", "sweep-1", "sweep-2"), hub=(-80.0, -63.0, 108.0, 63.0),
                               first=[(f"deconstruct/textures/{p}", "gameplay") for p in _RACE_SIGNS])
LEVELS["deconstruct"]["glow"] += [("deconstruct/textures/lighthalo01", 1.6, None)]
# Brighter than the tower, still night: at the tower's settings Taz read as a dark shape among the crates.
LEVELS["deconstruct"].update(look=dict(CONS_LOOK, grade=dict(CONS_LOOK["grade"], exposure=0.63, ambient_strength=0.676)), char_fill=(0.8, 0.867, 1.067))
LEVELS["continue"] = dict(scene=31, pak="continue", blend="screens2/capture/continue.blend", out="screens2/continue/pass1", rules=CONT_RULES, hand=CONT_HAND,
                          look=CONT_LOOK, hdri=None, hdri_rotation=0.0, hub=(291.0, 293.0, 308.5, 307.0), game_sky=True, clutter=False, island_boxes=True, grass_min=2.0,
                          captures=("screens2/capture/continue-wb.bin",), materials=tuple(CONT_TILES) + ("flat",), tiles=CONT_TILES,
                          detail=CONT_DETAIL, lamps=dict(DEPT_LAMPS, extra=((299.6, 299.4, 308.0, 12.0, "#ffe8c8", 8.0, 0.72),)),
                          char_fill=(0.2, 0.18, 0.3), char_keep=1.0)
# Reimagined 3D in place of card clusters (flatscan proofs): firs for the tiered tree cards, icicles under the snow ledges.
LEVELS["icedome"]["clusters"] = ((tuple(f"icedome/textures/{n}" for n in ("snowxmas0[1-7]", "purptree0[1-4]", "bluetree0[1-5]")), "pine"),
                                 (("icedome/textures/frozentreats2", "icedome/textures/frozentreats04"), "icicles"))
# The same firs and icicles where the race and the zoo hub's ice gate use that paint (user, 2026-11-25: "they should go to other levels too").
LEVELS["rcicedome"]["clusters"] = tuple((tuple(p.replace("icedome/", "rcicedome/", 1) for p in pats), kind) for pats, kind in LEVELS["icedome"]["clusters"])
LEVELS["zoohub"]["clusters"] = ((("zoohub/textures/snowxmas0[1-7]",), "pine"),)
# Moat bed readable through the water, ice with more grain and relief, a warm fill so Taz's back isn't a dark disc against the sun.
LEVELS["zoohub"].update(water_clarity=0.92, tints={"water_bed": (1.3, 1.1, 0.85)}, char_fill=(0.22, 0.2, 0.2),
                        tiles=dict(ZOO_TILES, d_ice=dict(ZOO_TILES["d_ice"], detail=0.3, normal=0.9),
                                   d_paver=dict(made="painted_metal", period=1.0, px=1024, detail=0.45, triplanar=True, rough=0.86, normal=0.9)),
                        moat_underfill=(
                            ((-220, -4410, -1000), (1200, -4395, -1000), (1760, -4400, -1000), (2340, -4390, -1000)),
                            ((-220, -4400, -400), (1200, -4380, -400), (1760, -4360, -400), (2340, -4340, -400)),
                            ((-220, -4395, 380), (1200, -4375, 380), (1760, -4160, 380), (2340, -4075, 380)),
                            ((-220, -4390, 650), (1200, -4375, 650), (1760, -4210, 650), (2340, -4180, 650)),
                            ((-220, -4390, 1380), (1200, -4310, 1380), (1760, -4110, 1380), (2340, -4260, 1380)),
                        ))
# The menu's right-hand lawn is flat two-tone paint the ground rule missed: lawn material and grass like the left one.
LEVELS["frontend"]["rules"] += [("frontend/textures/grass_new*", "ground"), ("frontend/textures/tazfern05*", "ground")]
LEVELS["aqua"].update(buildings=dict(lagoon_castle={}), rebuilt=("aqua/textures/aquasandcas",),
                       rebuilt_regions={"aqua/textures/aquasandcas2": dict(bounds=((13800, -2400, -9500), (17400, 1450, -5000)))})
LEVELS["aqua"]["rules"] = AQUA_RULES + [("aqua/textures/bigtazleaf", "palm")]
LEVELS["aqua"]["materials"] += ("flat_wind",)

# Reimagined 3D in place of flat cards: the safari's spiky star plants and zigzag roof fringes, city boss's red truss and mesh tube panels,
# and the Disco Volcano's walkway edge with lit channels where the paint had see-through slots.
LEVELS["safari"]["card_models"] = tuple(x for x in LEVELS["safari"]["card_models"] if "plantspike" not in x[0])
LEVELS["safari"]["hang_skirts"] = {"safari/textures/safarifringe03": ("safari/textures/pestsaf04", "9c20e0"),
                                   "safari/textures/safarifringe04": ("safari/textures/pestsaf05", "448fda")}
LEVELS["safari"]["rounded_hang"] = ("safari/textures/safarifringe03",)
LEVELS["safari"]["clusters"] = ((("safari/textures/plantspike*",), "spike"), (("safari/textures/safarifringe0[34]",), "hang"))
# The race's copy was made before the story level's hanging skirts were added; cover all four colours.
LEVELS["rcsafari"]["hang_skirts"] = {"rcsafari/textures/safarifringe": ("rcsafari/textures/*", "009410"),
                                     "rcsafari/textures/safarifringe02": ("rcsafari/textures/*", "6bce08"),
                                     "rcsafari/textures/safarifringe03": ("rcsafari/textures/pestsaf04", "9c21de"),
                                     "rcsafari/textures/safarifringe04": ("rcsafari/textures/*", "428cd6")}
LEVELS["rcsafari"]["rounded_hang"] = ("rcsafari/textures/safarifringe03",)
LEVELS["rcsafari"]["clusters"] = ((("rcsafari/textures/safarifringe*",), "hang"),)
LEVELS["rcsafari"]["paint_lawns"] = {p.replace("safari/", "rcsafari/", 1): c for p, c in LEVELS["safari"]["paint_lawns"].items()}
LEVELS["detasmania"]["rules"] = [("detasmania/textures/poof0[67]", "lit")] + LEVELS["detasmania"]["rules"]
LEVELS["detasmania"]["hang_skirts"] = {"detasmania/textures/poof06": ("detasmania/textures/poof0[0-5]", "c6ceff"),
                                       "detasmania/textures/poof07": ("detasmania/textures/poof0[0-5]", "525ae7")}
LEVELS["detasmania"]["clusters"] = ((("detasmania/textures/poof0[67]",), "hang"),)
LEVELS["zooboss"]["rules"] = [("zooboss/textures/grassy", "drip")] + LEVELS["zooboss"]["rules"]
LEVELS["zooboss"]["materials"] += ("ivy",)
# Green paint on lower cliffs and island sides is separate from the already modelled cliff-top sod lips.
_MOSS_PAINT = ("tazunder*", "tazwall0[478]", "tazwall1[012]", "tazvolc1[012]a", "rock_big*")
LEVELS["tazhub"]["paint_moss"] = {"tazhub/textures/" + p: None for p in _MOSS_PAINT}
LEVELS["tazhub"]["paint_moss"]["tazhub/textures/tazwall04a"] = "tazhub/textures/tazwall04"  # its replacement rock paint has a lower tuft
LEVELS["frontend"]["paint_moss"] = {"frontend/textures/" + p: None for p in _MOSS_PAINT + ("tazwall0[1-6]a",)}
LEVELS["cityboss"]["card_models"] = (("cityboss/textures/cbfloodstand", "iron"),)
LEVELS["cityboss"]["clusters"] = ((("cityboss/textures/metalballtubes*",), "grille"),)
LEVELS["cityboss"]["card_paint"] = True  # panels and truss in the colours the game draws the cards in: deep blue, violet, gold
LEVELS["tazboss1"]["clusters"] = ((("tazboss1/textures/walkway02",), "lip"),)
# Grand Canyon's painted planks and guard rails (pestwest) as real boards, posts and bolted steel beams; out of the rock
# relief, which gave them a crumpled rock skin and drew its invisible walls as solid sheets.
LEVELS["grandc"]["card_models"] += (("grandc/textures/pestwest04", "boards"), ("grandc/textures/pestwest05", "guardrail"))
LEVELS["grandc"].update(board_tint=(1.0, 1.0, 1.0), board_detail="d_plank")
# The construction site's painted picket fences as real pickets and rails, each picket in its own paint.
LEVELS["contruct"]["card_models"] = (("contruct/textures/fencesteel*", "pickets"), ("contruct_ecs/fencesteel3", "pickets"))

# The title screen's island (user, 2026-11-27: the land strip, the tree-base greenery and the flowers "don't look remastered"):
# the Taz hub's rock and bark, its 3D flowers and leaves, the two-tone zigzag lawn paint as lawn, and a grassy sod lip on the zigzag rim.
_F = lambda rules: [(p.replace("tazhub/", "frontend/", 1), r) for p, r in rules]
LEVELS["frontend"].update(tiles=TAZHUB_TILES, detail=_F(TAZHUB_DETAIL) + [("frontend/textures/pestfront01", "d_cliff")], materials=tuple(TAZHUB_TILES) + LEVELS["frontend"]["materials"],
                          card_models=(("frontend/textures/fgre", "flower"), ("frontend/textures/safarifruitree12", "leaf")),
                          rebuilt=tuple("frontend/textures/" + n for n in ("pestfront02", "tv02", "tv02a", "tv03", "tv04")), bank="frontend/textures/pestfront01", treehouse_floor=2150)
LEVELS["frontend"]["rules"] = LEVELS["frontend"]["rules"][:1] + [("frontend/textures/tazfern0[2346]*", "lawn")] + LEVELS["frontend"]["rules"][1:]

# The title island's two trees (user, 2026-11-28: "the trees look weird", grass on top): their layered canopies had been ruled lawn and
# ground, so they drew as turf mounds with grass. Built as trees like the zoo's; the fruit texture is only on a tree, so it names them.
# Poster paint is held here, and the tone curve's desaturation turned its orange salmon; held whites fed the bloom until the clock went white.
LEVELS["frontend"].update(out="menufix/pass1", desaturate=0.0,
                          trees=("frontend/textures/safarifruitree12",) + tuple(f"frontend/textures/{n}" for n in ("tazwood0[23]a", "tazfern05*", "tazfern02")),
                          materials=LEVELS["frontend"]["materials"] + ("bark", "leaves", "leaf_core"),
                          card_models=(("frontend/textures/fgre", "flower"),),
                          # The original tree-house canopy shares paints with the lawns below it.
                          crowns=("frontend/textures/tazfern02", "frontend/textures/tazfern02a"), tree_spread=0.88,
                          rebuilt_regions={f"frontend/textures/{n}": dict(bounds=((3562.5, 2175, -1900), (8250, 5200, 2137.5)), whole_faces=True)
                                           for n in ("tazfern02", "tazfern02a")},
                          # Taz keeps his paint under a warm fill (the sky's blue ambient greyed his cream); the water is the poster's saturated blue;
                          # half the light shades the paint itself, so the white fridge is not full white inside the igloo
                          char_keep=1.0, char_fill=(0.34, 0.26, 0.14), water_color="#1450e6", water_clarity=0.45, hold_shade=0.5,
                          tints=dict(LEVELS["frontend"]["tints"], leaves=(1.25, 1.6, 0.8), leaf_core=(1.25, 1.6, 0.8)))
# The three save booths have black vertex paint even on textured walls.
LEVELS["frontend"]["booth_floor"] = ((-4300, -310, 500), (-2900, -295, 1500))
for _wall in ("ruin03", "ruin05", "tempwall"):
    LEVELS["frontend"]["rebuilt_regions"]["frontend/textures/" + _wall] = dict(
        bounds=((-4400, -550, 0), (-2000, 550, 1900)), fill=(0.68, 0.53, 0.66))
LEVELS["frontend"]["look"]["grade"]["bloom"] = 0.0
LEVELS["zoohub"].update(buildings=ZOO_BUILDINGS, rebuilt=ZOO_REBUILT, rebuilt_keep=ZOO_REBUILT_KEEP, fruit_trees=ZOO_FRUIT_TREES, paving=ZOO_PAVING,
                        solid_trees=ZOO_SOLID_TREES)

# Clear the painted teeth at the ground-level joins. The solid path surfaces and decorative trim use their own rules.
for _level, _kind, _names in (
    ("zoohub", "grass", ("zoohubpath", "zoohubpath6", "zoopathjoiner", "hubpath02")),
    ("tazhub", "grass", ("tazfern08", "tazfern08a", "tazfern08b", "tazfern09")),
    ("safari", "grass", ("pestsaf06", "grassedge2", "grassedge4", "grassjoiner3", "grassjoiner4")),
    ("rcsafari", "grass", ("pestsaf06", "grassedge2", "grassedge4", "grassjoiner3", "grassjoiner4")),
    ("icedome", "snow", ("snowentrance01", "snowentrance02") + tuple("snowturf" + n for n in ("01", "02", "09c", "16", "25", "31", "34", "40", "43", "44", "46"))),
    ("rcicedome", "snow", tuple("snowturf" + n for n in ("01", "02", "09c", "16", "25", "31", "34", "40", "43", "44", "46"))),
    ("aqua", "cap", ("orangeyelledge07", "orangeyelledge08", "orangeyelledge09")),
):
    LEVELS[_level]["painted_edges"] = {f"{_level}/textures/{n}": _kind for n in _names}

# Roof paint stays on the raised courses, including the original worn edges and nail marks.
LEVELS["westhub"]["roof_courses"] = {f"westhub/textures/{name}": (columns, 1, 23.0) for name, columns in (
    ("spookhouse_newroof", 5), ("spookhouse_newroof__top", 5), ("spookhouse_roof_tile", 1))}
LEVELS["ghost"]["roof_courses"] = {f"ghost/textures/{name}": (columns, rows, rise) for name, columns, rows, rise in (
    ("bh_slates", 1, 1, 26.0), ("bh_slates4", 2, 1, 23.0), ("tumbleweedroof", 1, 4, 18.0))}

for _level in ("tazhub", "frontend", "rcsafari", "detasmania"):
    _cfg = LEVELS[_level]
    _cfg["tiles"] = dict(_cfg["tiles"], d_moss=dict(made="turf", period=0.65, px=512, detail=0.5, triplanar=True, two_sided=True, rough=0.94, normal=0.55))
    _cfg["materials"] = _cfg["materials"] + ("d_moss",)
for _level in ("safari", "rcsafari"):
    _cfg = LEVELS[_level]
    _cfg["tiles"] = dict(_cfg["tiles"], moss_cushion=dict(made="turf", period=0.32, px=512, detail=0.75, triplanar=True, two_sided=True, rough=0.96, normal=0.9))
    _cfg["materials"] = _cfg["materials"] + ("moss_cushion",)
# A stone roof over the Zooney Tunes entrance hall: the open portals showed sky between the arches.
for _level in ("safari", "rcsafari"):
    LEVELS[_level]["buildings"] = dict(LEVELS[_level].get("buildings") or {}, safari_temple_roof={})

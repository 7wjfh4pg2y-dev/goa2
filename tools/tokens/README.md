# Token art (Pyro, the Turret, ...)

A piece is sculpted in Blender, then drawn in 2D from the sculpt's layers (colour, light, normals, depth, ids).

    python3.13 -m venv v && v/bin/pip install bpy numpy pillow OpenEXR opencv-python-headless scipy
    v/bin/python shot.py mside 1600 8      # Pyro's scenes: crest, side, mside (shot2.py: tside, tfront, twhole; shot3.py: mskull, msign, mbomb = Min's face-down mine; shot5.py: marm, mboom = Blast, mdaisy, mfizz = Dud; shot6.py: gdeath, gholy = Grenade, gsmoke, gvanish = Smoke Bomb, all four turned down; ncomet, niron, nserp, nshh turned down too: they left the family; shot7.py: kskull, kpetal = Grenade, kvent, kspill = Smoke Bomb, too plain; shot8.py: xdeath = Grenade, xsmoke = Smoke Bomb, at Pyro's level of detail; shot9.py + nat.py: xtree = Tree, xrock = Rock, xice = Ice, then `badge.py` prints the -1 hourglass on it; shot10.py + trees.py: xpalm, xsprout, xwalk = three Trees for Wuk, turned down (smooth separate tubes read as plastic); shot11.py + wood.py: xa, xb, xc = the Trees again, turned down; shot12.py + six.py: xg guardian, xp pine, xw blossom, xo baobab, xr blood oak, xf fist = six more)
    v/bin/python styles.py manga mside     # -> full-manga-mside.png (also: glass crest|side)

- `lib.py` sculpting + render helpers · `model.py` Pyro's parts · `tur.py` the Turret's parts · `s_*.py` one scene each
- `ink.py` the plain inked look · `styles.py` manga and stained glass (backgrounds per scene in `PAL`) · `comp*.py` the hex frame for previews
- **The family look (check every new token beside the approved ones):** a real, built object (iron, brass, rivets, straps), never a cartoon character with a face; seen three-quarter from slightly above, sitting on the dirt; a jagged dotted comic burst with a white keyline; clean metal; smoke = a few round puffs like the Dud's.
- `paint2d.py` hand-drawn layers (flames, smoke, cracks, faces) over or behind the sculpt, for the `n…` scenes: faces and smoke look far better drawn than sculpted.
- In the game: crop the middle 140/176 of the picture, 480 px webp, into `src/lib/images/companions/`, and list it in `src/lib/board/compArt.ts` (`COMP_ART` by letter, `TOKEN_ART` by token name).
- Chosen: Pyro = manga `mside`; the Turret = manga `twhole`; the Blast = manga `marm`, the Dud = manga `mfizz`, the Grenade = manga `xdeath`, the Smoke Bomb = manga `xsmoke`, Wuk's Tree = manga `xr` (the blood oak), Mrak's Rock = manga `x8` (the redrawn stone fist: `rk.sh 1500 x8`; `hand.py` = the hand's joints, `carve.py` = chiselling, `rocks.py` = broken stone; `x1`–`x7` = the ideas not used), Tali's Ice = `xz6` (the rune wall: `wz.sh 1500 640 40 xz6`). See-through things are a true render first (`real.py`: glass, absorption, a light card behind the wall → `b-<scene>.png`), then `styles.py` lays that down in brush-sized tones and inks it like the rest; Min's face-down mine = manga `msign` with `SKULL=A` (the default; B howler, C troublemaker; the painted cloud is `decal.py`).

- **Material names:** Blender renames a repeated name (`smoke` -> `smoke.001`) and the painter then misses it: give a new material a name `bd.py` / `tur.py` do not use yet.
- **Wood and other grown things (`wood.py`):** melt every limb into ONE mesh with carved bark (separate tubes each get an outline and look like sausages); ink the grooves from the depth, not with contour hatching; crowns are one mesh of real leaves.
- **Work in rounds:** render, open it beside the card art and an approved token, list what is wrong, fix, at least four times, before showing it.

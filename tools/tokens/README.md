# Token art (Pyro, the Turret, ...)

A piece is sculpted in Blender, then drawn in 2D from the sculpt's layers (colour, light, normals, depth, ids).

    python3.13 -m venv v && v/bin/pip install bpy numpy pillow OpenEXR opencv-python-headless scipy
    v/bin/python shot.py mside 1600 8      # Pyro's scenes: crest, side, mside (shot2.py: tside, tfront, twhole; shot3.py: mskull, msign, mbomb = Min's face-down mine; shot5.py: marm, mboom = Blast, mdaisy, mfizz = Dud; shot6.py: gdeath, gholy = Grenade, gsmoke, gvanish = Smoke Bomb, all four turned down; ncomet, niron = Grenade, nserp, nshh = Smoke Bomb)
    v/bin/python styles.py manga mside     # -> full-manga-mside.png (also: glass crest|side)

- `lib.py` sculpting + render helpers · `model.py` Pyro's parts · `tur.py` the Turret's parts · `s_*.py` one scene each
- `ink.py` the plain inked look · `styles.py` manga and stained glass (backgrounds per scene in `PAL`) · `comp*.py` the hex frame for previews
- `paint2d.py` hand-drawn layers (flames, smoke, cracks, faces) over or behind the sculpt, for the `n…` scenes: faces and smoke look far better drawn than sculpted.
- In the game: crop the middle 140/176 of the picture, 480 px webp, into `src/lib/images/companions/`, and list it in `src/lib/board/compArt.ts` (`COMP_ART` by letter, `TOKEN_ART` by token name).
- Chosen: Pyro = manga `mside`; the Turret = manga `twhole`; the Blast = manga `marm`, the Dud = manga `mfizz`; Min's face-down mine = manga `msign` with `SKULL=A` (the default; B howler, C troublemaker; the painted cloud is `decal.py`).

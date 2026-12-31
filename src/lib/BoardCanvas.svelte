<script lang="ts">
	import { onMount, onDestroy, type Snippet } from 'svelte';
	import Ocean from '$lib/board/Ocean.svelte';
	import { paintSea, seaPatterns } from '$lib/board/seaPaint';
	import IslandLayer from '$lib/board/IslandLayer.svelte';
	import InkLayer from '$lib/board/InkLayer.svelte';
	import DoodleLayer from '$lib/board/DoodleLayer.svelte';
	import SpawnMark from '$lib/board/SpawnMark.svelte';
	import SwordBadge from '$lib/board/SwordBadge.svelte';
	import CalcBubble from '$lib/board/CalcBubble.svelte';
	import { PIP_HUE, type CalcLine } from '$lib/attackValue';
	import PieceDefs from '$lib/board/PieceDefs.svelte';
	import HeroToken from '$lib/board/HeroToken.svelte';
	import KitToken from '$lib/board/KitToken.svelte';
	import InkDefs from '$lib/board/InkDefs.svelte';
	import InkHero from '$lib/board/InkHero.svelte';
	import InkKit from '$lib/board/InkKit.svelte';
	import { tokenImg } from '$lib/board/tokenArt';
	import { MARKER_ART } from '$lib/board/compArt';
	import { withObstacles, outlineLoops, loopsPath } from '$lib/board/hexgeo';
	import { zoneTable } from '$lib/zones';

	// A reusable renderer for a painted hex map (the "3D" board). Supports
	// pan / zoom (in and out) / rotate as a purely local view transform, applied
	// as an SVG matrix so piece dragging stays accurate under any transform.
	export let map: {
		cells?: Record<string, string>;
		meta?: Record<string, { m: string; dir: number }>;
		scatter?: Record<string, string>;
		grid?: { size?: number };
		name?: string;
		ground?: Record<string, string>;
		zones?: Record<string, string>;
	} = {};
	export let interactive = true;
	/** may a finger drag a piece off its hex? false = touch drags pan the board; pieces move by carry() (Move) + a tap. Mouse drags always work. */
	export let touchDrag = true;
	export let rotation = 0; // base orientation in degrees (e.g. 180 so your base sits at the bottom)

	export let pieces: Array<{ id: string; hex: string; team: string; role?: string; label?: string; color?: string; token?: string; sym?: string; hero?: string; face?: number; letter?: string;
		attachTo?: string; mine?: 'down' | 'up'; peek?: string; immune?: boolean; guard?: string; locked?: boolean; name?: string; nameColor?: string; faded?: boolean; hidden?: boolean }> = [];
	// holding something to place (minion / token): every tap reports its hex, pieces
	// aren't picked up, and a hex with a hero on it is still a valid target
	export let placing = false;
	// temporary area-effect radii: every hex within r of a hero, in that player's colour
	export let areas: Array<{ hex: string; r: number; color: string; hexes?: string[]; alpha?: number }> = []; // hexes = a set of hexes instead of a radius; alpha = fill strength (.2)
	// single hexes to act on (spawn points, minions to remove, where a stray goes, tokens to clear): a spirit swirl
	// round each, in its colour (the `.marks` layer: html spans turning on the GPU, like the minion rims)
	// (the team picks the colours: Titans deep blue with light blue, Atlanteans deep red with pale yellow; `picked` = ticked)
	export let marks: Array<{ hex: string; team?: string; picked?: boolean; color?: string }> = [];
	/** the swirl itself (each player's own Effects → Wisps); off = the hex still glows, nothing turns */
	export let wisps = true;
	// something being placed from outside (minion spawn / shelf token), drawn as the ghost
	export let placeGhost: (typeof pieces)[number] | null = null;
	// the highlight colour for the hex under a held object (the viewer's chosen colour)
	export let holdColor = '#fde047';
	// placing, but released off the board → put it back (cancel)
	export let onCancelPlace: (() => void) | null = null;
	export let onMovePiece: ((id: string, hex: string) => void) | null = null;
	export let onSelect: (id: string | null) => void = () => {};
	// tap on an empty hex (no piece under the cursor, nothing carried) — used by
	// placement modes such as spawning a minion where you click.
	export let onHex: ((hex: string) => void) | null = null;
	// pings: rings on a hex in the pinger's colour. Alt+click (desktop) or a long press (touch)
	// pings straight away; with `pingArmed` the next tap pings (off the board = cancel)
	export let pings: Array<{ id: string; hex: string; color: string }> = [];
	export let onPing: ((hex: string | null) => void) | null = null;
	export let pingArmed = false;
	// hexes that hold a team's throne (gear/star) — drawn on top of the base tile
	export let thrones: Array<{ hex: string; team: string }> = [];
	// 'classic' = the flat tiles; 'island' = the island drawn from the map data, in a moving sea
	export let look: 'classic' | 'island' = 'classic';
	/** a retheme of this map (board/rethemes.ts) picked by this player — it replaces the look ('ink' = InkLayer on paper) */
	export let theme: string | null = null;
	// island look: the zone (zones.ts name, e.g. 'Center') to light up as the battle zone
	export let glowZone: string | null = null;
	/** the current battle zone: its minion spawn points get their corner brackets (null = none) */
	export let activeZone: string | null = null;
	// island look: a still sea (no animation)
	export let seaStill = false;
	// the board's moving effects — the sea, the minions' turning rims, the battle zone's pulse — all at once…
	export let effects = true;
	// …or one by one (each player's own choice in the game: boardPrefs)
	export let sea = true;
	export let rims = true;
	/** Screen space the HUD covers (css px from each edge). The island's resting view — the one `reset()` returns
	 *  to — is fitted into what is left, while the sea still fills the whole box. null = fit the whole box. */
	/** small floating shields over pieces (the minion modifiers on a defence while an attack is on): ±1 over each
	 *  minion that counts, the total over the defender; upright whatever the board's turn, above the pieces */
	/** a two-finger pinch never zooms (the phone's zoom lock — the wheel's buttons still do) */
	export let zoomLock = false;
	// the sum behind a sword / shield number (hover or tap shows it in a bubble)
	type Calc = { title: string; lines: CalcLine[]; total: string; note?: string; tone: 'atk' | 'def' };
	/** the attacker's raised sword (attack value, items added in; `pip` = the item gem's card colour) */
	export let swords: Array<{ id: string; total: number; pip?: string; calc: Calc }> = [];
	export let badges: Array<{ id: string; text: string; tone: 'up' | 'down' | 'even' | 'ghost'; total?: boolean; pip?: string; calc?: Calc }> = []; // ghost = would count (Razzle's Crowd Control before the silver is played)
	export let inset: { t: number; b: number; l?: number; r?: number } | null = null;
	/** extra drawings in board units (the openings' marks): `under` the pieces, `over` them; never hit-tested.
	 *  They get the hex centre function, the hex size and the board's turn (to keep text upright). */
	type BoardCtx = { at: (hex: string) => { x: number; y: number }; size: number; rot: number };
	export let under: Snippet<[BoardCtx]> | undefined = undefined;
	export let over: Snippet<[BoardCtx]> | undefined = undefined;

	const SQRT3 = Math.sqrt(3);
	const tileSprites = import.meta.glob('./images/tiles/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	const minionSprites = import.meta.glob('./images/minions/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	// a minion piece = the drawn token from MinionDefs (`#mn-token-<team>-<role>`, radius 100)
	// `part`: 'top' = face + emblem (its rim turns in the `.rims` layer), 'rim' = that rim, 'token' = the whole piece, still
	// (the Ink & wash retheme has its own ink stamps: `#ik-mn-…` from InkDefs)
	const minionRef = (team: string, role?: string, part: 'top' | 'rim' | 'token' = 'top', ink = false) =>
		`#${ink ? 'ik-mn' : 'mn'}-${part}-${team === 'blue' ? 'blue' : 'orange'}-${role === 'ranged' || role === 'heavy' ? role : 'melee'}`;

	// Every game update hands us the map again (a new object off the wire, or the same one re-passed) and the legacy
	// `$:` rules treat any object as changed — the whole island (coast, tiles, scenery: thousands of shapes) used to be
	// worked out again on EVERY update, ~20 ms a time on a desktop, far more on a phone. So the map only counts as new
	// when its CONTENT changed; everything drawn from it reads `mapG`. (`seen` is a plain object: not tracked.)
	const NONE: Record<string, string> = {};
	const seen = { m: null as unknown, sig: '', th: '' };
	let mapG = map;
	$: if (map !== seen.m) { seen.m = map; const sig = JSON.stringify(map); if (sig !== seen.sig) { seen.sig = sig; mapG = map; } }
	$: cells = mapG.cells ?? {};
	$: meta = mapG.meta ?? {};
	$: size = mapG.grid?.size ?? 60;
	$: mapScatter = mapG.scatter ?? NONE;
	$: mapGround = mapG.ground ?? NONE;
	let throneAt: Record<string, string> = {};
	$: { const k = thrones.map((t) => t.hex + t.team).join(); if (k !== seen.th) { seen.th = k; throneAt = Object.fromEntries(thrones.map((t) => [t.hex, t.team])); } }
	const throneTile = (team: string) => tileSprites[`./images/tiles/${team === 'orange' ? 'baseOrangeSpawn' : 'baseBlueSpawn'}.png`];

	// each team's minion facing = the direction its spawn hexes point on the map
	// (dominant meta.dir among that team's spawn cells). Minions — including ones
	// spawned from the HUD — always face this way, matching the spawn points.
	$: teamSpawnDir = (() => {
		const acc: Record<string, Record<number, number>> = { orange: {}, blue: {} };
		for (const id in cells) {
			const team = cells[id] === 'spawnOrange' ? 'orange' : cells[id] === 'spawnBlue' ? 'blue' : null;
			if (!team) continue;
			const d = meta[id]?.dir ?? 0;
			acc[team][d] = (acc[team][d] ?? 0) + 1;
		}
		const dom = (o: Record<number, number>) => { let bd = 0, bc = -1; for (const k in o) if (o[k] > bc) { bc = o[k]; bd = +k; } return bd; };
		return { orange: dom(acc.orange), blue: dom(acc.blue) } as Record<string, number>;
	})();
	// board-space rotation for a minion so it matches its team's spawn tiles.
	// (rotEff undoes the piece group's counter-rotation, keeping it map-relative,
	// so minions TURN WITH THE MAP.) rot/dirs are passed in from the template so
	// Svelte re-renders when the view rotates — reading them inside the function
	// isn't tracked, which left minions frozen on screen while the board turned.
	function minionRot(p: { team: string; role?: string }, cx: number, cy: number, rot: number, dirs: Record<string, number>): string | undefined {
		if (!p.role) return undefined;
		const deg = rot + (dirs[p.team] ?? 0) * 60;
		return deg ? `rotate(${deg} ${cx} ${cy})` : undefined;
	}

	// fan out pieces that share a hex so each stays individually grabbable
	$: pieceOffset = (() => {
		const groups: Record<string, string[]> = {};
		for (const p of pieces) if (!p.attachTo) (groups[p.hex] ??= []).push(p.id);
		const off: Record<string, { x: number; y: number }> = {};
		for (const hex in groups) {
			const ids = groups[hex], n = ids.length;
			ids.forEach((id, i) => {
				if (n === 1) { off[id] = { x: 0, y: 0 }; return; }
				const ang = (i / n) * Math.PI * 2 - Math.PI / 2, rad = size * (n > 4 ? 0.5 : 0.4);
				off[id] = { x: Math.cos(ang) * rad, y: Math.sin(ang) * rad };
			});
		}
		return off;
	})();

	// Razzle's shell game: her tokens on the board trade places in pairs (shuffle()); the swaps always add up to where
	// they began, so the board ends exactly as it was. While it runs her real pieces stay put, hidden (`shufHide`), and
	// copies fly the swaps in the `.shufl` html layer — each copy one transform animation over the whole path, worked out
	// up front (the GPU's job). Moving the pieces inside the board svg frame by frame re-painted and re-layered that svg
	// every frame: ~135 ms of main-thread work a second while she shuffled.
	type ShufFly = { id: string; home: { x: number; y: number }; frames: Keyframe[]; dur: number; run: number };
	let shufList: ShufFly[] = [];
	let shufHide: string[] = [];
	let shufT: ReturnType<typeof setTimeout> | null = null;
	let shufRun = 0;
	/** Shuffle these pieces like cups on a table; returns how long it runs (ms), 0 if fewer than two are on the board. */
	export function shuffle(ids: string[], swapMs = 270): number {
		const toks = ids.map((id) => pieces.find((q) => q.id === id && !q.attachTo)).filter((p): p is NonNullable<typeof p> => !!p);
		const n = toks.length;
		if (n < 2 || !fit || typeof document === 'undefined') return 0;
		const home = toks.map((p) => { const b = centerOf(p.hex), o = pieceOffset[p.id] ?? { x: 0, y: 0 }; return { x: b.x + o.x, y: b.y + o.y }; });
		// slot[i] = the home slot token i stands on; three random swaps, then the swaps that bring everyone home
		const slot = toks.map((_, i) => i), at = (k: number) => slot.indexOf(k);
		const swaps: [number, number][] = [];
		const swap = (a: number, b: number) => { const i = at(a), j = at(b); slot[i] = b; slot[j] = a; swaps.push([a, b]); };
		let last = '';
		for (let k = 0; k < 3; k++) {
			let a = 0, b = 0, key = '';
			do { a = Math.floor(Math.random() * n); b = Math.floor(Math.random() * (n - 1)); if (b >= a) b++; key = [a, b].sort().join(); } while (n > 2 && key === last);
			last = key; swap(a, b);
		}
		for (let i = 0; i < n; i++) while (slot[i] !== i) swap(i, slot[i]);
		const total = swaps.length * swapMs, k = fit.s;
		const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
		// each token's path, sampled 18 times a swap (in board units, relative to its home), as keyframes in layer px
		const STEPS = 18;
		const frames: Keyframe[][] = toks.map(() => []);
		const where = toks.map((_, i) => i);
		swaps.forEach(([a, b], s) => {
			for (let q = s ? 1 : 0; q <= STEPS; q++) {
				const t = ease(q / STEPS), off = (s + q / STEPS) / swaps.length;
				toks.forEach((_, i) => {
					const w = where[i]; let x = home[w].x, y = home[w].y;
					if (w === a || w === b) {
						const from = home[w], to = home[w === a ? b : a];
						const dx = to.x - from.x, dy = to.y - from.y, len = Math.hypot(dx, dy) || 1;
						const bulge = Math.sin(Math.PI * t) * Math.min(size * 1.1, len * 0.35) * (w === a ? 1 : -1);
						x = from.x + dx * t - (dy / len) * bulge; y = from.y + dy * t + (dx / len) * bulge;
					}
					frames[i].push({ transform: `translate(${((x - home[i].x) * k).toFixed(2)}px, ${((y - home[i].y) * k).toFixed(2)}px)`, offset: Math.min(1, off) });
				});
			}
			const i = where.indexOf(a), j = where.indexOf(b); where[i] = b; where[j] = a;
		});
		const run = ++shufRun;
		shufList = toks.map((p, i) => ({ id: p.id, home: home[i], frames: frames[i], dur: total, run }));
		shufHide = toks.map((p) => p.id);
		if (shufT) clearTimeout(shufT);
		shufT = setTimeout(() => { if (shufRun === run) { shufList = []; shufHide = []; } }, total + 40);
		return total;
	}
	/** a Svelte action: fly a copy along its precomputed path */
	function shufFly(node: HTMLElement, f: ShufFly) {
		const an = node.animate(f.frames, { duration: f.dur, fill: 'both' });
		return { destroy: () => an.cancel() };
	}

	const isSpawn = (t: string) => t === 'spawnOrange' || t === 'spawnBlue';
	const isThrone = (t: string) => t === 'baseOrangeSpawn' || t === 'baseBlueSpawn';
	const baseTileFor = (t: string) => (t === 'baseOrangeSpawn' ? 'baseOrange' : 'baseBlue');
	const ZONE_TYPES = ['forest', 'beach', 'middle', 'terrain', 'baseOrange', 'baseBlue', 'stone', 'marsh', 'ash', 'snow', 'tundra', 'steppe', 'rocky', 'scrub', 'frostwood', 'burntwood', 'basalt', 'ashwood'];
	// the classic look has tiles for the six original grounds only: the map editor's extra grounds borrow the nearest one
	const CLASSIC: Record<string, string> = { stone: 'middle', ash: 'middle', marsh: 'forest', snow: 'beach', tundra: 'middle', steppe: 'middle', rocky: 'middle', scrub: 'middle', frostwood: 'forest', burntwood: 'forest', basalt: 'middle', ashwood: 'forest' };
	const ODDR = [
		[[1, 0], [0, -1], [-1, -1], [-1, 0], [-1, 1], [0, 1]],
		[[1, 0], [1, -1], [0, -1], [-1, 0], [0, 1], [1, 1]]
	];
	function zoneOf(id: string): string {
		const g = map.ground?.[id];
		if (g && ZONE_TYPES.includes(g) && g !== 'terrain') return g;
		const [c, r] = id.split('_').map(Number);
		const counts: Record<string, number> = {};
		for (const [dc, dr] of ODDR[r & 1]) {
			const n = cells[`${c + dc}_${r + dr}`];
			if (n && ZONE_TYPES.includes(n)) counts[n] = (counts[n] ?? 0) + 1;
		}
		let best = 'middle', bc = 0;
		for (const k in counts) if (counts[k] > bc) { bc = counts[k]; best = k; }
		return best;
	}
	const zoneTile = (z: string) => tileSprites[`./images/tiles/${CLASSIC[z] ?? z}.png`];
	function spriteFor(id: string, t: string): string | undefined {
		if (t === 'spawnOrange') return minionSprites[`./images/minions/orange_${meta[id]?.m ?? 'melee'}.png`];
		if (t === 'spawnBlue') return minionSprites[`./images/minions/blue_${meta[id]?.m ?? 'melee'}.png`];
		return tileSprites[`./images/tiles/${CLASSIC[t] ?? t}.png`];
	}
	function poly(cx: number, cy: number, sz: number) {
		const p = [];
		for (let i = 0; i < 6; i++) { const a = (Math.PI / 180) * (60 * i - 90); p.push(`${(cx + sz * Math.cos(a)).toFixed(1)},${(cy + sz * Math.sin(a)).toFixed(1)}`); }
		return p.join(' ');
	}

	$: hexes = Object.keys(cells).map((id) => {
		const [c, r] = id.split('_').map(Number);
		return { id, t: cells[id], x: size * SQRT3 * (c + 0.5 * (r & 1)), y: size * 1.5 * r };
	});
	// viewBox with generous padding so the whole board is visible (not flush) by default
	$: bounds = (() => {
		if (!hexes.length) return { a: 0, b: 0, w: 100, h: 100 };
		const xs = hexes.map((h) => h.x), ys = hexes.map((h) => h.y), pad = size * 2.6;
		const a = Math.min(...xs) - pad, b = Math.min(...ys) - pad;
		return { a, b, w: Math.max(...xs) + pad - a, h: Math.max(...ys) + pad - b };
	})();
	$: vb = `${bounds.a} ${bounds.b} ${bounds.w} ${bounds.h}`;
	$: cx = bounds.a + bounds.w / 2;
	$: cy = bounds.b + bounds.h / 2;

	// ---- local view transform (pan / zoom / rotate) ---------------------------
	let scale = 1, panX = 0, panY = 0, spin = 0;
	$: rotEff = rotation + spin;
	function baseM(): DOMMatrix {
		return new DOMMatrix().translateSelf(cx, cy).scaleSelf(scale).rotateSelf(rotEff).translateSelf(-cx, -cy);
	}
	$: viewM = (() => {
		void scale; void panX; void panY; void rotEff; void cx; void cy;
		if (typeof DOMMatrix === 'undefined') return null; // SSR safety
		const m = new DOMMatrix().translateSelf(panX, panY).multiplySelf(baseM());
		return { a: m.a, b: m.b, c: m.c, d: m.d, e: m.e, f: m.f };
	})();
	$: viewTf = viewM ? `matrix(${viewM.a},${viewM.b},${viewM.c},${viewM.d},${viewM.e},${viewM.f})` : '';
	// island look: the coastline (shared by the sea and the land) and every hex's zone name
	$: ink = theme === 'ink';
	$: doodle = theme === 'doodle';
	$: isle = look === 'island' || ink || doodle; // a drawn land layer (the island, or a retheme) instead of the classic tiles
	$: coast = isle ? loopsPath(outlineLoops(Object.keys(cells), size), 0.9) : '';
	$: zoneNames = isle || activeZone ? zoneTable(mapG as Parameters<typeof zoneTable>[0]) : NONE;
	// the battle zone's outline hugs the ground you can stand on (rocks belong to the zone but aren't lit)
	$: zoneHexes = isle && glowZone ? Object.keys(cells).filter((id) => zoneNames[id] === glowZone && cells[id] !== 'terrain') : [];
	$: zoneGlow = zoneHexes.length ? loopsPath(outlineLoops(zoneHexes, size), 0.45) : '';
	// the zone outline's own box (board units, with room for its widest stroke): its svg covers only that, not the
	// whole board — its pulse redraws a layer that size (2026-12-22 speed pass: ~3× fewer pixels on Forgotten Island)
	$: zoneBox = (() => {
		if (!zoneHexes.length) return null;
		let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
		for (const id of zoneHexes) { const c = centerOf(id); x0 = Math.min(x0, c.x); y0 = Math.min(y0, c.y); x1 = Math.max(x1, c.x); y1 = Math.max(y1, c.y); }
		const pad = size * 1.4;
		return { x: x0 - pad, y: y0 - pad, w: x1 - x0 + 2 * pad, h: y1 - y0 + 2 * pad };
	})();
	// The island is thousands of shapes, so it lives in its OWN svg and the view is applied to
	// that element as a CSS transform: panning / zooming slides one finished layer about on the
	// GPU instead of re-processing every shape (measured: 4–5× slower the other way). The same
	// matrix as `viewTf`, re-expressed in css px ("xMidYMid meet": px = s·user + o).
	let wrapW = 0, wrapH = 0;
	$: fit = (() => {
		if (!wrapW || !wrapH) return null;
		const s = Math.min(wrapW / bounds.w, wrapH / bounds.h);
		return { s, ox: (wrapW - s * bounds.w) / 2 - s * bounds.a, oy: (wrapH - s * bounds.h) / 2 - s * bounds.b };
	})();
	$: landTf = (() => {
		if (!viewM || !fit) return '';
		const { s, ox, oy } = fit, { a, b, c, d, e, f } = viewM;
		return `matrix(${a},${b},${c},${d},${s * e + ox - (a * ox + c * oy)},${s * f + oy - (b * ox + d * oy)})`;
	})();
	// Minion rims: each minion's dark rim with its turning pips is a small html element in a layer UNDER the
	// pieces svg, moved by the same CSS transform as the land. A CSS rotation on an html element runs on the GPU
	// for free; the same animation on a <g> inside the pieces svg made the browser redo that svg ten times a
	// second (measured: idle frames went from 4 ms to 14 ms on a slowed-down phone profile).
	$: rimPieces = pieces.filter((p) => p.role && !p.attachTo);
	$: markSpots = [...new Map(marks.map((m) => [m.hex, m])).values()].filter((m) => cells[m.hex] !== undefined);
	// the minions' ground shadow (island look) falls down-SCREEN, so in the turned layer it is offset the other way
	$: rimShade = (() => { const t = (rotEff * Math.PI) / 180, vx = 0.035, vy = 0.09; return { x: (vx * Math.cos(t) + vy * Math.sin(t)) * 100, y: (-vx * Math.sin(t) + vy * Math.cos(t)) * 100 }; })();
	// while the view is moving the layer is only slid about (it may soften when zoomed in);
	// a moment after it settles the browser redraws it crisp at the new size
	let moving = false;
	let movingT: ReturnType<typeof setTimeout> | null = null;
	function viewMoved() { moving = true; if (movingT) clearTimeout(movingT); movingT = setTimeout(() => (moving = false), 240); }
	$: if (viewM && isle) viewMoved();

	let svgEl: SVGSVGElement;
	let landEl: SVGSVGElement | null = null;
	let viewG: SVGGElement;
	let wrapEl: HTMLDivElement;
	// the open sum bubble: which sword / shield (key), where (px in the board box), pinned = opened by a tap
	let calcOn: { key: string; x: number; y: number; pinned: boolean } | null = null;
	function showCalc(key: string, el: HTMLElement | null, tap = false) {
		if (!el) { if (calcOn && !calcOn.pinned) calcOn = null; return; }
		if (tap && calcOn?.pinned && calcOn.key === key) { calcOn = null; return; }
		const r = el.getBoundingClientRect(), w = wrapEl.getBoundingClientRect();
		calcOn = { key, x: r.left + r.width / 2 - w.left, y: r.top - w.top, pinned: tap || !!(calcOn?.pinned && calcOn.key === key) };
	}
	$: calcNow = calcOn ? (calcOn.key.startsWith('sw:') ? swords.find((x) => 'sw:' + x.id === calcOn!.key)?.calc : badges.find((x) => 'sh:' + x.id === calcOn!.key)?.calc) ?? null : null;
	// the board moved: the bubble would point at the wrong place
	$: { scale; panX; panY; spin; calcOn = null; }
	const clamp = (n: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, n));
	// ── screen ↔ board maths WITHOUT asking the browser (2026-12-22, speed pass): `getScreenCTM()` forces a full style +
	// layout of the page whenever anything changed since the last frame — on the game screen (~3.7k elements) that was
	// 30–45 ms a call, and the piece pills asked for it every frame (28 forced layouts on one click, 53 in one drag).
	// The svgs fill `.board-wrap` exactly, so the matrix is: the wrapper's place on screen · the viewBox fit · the view.
	// The wrapper's rect is cached and refreshed when it resizes, the window resizes / scrolls, or a press starts.
	let wrapRect: DOMRect | null = null;
	function rectNow(): DOMRect | null {
		if (!wrapEl) return null;
		if (!wrapRect) wrapRect = wrapEl.getBoundingClientRect();
		return wrapRect;
	}
	const dropRect = () => { wrapRect = null; };
	/** the current view (pan / zoom / turn) as a matrix — fresh, not the reactive `viewM`, which updates a tick later */
	function viewNow(): DOMMatrix { return new DOMMatrix().translateSelf(panX, panY).multiplySelf(baseM()); }
	/** SVG user coords → client px (`child` = through the view transform too), like getScreenCTM() */
	function screenM(child: boolean): DOMMatrix | null {
		const r = rectNow();
		if (!r || !wrapW || !wrapH) return null;
		const s = Math.min(wrapW / bounds.w, wrapH / bounds.h);
		const ox = (wrapW - s * bounds.w) / 2 - s * bounds.a, oy = (wrapH - s * bounds.h) / 2 - s * bounds.b;
		const k = r.width / wrapW; // a zoomed ancestor (How to play's tour) scales the box
		const m = new DOMMatrix([k * s, 0, 0, k * s, r.left + k * ox, r.top + k * oy]);
		return child ? m.multiplySelf(viewNow()) : m;
	}
	// client px → SVG user coords (root; independent of the view transform)
	function toUser(clientX: number, clientY: number) {
		const m = screenM(false);
		if (!m) return { x: 0, y: 0 };
		const p = new DOMPoint(clientX, clientY).matrixTransform(m.inverse());
		return { x: p.x, y: p.y };
	}
	// client px → board (child) coords, honouring pan/zoom/rotate
	function toChild(clientX: number, clientY: number) {
		const m = screenM(true);
		if (!m) return { x: 0, y: 0 };
		const p = new DOMPoint(clientX, clientY).matrixTransform(m.inverse());
		return { x: p.x, y: p.y };
	}

	// Keep the board from being panned off-screen: allow the overflow created by
	// zoom, plus a fixed slice of wiggle room, but never enough to lose the board.
	function clampPan() {
		const margin = 0.28; // fraction of the board size you may pan past the edge
		const mx = Math.max(0, (bounds.w * scale - bounds.w) / 2) + bounds.w * margin;
		const my = Math.max(0, (bounds.h * scale - bounds.h) / 2) + bounds.h * margin;
		panX = clamp(panX, -mx, mx);
		panY = clamp(panY, -my, my);
	}
	function zoomAt(nextScale: number, clientX: number, clientY: number) {
		const before = toChild(clientX, clientY); // board point under cursor
		scale = clamp(nextScale, 0.4, 8);
		const target = toUser(clientX, clientY); // fixed screen point in user coords
		const q = new DOMPoint(before.x, before.y).matrixTransform(baseM());
		panX = target.x - q.x; panY = target.y - q.y; // keep `before` under the cursor
		clampPan();
		atHome = false;
	}
	export function zoomBtn(f: number) {
		const r = wrapEl?.getBoundingClientRect();
		if (!r) return;
		zoomAt(scale * f, r.left + r.width / 2, r.top + r.height / 2);
	}
	export function rotateBy(deg: number) { spin += deg; }
	/** zoom by `f` round a point on screen (client px), e.g. a piece — How to play's HUD tour */
	export function zoomAround(f: number, clientX: number, clientY: number) { zoomAt(scale * f, clientX, clientY); }
	export function reset() { spin = 0; atHome = true; scale = home?.scale ?? 1; panX = home?.panX ?? 0; panY = home?.panY ?? 0; }
	// The resting view when the HUD takes a slice of the box (`inset`): the island a little smaller and moved to the
	// middle of the free area. It follows the window until the player pans, zooms or loads a saved view (`atHome`).
	$: home = (() => {
		if (!inset || !fit) return null;
		const l = inset.l ?? 0, r = inset.r ?? 0, trim = size * 1.3; // the viewBox carries a wide margin; the free area needs little
		const fw = Math.max(120, wrapW - l - r), fh = Math.max(120, wrapH - inset.t - inset.b);
		return { scale: Math.min(fw / (bounds.w - 2 * trim), fh / (bounds.h - 2 * trim)) / fit.s, panX: (l - r) / 2 / fit.s, panY: (inset.t - inset.b) / 2 / fit.s };
	})();
	let atHome = true;
	$: if (home && atHome && !staged) { scale = home.scale; panX = home.panX; panY = home.panY; }
	// saved views: rotation (relative to your team's orientation), zoom and pan
	type BoardView = { spin: number; scale: number; panX: number; panY: number };
	/** Put down whatever is picked up (tap-to-move hold / carry). */
	export function release() { selected = null; carrying = false; dragId = null; hoverHex = null; }
	/** Move (a piece's pill / toolbar): pick the selected piece up — it rides the pointer until a tap drops it on a hex
	 *  (off the board = back where it was). A click on a piece only selects it; dragging still carries it at once. */
	export function carry(id: string) { if (!onMovePiece || isLocked(id)) return; selected = id; carrying = true; }
	/** Where a piece sits on screen (client px), for anchoring UI next to it. */
	export function clientPos(id: string): { x: number; y: number; r: number } | null {
		const p = pieces.find((q) => q.id === id);
		const m = screenM(true);
		if (!p || !m) return null;
		const c = centerOf(p.hex);
		const pt = new DOMPoint(c.x, c.y).matrixTransform(m);
		return { x: pt.x, y: pt.y, r: size * 0.8 * Math.hypot(m.a, m.b) };
	}
	/** Where a space sits on screen (client px) and a token's radius there — for effects over a space a piece has left. */
	export function hexClient(hex: string): { x: number; y: number; r: number } | null {
		const m = screenM(true);
		if (!m || !hex) return null;
		const c = centerOf(hex);
		const pt = new DOMPoint(c.x, c.y).matrixTransform(m);
		return { x: pt.x, y: pt.y, r: size * 0.8 * Math.hypot(m.a, m.b) };
	}
	export function getView(): BoardView { return { spin: ((spin % 360) + 360) % 360, scale, panX, panY }; }
	export function setView(v: BoardView) { atHome = false; spin = v.spin; scale = clamp(v.scale, 0.4, 8); panX = v.panX; panY = v.panY; clampPan(); }
	/** Stage the board as a picture (the pre-game backdrop): its centre at (fx, fy) of the box — 0.5, 0.5 is the
	 *  middle — at zoom `s` (1 = the whole board fits). Not clamped: it may sit partly off screen. */
	export function place(fx: number, fy: number, s: number) { staged = { fx, fy, s }; }

	/** A still PICTURE of this board's island (sea + land, no pieces) painted into `target` at w × h css px, the whole
	 *  island fitted inside the box minus `inset` (px). The pre-game previews (Create, lobby) use the backdrop's board
	 *  for this instead of building a second live board: one canvas instead of ~2k svg nodes. False if not ready. */
	/** where the island is drawn on screen (client px), or null (classic look / not drawn yet) */
	export function islandRect(): DOMRect | null {
		const r = landEl?.querySelector('.island')?.getBoundingClientRect();
		return r && r.width > 0 ? r : null;
	}
	let picImg: { xml: string; img: HTMLImageElement } | null = null;
	export async function paintPicture(target: HTMLCanvasElement, w: number, h: number, inset = { t: 0, r: 0, b: 0, l: 0 }, sea = 1.35): Promise<boolean> {
		if (look !== 'island' || !landEl || !hexes.length || w < 2 || h < 2) return false;
		const dpr = Math.min(window.devicePixelRatio || 1, 2);
		// the island's extent (board units), a little sea round it
		const xs = hexes.map((q) => q.x), ys = hexes.map((q) => q.y);
		const m0 = size * sea; // the sea kept round the island, in hexes
		const ix0 = Math.min(...xs) - size * 0.87 - m0, ix1 = Math.max(...xs) + size * 0.87 + m0;
		const iy0 = Math.min(...ys) - size - m0, iy1 = Math.max(...ys) + size + m0;
		const aw = Math.max(1, w - inset.l - inset.r), ah = Math.max(1, h - inset.t - inset.b);
		const k = Math.min(aw / (ix1 - ix0), ah / (iy1 - iy0)); // css px per board unit
		const E = inset.l + aw / 2 - k * (ix0 + ix1) / 2, F = inset.t + ah / 2 - k * (iy0 + iy1) / 2;
		// the land: this board's own island svg as an image (decoded once per island: decoding styles every shape in it)
		const clone = landEl.cloneNode(true) as SVGSVGElement;
		clone.removeAttribute('style');
		clone.removeAttribute('class');
		clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
		clone.setAttribute('width', String(Math.ceil(bounds.w)));
		clone.setAttribute('height', String(Math.ceil(bounds.h)));
		const xml = new XMLSerializer().serializeToString(clone);
		let url = '';
		try {
			if (picImg?.xml !== xml) {
				url = URL.createObjectURL(new Blob([xml], { type: 'image/svg+xml' }));
				const im = new Image();
				im.src = url;
				await im.decode();
				picImg = { xml, img: im };
			}
			const img = picImg.img;
			target.width = Math.round(w * dpr);
			target.height = Math.round(h * dpr);
			const ctx = target.getContext('2d');
			if (!ctx) return false;
			paintSea(ctx, { W: w, H: h, dpr, bounds, m: { A: k, B: 0, C: 0, D: k, E, F }, coastPath: coast ? new Path2D(coast) : null, size, t: 0,
				...seaPatterns(ctx), cache: { shelf: null, key: '' } });
			ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
			ctx.globalAlpha = 1;
			ctx.drawImage(img, E + k * bounds.a, F + k * bounds.b, k * bounds.w, k * bounds.h);
			return true;
		} catch {
			return false;
		} finally {
			if (url) URL.revokeObjectURL(url);
		}
	}
	// (kept and re-applied whenever the box is measured or resized)
	let staged: { fx: number; fy: number; s: number } | null = null;
	$: if (staged && fit) {
		spin = 0; scale = staged.s;
		panX = ((staged.fx - 0.5) * wrapW) / fit.s; panY = ((staged.fy - 0.5) * wrapH) / fit.s;
	}

	function onWheel(e: WheelEvent) {
		if (!interactive) return;
		e.preventDefault();
		// Figma/Maps convention: pinch (trackpad) or ctrl/⌘+wheel = zoom;
		// plain two-finger swipe / wheel = pan.
		if (e.ctrlKey || e.metaKey) {
			zoomAt(scale * (e.deltaY < 0 ? 1.1 : 1 / 1.1), e.clientX, e.clientY);
		} else {
			const m = screenM(false);
			if (!m) return;
			panX -= e.deltaX / m.a;
			panY -= e.deltaY / m.d;
			clampPan();
			atHome = false;
		}
	}
	// ---- pan / move-piece interaction -----------------------------------------
	// Only the visible disc of a token is clickable (sprite images are pointer
	// transparent), so panning works everywhere else. Press an empty spot and
	// drag → pan. Press a token and drag → carry it (click-hold-drag). Tap a
	// token → pick it up (highlight); tap a hex → drop it there (click-to-move);
	// tap it again → put it down.
	const DRAG_THRESHOLD = 6; // client px; below this a pointerup counts as a tap
	let panning = false, moved = false, p0 = { x: 0, y: 0 }, pan0 = { x: 0, y: 0 }, downC = { x: 0, y: 0 };
	let pressId: string | null = null; // token pressed at gesture start, if any
	let dragId: string | null = null;  // token currently being carried
	let dragPt = { x: 0, y: 0 };
	type Piece = (typeof pieces)[number];
	// while holding something: where the pointer is, and the (on-board) hex under it
	let hoverPt = { x: 0, y: 0 };
	let hoverHex: string | null = null;
	// a locked piece (an immune heavy minion) can be selected but never carried
	const isLocked = (id: string | null) => !!id && !!pieces.find((q) => q.id === id)?.locked;
	$: carryId = dragId ?? (carrying && selected && !pieces.find((q) => q.id === selected)?.locked ? selected : null);
	$: ghostPiece = placing ? placeGhost : carryId ? pieces.find((q) => q.id === carryId) ?? null : null;
	$: if (!ghostPiece) hoverHex = null;
	function trackHover(clientX: number, clientY: number) {
		const pt = toChild(clientX, clientY);
		hoverPt = { x: pt.x, y: pt.y };
		hoverHex = hexAt(pt.x, pt.y);
	}
	let selected: string | null = null; // the piece clicked (its pills / toolbar show)
	let carrying = false; // …and picked up by Move (it follows the pointer until a tap drops it)
	let lastSel: string | null | undefined = undefined;
	$: if (selected !== lastSel) { lastSel = selected; onSelect(selected); }
	// ---- two-finger pinch-to-zoom (touch) ----
	const activePointers = new Map<number, { x: number; y: number }>();
	let pinch: { dist: number; scale0: number } | null = null;
	const twoDist = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);
	let lpTimer: ReturnType<typeof setTimeout> | null = null;
	let longPressed = false;
	const clearLongPress = () => { if (lpTimer) { clearTimeout(lpTimer); lpTimer = null; } };
	function down(e: PointerEvent) {
		wrapRect = null; // a press starts: take the box's place afresh (the layout is settled between frames)
		if (!interactive) return;
		e.preventDefault(); // stop native text/element selection + image drag
		activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
		try { wrapEl.setPointerCapture(e.pointerId); } catch {}
		if (activePointers.size >= 2) {
			// second finger down → start a pinch, cancel any pan/drag in progress
			const [a, b] = [...activePointers.values()];
			pinch = { dist: twoDist(a, b) || 1, scale0: scale };
			panning = false; moved = true; dragId = null; pressId = null;
			return;
		}
		// Alt+click: ping that hex (no pan, no pick-up)
		if (e.altKey && onPing) {
			const pt = toChild(e.clientX, e.clientY);
			const hex = hexAt(pt.x, pt.y);
			if (hex) onPing(hex);
			activePointers.delete(e.pointerId);
			return;
		}
		// touch: a long press pings the hex under the finger
		clearLongPress();
		if (e.pointerType !== 'mouse' && onPing) {
			const cx = e.clientX, cy = e.clientY;
			lpTimer = setTimeout(() => {
				lpTimer = null;
				if (moved || pinch || activePointers.size !== 1) return;
				const pt = toChild(cx, cy);
				const hex = hexAt(pt.x, pt.y);
				if (hex) { longPressed = true; panning = false; pressId = null; onPing?.(hex); }
			}, 550);
		}
		// derive the pressed token fresh from the hit target — never a stale id
		const el = (e.target as Element)?.closest?.('[data-piece]');
		pressId = onMovePiece && el && !placing ? el.getAttribute('data-piece') : null;
		panning = true; moved = false; dragId = null;
		p0 = toUser(e.clientX, e.clientY); pan0 = { x: panX, y: panY };
		downC = { x: e.clientX, y: e.clientY };
	}
	// mouse hover over a piece: its name floats above it
	let hoverName: { text: string; color: string; x: number; y: number } | null = null;
	// a piece just picked keeps no hover name (its actions take that space); the next pointer move brings names back
	const dropName = (_sel: unknown) => (hoverName = null);
	$: dropName(selected);
	function trackName(e: PointerEvent) {
		if (e.pointerType !== 'mouse' || dragId || placing) { hoverName = null; return; }
		const id = (e.target as Element)?.closest?.('[data-piece]')?.getAttribute('data-piece');
		const p = id && id !== selected ? pieces.find((q) => q.id === id) : null;
		const pos = p?.name ? clientPos(p.id) : null;
		if (!p?.name || !pos) { hoverName = null; return; }
		const r = wrapEl.getBoundingClientRect();
		hoverName = { text: p.name, color: p.nameColor ?? '#f1f5f9', x: pos.x - r.left, y: pos.y - pos.r - r.top };
	}
	function move(e: PointerEvent) {
		trackName(e);
		if (activePointers.has(e.pointerId)) activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
		// pinch: zoom around the midpoint of the two fingers
		if (pinch && activePointers.size >= 2) {
			const [a, b] = [...activePointers.values()];
			if (!zoomLock) zoomAt(pinch.scale0 * (twoDist(a, b) / pinch.dist), (a.x + b.x) / 2, (a.y + b.y) / 2);
			return;
		}
		if (dragId || carryId || placing) trackHover(e.clientX, e.clientY);
		if (!panning && !dragId) return;
		if (!moved) {
			if (Math.hypot(e.clientX - downC.x, e.clientY - downC.y) < DRAG_THRESHOLD) return;
			moved = true;
			clearLongPress();
			// grab the token — a finger only when the host allows it (touchDrag): on phones a drag that starts on a piece
			// pans the board instead, so panning never moves a piece by accident (Move → tap a hex still works)
			if (pressId && onMovePiece && !isLocked(pressId) && (touchDrag || e.pointerType === 'mouse')) { dragId = pressId; panning = false; }
		}
		if (dragId) {
			const pt = toChild(e.clientX, e.clientY);
			dragPt = { x: pt.x, y: pt.y };
		} else if (panning) {
			const p = toUser(e.clientX, e.clientY);
			panX = pan0.x + (p.x - p0.x); panY = pan0.y + (p.y - p0.y);
			clampPan();
			atHome = false;
		}
	}
	function up(e: PointerEvent) {
		try { wrapEl.releasePointerCapture(e.pointerId); } catch {}
		activePointers.delete(e.pointerId);
		clearLongPress();
		if (longPressed) { longPressed = false; panning = false; pressId = null; moved = false; return; } // that press was a ping
		if (pinch) { // finishing (or stepping out of) a pinch — don't treat as pan/tap
			if (activePointers.size < 2) pinch = null;
			panning = false; pressId = null; moved = false;
			return;
		}
		if (dragId) { // dropped a carried piece: onto a real hex, or back where it came from
			const pt = toChild(e.clientX, e.clientY);
			const hex = hexAt(pt.x, pt.y);
			const from = pieces.find((q) => q.id === dragId)?.hex;
			if (hex && hex !== from && onMovePiece) onMovePiece(dragId, hex);
			dragId = null; selected = null; carrying = false;
		} else if (!moved) {
			handleTap(e);
		}
		panning = false; pressId = null;
	}
	$: if (placing) { selected = null; carrying = false; }
	function handleTap(e: PointerEvent) {
		if (!interactive) return;
		if (pingArmed && onPing) { // ping mode: this tap pings (off the board = cancel)
			const pt = toChild(e.clientX, e.clientY);
			onPing(hexAt(pt.x, pt.y));
			return;
		}
		if (placing) { // drop what's held on the hex under the pointer; off the board → put it back
			const pt = toChild(e.clientX, e.clientY);
			const hex = hexAt(pt.x, pt.y);
			if (hex) onHex?.(hex); else onCancelPlace?.();
			return;
		}
		if (selected != null && carrying && onMovePiece && pressId !== selected) { // carrying a piece (Move) → drop it where tapped
			const pt = toChild(e.clientX, e.clientY);
			const hex = hexAt(pt.x, pt.y);
			const from = pieces.find((q) => q.id === selected)?.hex;
			if (hex && hex !== from && !isLocked(selected)) onMovePiece(selected, hex); // off the board → stays where it was
			selected = null; carrying = false;
			return;
		}
		if (pressId != null && onMovePiece) { // a click on a piece selects it (again = deselect); nothing is picked up
			selected = selected === pressId ? null : pressId;
			carrying = false;
			return;
		}
		if (selected != null) { selected = null; carrying = false; return; } // a click on the board lets go of the selection
		// empty-hex tap → report which hex (placement modes)
		if (onHex && pressId == null) {
			const pt = toChild(e.clientX, e.clientY);
			const hex = hexAt(pt.x, pt.y);
			if (hex) onHex(hex);
		}
	}

	onMount(() => {
		if (interactive) wrapEl?.addEventListener('wheel', onWheel, { passive: false });
		// the cached wrapper rect (screenM): read again after the box resizes (inside the observer, layout is clean),
		// and lazily after the window resizes or anything scrolls (the board can sit in a scrolling page)
		const ro = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(() => { wrapRect = wrapEl?.getBoundingClientRect() ?? null; }) : null;
		if (wrapEl) ro?.observe(wrapEl);
		window.addEventListener('resize', dropRect);
		window.addEventListener('scroll', dropRect, { capture: true, passive: true });
		return () => { ro?.disconnect(); window.removeEventListener('resize', dropRect); window.removeEventListener('scroll', dropRect, { capture: true }); };
	});
	// Esc puts a picked-up piece back down
	function onKey(e: KeyboardEvent) { if (e.key === 'Escape' && (selected || dragId)) release(); }
	onDestroy(() => { if (shufT) clearTimeout(shufT); wrapEl?.removeEventListener('wheel', onWheel); clearLongPress(); if (movingT) clearTimeout(movingT); });

	function centerOf(id: string) {
		const [c, r] = id.split('_').map(Number);
		return { x: size * SQRT3 * (c + 0.5 * (r & 1)), y: size * 1.5 * r };
	}
	// the hex actually under a point — null when the point is off the board
	function hexAt(x: number, y: number): string | null {
		const h = nearestHex(x, y);
		if (!h) return null;
		const c = centerOf(h);
		return (c.x - x) ** 2 + (c.y - y) ** 2 <= (size * 0.95) ** 2 ? h : null;
	}
	function nearestHex(x: number, y: number): string | null {
		let best: string | null = null, bd = Infinity;
		for (const h of hexes) { const d = (h.x - x) ** 2 + (h.y - y) ** 2; if (d < bd) { bd = d; best = h.id; } }
		return best;
	}
	// where a piece is drawn right now (follows the pointer while carried)
	$: posOf = (id: string, hex: string) => {
		if (dragId === id) return dragPt;
		const b = centerOf(hex), o = pieceOffset[id] ?? { x: 0, y: 0 };
		return { x: b.x + o.x, y: b.y + o.y };
	};
	// markers riding on a hero: small badges round its upper-right rim
	$: attached = pieces.filter((p) => p.attachTo);
	$: badgeIdx = (() => { const n: Record<string, number> = {}; const out: Record<string, number> = {}; for (const p of attached) { out[p.id] = n[p.attachTo!] = (n[p.attachTo!] ?? -1) + 1; } return out; })();
	// ── area radius overlay: hex distance on the odd-row offset grid ("c_r") ──
	const toCube = (id: string) => { const [c, r] = id.split('_').map(Number); const x = c - (r - (r & 1)) / 2; return { x, z: r, y: -x - r }; };
	const hexDist = (a: string, b: string) => { const p = toCube(a), q = toCube(b); return Math.max(Math.abs(p.x - q.x), Math.abs(p.y - q.y), Math.abs(p.z - q.z)); };
	// neighbour offsets (axial dq, dr) by the screen angle their shared edge faces
	const DIRS: Array<[number, number, number]> = [[1, 0, 0], [0, 1, 60], [-1, 1, 120], [-1, 0, 180], [0, -1, 240], [1, -1, 300]];
	const axialId = (q: number, r: number) => `${q + (r - (r & 1)) / 2}_${r}`;
	$: areaShapes = areas.map((a) => {
		const inside = a.hexes ? withObstacles(a.hexes, cells) : new Set(hexes.filter((h) => hexDist(h.id, a.hex) <= a.r).map((h) => h.id));
		const edges: string[] = [];
		for (const id of inside) {
			const { x: q, z: r } = toCube(id); const c = centerOf(id);
			for (const [dq, dr, ang] of DIRS) {
				if (inside.has(axialId(q + dq, r + dr))) continue;
				const a1 = ((ang - 30) * Math.PI) / 180, a2 = ((ang + 30) * Math.PI) / 180;
				edges.push(`M${(c.x + size * Math.cos(a1)).toFixed(1)} ${(c.y + size * Math.sin(a1)).toFixed(1)}L${(c.x + size * Math.cos(a2)).toFixed(1)} ${(c.y + size * Math.sin(a2)).toFixed(1)}`);
			}
		}
		return { color: a.color, alpha: a.alpha ?? 0.2, cells: [...inside].map((id) => centerOf(id)), outline: edges.join('') };
	});
	// the spirit swirl (hex radius 100): tapered spiral wisps, built once — three arms close in, two finer ones out
	function wispPath(n: number, r0: number, r1: number, sweep: number, w: number, at = 0) {
		const out: string[] = [];
		for (let k = 0; k < n; k++) {
			const L: string[] = [], R: string[] = [];
			for (let i = 0; i <= 24; i++) {
				const t = i / 24, a = ((at + (k * 360) / n + t * sweep) * Math.PI) / 180, rr = r0 + (r1 - r0) * t, hw = w * Math.sin(Math.PI * Math.min(1, t * 1.15));
				L.push(`${((rr + hw) * Math.cos(a)).toFixed(1)} ${((rr + hw) * Math.sin(a)).toFixed(1)}`);
				R.push(`${((rr - hw) * Math.cos(a)).toFixed(1)} ${((rr - hw) * Math.sin(a)).toFixed(1)}`);
			}
			out.push(`M${L.join('L')}L${R.reverse().join('L')}Z`);
		}
		return out.join('');
	}
	// round the hex's edge, not over it: the ground and whatever stands there stay readable
	const WISP_A = wispPath(3, 70, 124, 200, 10);
	const WISP_CORE = wispPath(3, 74, 120, 190, 3.5, 4);
	const WISP_B = wispPath(3, 92, 132, 120, 5, 60);
	const MARK_HUE: Record<string, [string, string]> = { orange: ['#8e1b12', '#ffe9a3'], blue: ['#0f3a8c', '#a8d4ff'] };
	const markVars = (m: (typeof marks)[number]) => { const [deep, hi] = MARK_HUE[m.team ?? ''] ?? [m.color || '#8e1b12', '#fff3c8']; return `--mc:${deep}; --mh:${hi};`; };
	// immune heavies: the glint that crosses their shield (a rim effect: on with the rims)
	$: shinePieces = pieces.filter((p) => p.immune && p.role && !p.attachTo);
	const HEXPTS = [0, 1, 2, 3, 4, 5].map((i) => { const a = ((60 * i - 90) * Math.PI) / 180; return `${(96 * Math.cos(a)).toFixed(1)},${(96 * Math.sin(a)).toFixed(1)}`; }).join(' ');
	const pieceColor = (t: string) => (t === 'orange' ? '#ea6a1e' : t === 'blue' ? '#2f79e6' : '#9aa4b2');
</script>

{#snippet pieceBody(p: Piece, c: { x: number; y: number }, sel: boolean, cid: string)}
		{#if p.letter || p.mine === 'down' || p.token}
			<!-- a hero's own piece: a hex token, or a round marker (board/KitToken) -->
			{#if ink}<InkKit x={c.x} y={c.y} {size} token={p.token} color={p.color} team={p.team} {sel} mine={p.mine} peek={p.peek} letter={p.letter} label={p.label} sym={p.sym} rot={rotEff} uid={cid} />
			{:else}<KitToken x={c.x} y={c.y} {size} token={p.token} color={p.color} team={p.team} {sel} mine={p.mine} peek={p.peek} letter={p.letter} label={p.label} sym={p.sym} rot={rotEff} uid={cid} />{/if}
		{:else if p.role}
			<!-- the face and emblem; the rim with its turning pips is in the `.rims` layer underneath (the ghost carries its own) -->
			<use href={minionRef(p.team, p.role, cid === 'ghost' ? 'token' : 'top', ink)} pointer-events="none"
				transform="{minionRot(p, c.x, c.y, rotEff, teamSpawnDir) ?? ''} translate({c.x} {c.y}) scale({(size * 0.72) / 100})" />
			<!-- the click target, and the ring when it is picked up -->
			<circle cx={c.x} cy={c.y} r={size * 0.7} fill="transparent" stroke={sel ? '#fde047' : 'none'} stroke-width={size * 0.1} />
			{#if p.immune}
				<!-- immune heavy: a silver shield with gold trim on the rim (same as the toolbar chip) -->
				<g transform="translate({c.x + size * 0.5} {c.y - size * 0.52}) scale({size / 150}) translate(-50 -50)" pointer-events="none" style="filter:drop-shadow(0 1px 2px rgba(0,0,0,.75))">
					<path d="M50 6 L88 18 V46 C88 70 70 86 50 95 C30 86 12 70 12 46 V18 Z" fill="url(#shield-silver)" stroke="#d9a845" stroke-width="8" stroke-linejoin="round" />
					<path d="M50 20 V82 M26 40 H74" stroke="#d9a845" stroke-width="5" stroke-linecap="round" opacity=".85" />
				</g>
			{/if}
		{:else}
			{#if ink}<InkHero x={c.x} y={c.y} r={size * 0.78} hero={p.hero} face={p.face} team={p.team} color={p.color} uid={cid} sym={p.sym} label={p.label} />
			{:else}<HeroToken x={c.x} y={c.y} r={size * 0.78} hero={p.hero} face={p.face} team={p.team} color={p.color} uid={cid} sym={p.sym} label={p.label} />{/if}
			{#if p.guard}
				<!-- Gydion's Shield / Invulnerability: the Abjuration hand on a green disc, up and right (the icon is white) -->
				<g transform="translate({c.x + size * 0.56} {c.y - size * 0.56})" pointer-events="none" style="filter:drop-shadow(0 1px 2px rgba(0,0,0,.75))">
					<circle r={size * 0.27} fill="#0d2216" stroke="#41ae59" stroke-width={size * 0.05} />
					<image href={p.guard} x={-size * 0.17} y={-size * 0.17} width={size * 0.34} height={size * 0.34} />
				</g>
			{/if}
		{/if}
{/snippet}

<svelte:window on:keydown={onKey} on:pointerdown={() => { if (calcOn?.pinned) calcOn = null; }} />
<div
	class="board-wrap"
	class:interactive
	bind:this={wrapEl}
	on:pointerdown={down}
	on:pointermove={move}
	on:pointerup={up}
	on:pointercancel={up}
	on:pointerleave={() => { if (!dragId) hoverHex = null; hoverName = null; }}
	bind:clientWidth={wrapW}
	bind:clientHeight={wrapH}
	class:calm={!effects}
	class:ink
	class:doodle
	class:rimstill={!rims}
	role="img"
	aria-label={map.name ? `Game board: ${map.name}` : 'Game board'}
>
	{#if ink && viewM}
		<!-- a retheme: the page and the land in one static svg (no sea canvas) -->
		<svg class="land" class:moving viewBox={vb} preserveAspectRatio="xMidYMid meet" style:transform={landTf} aria-hidden="true">
			<InkLayer {cells} {meta} {size} rot={rotEff} zones={zoneNames} {activeZone} thrones={throneAt} {coast} ground={mapGround} />
		</svg>
	{:else if doodle && viewM}
		<!-- the doodle retheme: its own flat sea and the tiles, one static svg (no sea canvas) -->
		<svg class="land" class:moving viewBox={vb} preserveAspectRatio="xMidYMid meet" style:transform={landTf} aria-hidden="true">
			<DoodleLayer {cells} {meta} {size} rot={rotEff} zones={zoneNames} {activeZone} thrones={throneAt} ground={mapGround} />
		</svg>
	{:else if look === 'island' && viewM}
		<Ocean {bounds} view={viewM} {coast} {size} still={seaStill || !effects || !sea} />
		<svg class="land" class:moving viewBox={vb} preserveAspectRatio="xMidYMid meet" style:transform={landTf} aria-hidden="true" bind:this={landEl}>
			<IslandLayer {cells} {meta} {size} rot={rotEff} zones={zoneNames} {activeZone} thrones={throneAt} {coast} scatter={mapScatter} ground={mapGround} />
		</svg>
	{/if}
	{#if isle && viewM}
		<!-- the battle zone's outline is its own svg so that its pulse is an opacity animation on a whole element
		     (GPU work); pulsing a path inside the land svg re-styled and repainted that layer every frame -->
		{#if zoneGlow && zoneBox && fit}
			<div class="zonebox" class:moving style:transform={landTf} aria-hidden="true">
			<svg class="land zone" viewBox="{zoneBox.x} {zoneBox.y} {zoneBox.w} {zoneBox.h}" preserveAspectRatio="none"
				style:left="{zoneBox.x * fit.s + fit.ox}px" style:top="{zoneBox.y * fit.s + fit.oy}px" style:width="{zoneBox.w * fit.s}px" style:height="{zoneBox.h * fit.s}px">
				<path d={zoneGlow} fill="none" stroke="#ffc93a" stroke-opacity=".34" stroke-width={size * 0.5} stroke-linejoin="round" />
				<path d={zoneGlow} fill="none" stroke="#5a3608" stroke-opacity=".6" stroke-width={size * 0.2} stroke-linejoin="round" />
				<path d={zoneGlow} fill="none" stroke="#ffd95e" stroke-width={size * 0.11} stroke-linejoin="round" />
			</svg>
			</div>
		{/if}
	{/if}
	{#if fit && viewM}
		<div class="rims" style:transform={landTf} aria-hidden="true">
			{#each rimPieces as p (p.id)}
				{@const base = centerOf(p.hex)}
				{@const off = pieceOffset[p.id] ?? { x: 0, y: 0 }}
				{@const d = size * 1.44 * fit.s}
				<span class="rim" class:lifted={carryId === p.id && !!hoverHex} class:faded={p.faded}
					style="left:{((base.x + off.x) * fit.s + fit.ox - d / 2).toFixed(2)}px; top:{((base.y + off.y) * fit.s + fit.oy - d / 2).toFixed(2)}px; width:{d.toFixed(2)}px; height:{d.toFixed(2)}px">
					{#if look === 'island'}<i class="sh" style="translate:{rimShade.x.toFixed(1)}% {rimShade.y.toFixed(1)}%"></i>{/if}
					<span class="turn" class:ccw={p.team === 'blue'}><svg viewBox="-100 -100 200 200"><use href={minionRef(p.team, p.role, 'rim', ink)} /></svg></span>
				</span>
			{/each}
		</div>
	{/if}
	{#if fit && viewM && markSpots.length}
		<div class="marks" style:transform={landTf} aria-hidden="true">
			{#each markSpots as m (m.hex)}
				{@const c = centerOf(m.hex)}
				{@const d = size * 2.6 * fit.s}
				<span class="mark" class:picked={m.picked} data-mark={m.hex} style="{markVars(m)} left:{(c.x * fit.s + fit.ox - d / 2).toFixed(2)}px; top:{(c.y * fit.s + fit.oy - d / 2).toFixed(2)}px; width:{d.toFixed(2)}px; height:{d.toFixed(2)}px">
					<span class="mk base"><svg viewBox="-130 -130 260 260"><polygon points={HEXPTS} class="hx" /><polygon points={HEXPTS} class="hxe" /></svg></span>
					{#if wisps}<span class="mk spin"><svg viewBox="-130 -130 260 260"><path d={WISP_A} class="wa" /><path d={WISP_CORE} class="wc" /><circle r="8" cx="0" cy="-118" class="mote" transform="rotate(120)" /><circle r="7" cx="0" cy="-118" class="mote" transform="rotate(240)" /><circle r="7" cx="0" cy="-118" class="mote" transform="rotate(0)" /></svg></span>
					<span class="mk spin rev"><svg viewBox="-130 -130 260 260"><path d={WISP_B} class="wb" /></svg></span>{/if}
				</span>
			{/each}
		</div>
	{/if}
	<svg class="pieces" class:holding={!!ghostPiece} class:pinging={pingArmed} viewBox={vb} preserveAspectRatio="xMidYMid meet" bind:this={svgEl}>
		<defs>
			<!-- only a board that can show pieces needs their drawings (the pre-game pictures don't): two copies of
			     the same ids on one page make the browser re-resolve every <use> whenever a board mounts or goes -->
			{#if interactive || pieces.length}<PieceDefs />{#if ink}<InkDefs />{/if}{/if}
		</defs>
		<g bind:this={viewG} transform={viewTf}>
			{#if !isle}
			{#each hexes as h (h.id)}
				{#if isSpawn(h.t)}
					<!-- an empty minion spawn point: its zone's ground with a mark on it (never a minion picture — new players took those for minions) -->
					<image href={zoneTile(zoneOf(h.id))} x={h.x - SQRT3 * size * 0.53} y={h.y - size * 1.06}
						width={SQRT3 * size * 1.06} height={size * 2 * 1.06} preserveAspectRatio="none" />
					<SpawnMark c={{ x: h.x, y: h.y }} {size} team={h.t === 'spawnOrange' ? 'orange' : 'blue'} role={meta[h.id]?.m === 'ranged' || meta[h.id]?.m === 'heavy' ? meta[h.id].m as 'ranged' | 'heavy' : 'melee'} dir={meta[h.id]?.dir ?? 0} active={!!activeZone && zoneNames[h.id] === activeZone} />
				{:else if isThrone(h.t)}
					<image href={zoneTile(isSpawn(h.t) ? zoneOf(h.id) : baseTileFor(h.t))} x={h.x - SQRT3 * size * 0.53} y={h.y - size * 1.06}
						width={SQRT3 * size * 1.06} height={size * 2 * 1.06} preserveAspectRatio="none" />
					<image href={spriteFor(h.id, h.t)} x={h.x - SQRT3 * size * 1.06 * 0.36} y={h.y - SQRT3 * size * 1.06 * 0.36}
						width={SQRT3 * size * 1.06 * 0.72} height={SQRT3 * size * 1.06 * 0.72} preserveAspectRatio="xMidYMid meet"
						transform={isSpawn(h.t) && meta[h.id]?.dir ? `rotate(${meta[h.id].dir * 60} ${h.x} ${h.y})` : undefined} />
				{:else}
					<image href={spriteFor(h.id, h.t)} x={h.x - SQRT3 * size * 0.53} y={h.y - size * 1.06}
						width={SQRT3 * size * 1.06} height={size * 2 * 1.06} preserveAspectRatio="none" />
					{#if throneAt[h.id]}
						<image href={throneTile(throneAt[h.id])} x={h.x - SQRT3 * size * 0.53} y={h.y - size * 1.06}
							width={SQRT3 * size * 1.06} height={size * 2 * 1.06} preserveAspectRatio="none" pointer-events="none" />
					{/if}
				{/if}
				<polygon points={poly(h.x, h.y, size)} fill="none" stroke="rgba(6,10,18,.7)" stroke-width="4" stroke-linejoin="round" />
			{/each}
			{/if}

			<!-- the hex a held object would land on, in the viewer's colour -->
			{#if ghostPiece && hoverHex}
				{@const hc = centerOf(hoverHex)}
				<polygon points={poly(hc.x, hc.y, size)} fill={holdColor} fill-opacity=".3" stroke={holdColor} stroke-opacity=".9" stroke-width={size * 0.07} stroke-linejoin="round" pointer-events="none" />
			{/if}

			<!-- area radii (under the pieces): translucent fill + a solid outer edge -->
			{#each areaShapes as a}
				<g pointer-events="none">
					{#each a.cells as c}<polygon points={poly(c.x, c.y, size)} fill={a.color} fill-opacity={a.alpha} />{/each}
					<path d={a.outline} fill="none" stroke={a.color} stroke-width={size * 0.07} stroke-linecap="round" stroke-opacity=".95" />
				</g>
			{/each}

			{#if under}<g pointer-events="none">{@render under({ at: centerOf, size, rot: rotEff })}</g>{/if}

			{#each pieces.filter((q) => !q.attachTo) as p (p.id)}
				{@const base = centerOf(p.hex)}
				{@const off = pieceOffset[p.id] ?? { x: 0, y: 0 }}
				{@const c = { x: base.x + off.x, y: base.y + off.y }}
				{@const sel = selected === p.id || dragId === p.id}
				<g class="piece" class:selectable={!!onMovePiece} class:selected={sel} class:lifted={carryId === p.id && !!hoverHex} class:faded={p.faded} class:hidden={p.hidden || shufHide.includes(p.id)}
					role="button" tabindex="-1" data-piece={p.id}
					aria-label={p.role ? `${p.team === "blue" ? "Titan" : "Atlantean"} ${p.role} minion` : (p.label ?? "piece")}
					transform={rotEff ? `rotate(${-rotEff} ${c.x} ${c.y})` : undefined}
				>
					{#if look === 'island' && !p.role}<circle cx={c.x + size * 0.05} cy={c.y + size * 0.13} r={size * (p.token || p.letter ? 0.7 : 0.77)} fill="#000" fill-opacity=".34" pointer-events="none" />{/if}
					{#if sel}
						<circle class="selring" cx={c.x} cy={c.y} r={size * 0.88} fill="none" stroke="#fde047" stroke-width={size * 0.1} stroke-dasharray="{size * 0.32} {size * 0.22}" pointer-events="none" />
					{/if}
					{@render pieceBody(p, c, sel, p.id)}
				</g>
			{/each}

			{#each attached as p (p.id)}
				{@const host = pieces.find((q) => q.id === p.attachTo)}
				{#if host}
					{@const hc = posOf(host.id, host.hex)}
					{@const ang = ((-45 - rotEff) * Math.PI) / 180 + (badgeIdx[p.id] ?? 0) * 0.62} <!-- upper-right on screen, whatever the board's rotation -->
					{@const c = { x: hc.x + Math.cos(ang) * size * 0.66, y: hc.y + Math.sin(ang) * size * 0.66 }}
					{@const sel = selected === p.id || dragId === p.id}
					{@const art = (p.token && MARKER_ART[p.token]) || tokenImg(p.token)}
					<!-- a marker riding on a hero (poison / bounty): a small badge that moves with them -->
					<g class="piece" class:selectable={!!onMovePiece} class:selected={sel} class:lifted={carryId === p.id && !!hoverHex} role="button" tabindex="-1" data-piece={p.id} aria-label="{p.token ?? 'marker'} on a hero"
						transform={rotEff ? `rotate(${-rotEff} ${c.x} ${c.y})` : undefined}>
						<circle cx={c.x} cy={c.y} r={size * 0.35} fill={sel ? '#fde047' : '#0d1118'} />
						<circle cx={c.x} cy={c.y} r={size * 0.315} fill={p.color ?? '#f4ecd8'} />
						<circle cx={c.x} cy={c.y} r={size * 0.27} fill="#0d1118" />
						{#if art}
							<image href={art} x={c.x - size * 0.27} y={c.y - size * 0.27} width={size * 0.54} height={size * 0.54} preserveAspectRatio="xMidYMid meet" pointer-events="none" />
						{/if}
					</g>
				{/if}
			{/each}

			{#if over}<g pointer-events="none">{@render over({ at: centerOf, size, rot: rotEff })}</g>{/if}

			<!-- pings: rings rippling out from the hex, in the pinger's colour -->
			{#each pings as pg (pg.id)}
				{@const c = centerOf(pg.hex)}
				<g class="ping" pointer-events="none" style="--pc:{pg.color}">
					<circle class="pring" cx={c.x} cy={c.y} r={size * 1.1} stroke-width={size * 0.14} />
					<circle class="pring late" cx={c.x} cy={c.y} r={size * 1.1} stroke-width={size * 0.14} />
					<circle class="pdot" cx={c.x} cy={c.y} r={size * 0.3} />
				</g>
			{/each}

			<!-- the held object's ghost, riding under the cursor (only over real hexes) -->
			{#if ghostPiece && hoverHex}
				<g class="ghost" opacity=".62" pointer-events="none" transform={rotEff ? `rotate(${-rotEff} ${hoverPt.x} ${hoverPt.y})` : undefined}>
					{@render pieceBody(ghostPiece, hoverPt, false, 'ghost')}
				</g>
			{/if}
		</g>
	</svg>
	{#if fit && viewM && rims && effects && shinePieces.length}
		<div class="shines" style:transform={landTf} aria-hidden="true">
			{#each shinePieces as p (p.id)}
				{@const base = centerOf(p.hex)}
				{@const off = pieceOffset[p.id] ?? { x: 0, y: 0 }}
				{@const k = fit.s}
				<!-- a box round the piece, turned back like the piece itself (kept upright on screen); in it the shield's box
				     (see the immune <g> in pieceBody: 76 × 89 of its 150-per-hex units, up and right of the centre) -->
				<span class="shbox" style="left:{((base.x + off.x - size) * k + fit.ox).toFixed(2)}px; top:{((base.y + off.y - size) * k + fit.oy).toFixed(2)}px; width:{(2 * size * k).toFixed(2)}px; height:{(2 * size * k).toFixed(2)}px; transform:rotate({-rotEff}deg)">
					<span class="shine" style="left:{(1.247 * size * k).toFixed(2)}px; top:{(0.187 * size * k).toFixed(2)}px; width:{(size * 0.507 * k).toFixed(2)}px; height:{(size * 0.593 * k).toFixed(2)}px"><i></i></span>
				</span>
			{/each}
		</div>
	{/if}
	{#if fit && viewM && shufList.length}
		<!-- Razzle's shell game: copies of her tokens flying the swaps (see shuffle()) -->
		<div class="shufl" style:transform={landTf} aria-hidden="true">
			{#each shufList as f (f.id + ':' + f.run)}
				{@const p = pieces.find((q) => q.id === f.id)}
				{#if p}
					{@const k = fit.s}
					<span class="shp" style="left:{((f.home.x - size) * k + fit.ox).toFixed(2)}px; top:{((f.home.y - size) * k + fit.oy).toFixed(2)}px; width:{(2 * size * k).toFixed(2)}px; height:{(2 * size * k).toFixed(2)}px" use:shufFly={f}>
						<svg viewBox="{f.home.x - size} {f.home.y - size} {2 * size} {2 * size}">
							<g transform={rotEff ? `rotate(${-rotEff} ${f.home.x} ${f.home.y})` : undefined}>
								{#if look === 'island' && !p.role}<circle cx={f.home.x + size * 0.05} cy={f.home.y + size * 0.13} r={size * (p.token || p.letter ? 0.7 : 0.77)} fill="#000" fill-opacity=".34" />{/if}
								{@render pieceBody(p, f.home, false, 'sh-' + p.id)}
							</g>
						</svg>
					</span>
				{/if}
			{/each}
		</div>
	{/if}
	{#if fit && viewM && (badges.length || swords.length)}
		<div class="badges" class:bob={effects} style:transform={landTf}>
			{#each swords as sw (sw.id)}
				{@const p = pieces.find((q) => q.id === sw.id)}
				{#if p && !shufHide.includes(p.id)}
					{@const base = centerOf(p.hex)}
					{@const off = pieceOffset[p.id] ?? { x: 0, y: 0 }}
					{@const k = fit.s}
					<span class="bbox" style="left:{((base.x + off.x) * k + fit.ox).toFixed(2)}px; top:{((base.y + off.y) * k + fit.oy).toFixed(2)}px; transform:rotate({-rotEff}deg)">
						<span class="bfloat"><SwordBadge total={sw.total} pip={sw.pip ? PIP_HUE[sw.pip] ?? sw.pip : ''} s={size * k} uid={sw.id} onCalc={(el, tap) => showCalc('sw:' + sw.id, el, tap)} /></span>
					</span>
				{/if}
			{/each}
			{#each badges as b (b.id)}
				{@const p = pieces.find((q) => q.id === b.id)}
				{#if p && !shufHide.includes(p.id)}
					{@const base = centerOf(p.hex)}
					{@const off = pieceOffset[p.id] ?? { x: 0, y: 0 }}
					{@const k = fit.s}
					{@const w = size * k * (b.total ? 1.1 : 0.8)}
					<span class="bbox" style="left:{((base.x + off.x) * k + fit.ox).toFixed(2)}px; top:{((base.y + off.y) * k + fit.oy).toFixed(2)}px; transform:rotate({-rotEff}deg)">
						<!-- the bob and the pop-in are on different elements: two transform animations on one element (one of
						     them finished but filling) pushed the bob off the GPU — ~285 ms of main-thread work a second -->
						<span class="bfloat">{#if b.calc}
							<button class="bdg {b.tone} hit" class:tot={b.total} tabindex="-1" aria-label="Defence {b.text}" style="width:{w.toFixed(1)}px; height:{(w * 1.12).toFixed(1)}px; top:{(-size * k * (b.total ? 1.8 : 1.4)).toFixed(1)}px; font-size:{(w * (b.total ? 0.36 : 0.46)).toFixed(1)}px"
								on:pointerenter={(e) => e.pointerType === 'mouse' && showCalc('sh:' + b.id, e.currentTarget)} on:pointerleave={(e) => e.pointerType === 'mouse' && showCalc('sh:' + b.id, null)}
								on:pointerdown|stopPropagation on:click|stopPropagation={(e) => showCalc('sh:' + b.id, e.currentTarget, true)}><b>{b.text}</b>{#if b.pip}<i class="bpip" style="--pc:{PIP_HUE[b.pip] ?? b.pip}"></i>{/if}</button>
						{:else}<span class="bdg {b.tone}" class:tot={b.total} style="width:{w.toFixed(1)}px; height:{(w * 1.12).toFixed(1)}px; top:{(-size * k * (b.total ? 1.8 : 1.4)).toFixed(1)}px; font-size:{(w * (b.total ? 0.36 : 0.46)).toFixed(1)}px"><b>{b.text}</b>{#if b.pip}<i class="bpip" style="--pc:{PIP_HUE[b.pip] ?? b.pip}"></i>{/if}</span>{/if}</span>
					</span>
				{/if}
			{/each}
		</div>
	{/if}
	{#if calcOn && calcNow}<CalcBubble x={calcOn.x} y={calcOn.y} title={calcNow.title} lines={calcNow.lines} total={calcNow.total} note={calcNow.note ?? ''} tone={calcNow.tone} />{/if}
	{#if hoverName}<div class="pname" style="left:{hoverName.x}px; top:{hoverName.y}px; color:{hoverName.color}">{hoverName.text}</div>{/if}
</div>

<style>
	.pname { position: absolute; transform: translate(-50%, calc(-100% - 4px)); pointer-events: none; white-space: nowrap; z-index: 3;
		padding: 2px 9px; border-radius: 999px; font-size: .78rem; background: rgba(9, 13, 22, .88); border: 1px solid rgba(255, 255, 255, .16); box-shadow: 0 4px 12px rgba(0,0,0,.45); text-transform: capitalize; }
	.board-wrap { position: absolute; inset: 0; overflow: hidden; touch-action: none; user-select: none; -webkit-user-select: none; }
	.board-wrap.doodle { background: #6f9ab3; } /* the doodle retheme's flat sea, past what its layer draws */
	.board-wrap.ink { background: #cdb68f; } /* the paper's darkened edge, past the sheet the ink layer draws */
	.board-wrap :global(image) { -webkit-user-drag: none; user-select: none; }
	/* the cursor lives on the PIECES layer, not the wrapper: cursor is inherited, so changing it on .board-wrap (the
	   :active press, holding, pinging) restyled every shape of the island under it — ~5,700 elements, 40–85 ms a click
	   (2026-12-22 speed pass). The island layers ignore the pointer, so the pieces svg on top is all that shows it. */
	.board-wrap.interactive > svg.pieces { cursor: grab; }
	.board-wrap.interactive > svg.pieces:active { cursor: grabbing; }
	svg { position: absolute; inset: 0; width: 100%; height: 100%; }
	svg.land { transform-origin: 0 0; pointer-events: none; overflow: visible; }
	svg.land.moving { will-change: transform; }
	/* Smooth with a graphics card; ~12 steps a second ONLY without one (html.softgpu, see app.postcss — everyone got the
	   steps on 2026-12-22 and it looked choppy): the compositor redraws only when a value changes, and on a PC without GPU compositing each redraw of the board is milliseconds — a smooth 60 fps loop here cost up to a whole core.
	   Every ambient loop steps on the SAME 1/12 s grid (duration ÷ steps = 83.3 ms; `ambient.ts` snaps their starts),
	   so together they still make only 12 frames a second. Keep that ratio when adding one. */
	svg.zone { animation: zonepulse 1.5s var(--amb-io, steps(18, jump-none)) infinite alternate; }
	@keyframes zonepulse { from { opacity: .68; } to { opacity: 1; } }
	@media (prefers-reduced-motion: reduce) { svg.zone { animation: none; } }
	.piece.selectable { cursor: pointer; }
	/* holding something: the closed hand everywhere over the board, and the picked-up
	   piece dims while its ghost rides the cursor */
	svg.pieces.holding, svg.pieces.holding :global(*) { cursor: grabbing !important; }
	.piece.lifted { opacity: .7; }
	.piece.faded, .rim.faded { opacity: .28; }
	.piece.hidden { opacity: 0; } /* a double about to poof in: shown once the cloud covers it */
	.piece.selected circle { filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.6)); }
	svg.pieces.pinging, svg.pieces.pinging :global(*) { cursor: crosshair !important; }
	.ping .pring { fill: none; stroke: var(--pc); transform-box: fill-box; transform-origin: center; animation: pring 1.1s ease-out 3; opacity: 0; }
	.ping .pring.late { animation-delay: .4s; }
	.ping .pdot { fill: var(--pc); stroke: #fff; stroke-width: 1.5; animation: pdot 3.5s ease forwards; }
	@keyframes pring { 0% { transform: scale(.25); opacity: 1; } 100% { transform: scale(1.6); opacity: 0; } }
	@keyframes pdot { 0% { opacity: 0; } 8% { opacity: 1; } 80% { opacity: 1; } 100% { opacity: 0; } }
	.selring { transform-box: fill-box; transform-origin: center; }
	/* minion rims (see `rimPieces`): drawn three times too big and scaled down, so they stay sharp when the board is zoomed in */
	.rims { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; }
	.zonebox { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; }
	.zonebox.moving { will-change: transform; }
	.zonebox > svg.zone { inset: auto; transform: none; }
	.rim { position: absolute; }
	.rim.lifted { opacity: .7; }
	.rim .sh { position: absolute; inset: 1.4%; border-radius: 50%; background: rgba(0, 0, 0, .34); }
	/* the turn is a `transform` animation on an HTML element — that is what the browser hands to the GPU. Measured
	   dead ends: animating the `rotate` property (ran on the main thread: 720 ms of work per second, idle), and
	   spinning a <g> inside the pieces svg (re-processed that svg on every step) */
	.rim .turn { position: absolute; inset: 0; animation: rimturn 18s var(--amb-lin, steps(216)) infinite; } /* 12 steps a second (see svg.zone) */
	.rim .turn.ccw { animation-direction: reverse; }
	.rim .turn svg { position: absolute; inset: -100%; width: 300%; height: 300%; scale: 0.33333; }
	@keyframes rimturn { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
	@media (prefers-reduced-motion: reduce) { .rim .turn { animation: none; } }
	.board-wrap.calm .rim .turn, .board-wrap.calm svg.zone, .board-wrap.rimstill .rim .turn { animation: none; } /* effects off */
	@keyframes spin { to { transform: rotate(360deg); } }
	/* the spirit swirl on a hex to act on: a glowing hex that breathes and wisps that circle it (transform / opacity on
	   html spans only — the GPU's work); drawn three times too big and scaled down, like the rims */
	.marks { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; }
	.mark { position: absolute; }
	.mk { position: absolute; inset: 0; }
	.mk svg { position: absolute; inset: -100%; width: 300%; height: 300%; scale: 0.33333; overflow: visible; }
	.mk .hx { fill: var(--mh); fill-opacity: 0.16; }
	.mk .hxe { fill: none; stroke: var(--mh); stroke-width: 5; stroke-linejoin: round; filter: drop-shadow(0 0 3px var(--mc)) drop-shadow(0 0 7px var(--mc)); }
	.mark.picked .hx { fill-opacity: 0.38; }
	.mark.picked .hxe { stroke: #fff; stroke-width: 8; }
	.mk .wa { fill: var(--mc); opacity: 0.92; filter: drop-shadow(0 0 5px var(--mh)); }
	.mk .wc { fill: var(--mh); }
	.mk .wb { fill: var(--mh); opacity: 0.7; filter: drop-shadow(0 0 4px var(--mc)); }
	.mk .mote { fill: var(--mh); filter: drop-shadow(0 0 4px #fff); }
	/* the shine on an immune heavy's shield: a glint sweeps across it now and then, clipped to the shield's outline */
	.shines { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; }
	.shufl { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; }
	.shp { position: absolute; }
	.shp svg { width: 100%; height: 100%; display: block; overflow: visible; }
	.shbox { position: absolute; }
	/* the minion modifiers: a small shield over each minion that counts, the total over the defender */
	.badges { position: absolute; inset: 0; transform-origin: 0 0; pointer-events: none; z-index: 2; }
	.bbox { position: absolute; width: 0; height: 0; }
	.bdg { position: absolute; left: 0; transform: translateX(-50%); display: grid; place-items: center; animation: bdgin .35s cubic-bezier(.2, 1.5, .4, 1) both; }
	.bdg::before { content: ''; position: absolute; inset: 0; clip-path: polygon(50% 0, 100% 13.5%, 100% 45%, 96% 63%, 83% 83%, 50% 100%, 17% 83%, 4% 63%, 0 45%, 0 13.5%); background: #555; }
	.bdg::after { content: ''; position: absolute; inset: 9%; clip-path: polygon(50% 0, 100% 13.5%, 100% 45%, 96% 63%, 83% 83%, 50% 100%, 17% 83%, 4% 63%, 0 45%, 0 13.5%); background: var(--fill); }
	.bdg b { position: relative; z-index: 1; margin-top: -8%; font-weight: 400; line-height: 1; color: #fff; text-shadow: 0 1px 2px rgba(0, 0, 0, .8); }
	.bdg.up { --fill: linear-gradient(180deg, #47c46e, #17703a); } .bdg.up::before { background: #c9ffd9; }
	.bdg.down { --fill: linear-gradient(180deg, #ef5a4a, #8f1d12); } .bdg.down::before { background: #ffd0c8; }
	.bdg.even { --fill: linear-gradient(180deg, #8a96a6, #47505c); } .bdg.even::before { background: #e5e9ee; }
	.bdg.ghost { --fill: linear-gradient(180deg, #6b7480, #3a4049); opacity: .62; } .bdg.ghost::before { background: #aeb6c0; } .bdg.ghost b { color: #e3e8ee; }
	.bdg.hit { pointer-events: auto; cursor: help; padding: 0; border: 0; background: none; font: inherit; color: inherit; }
	/* the gem: an item counts in this number (the colour of the card behind it) */
	.bpip { position: absolute; right: 2%; bottom: 8%; z-index: 2; width: 26%; height: 23%; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); background: #1a1308; }
	.bpip::after { content: ''; position: absolute; inset: 22%; clip-path: inherit; background: var(--pc); }
	.bdg.tot::before { background: linear-gradient(180deg, #fff3cf, #d8b36a); }
	.bfloat { position: absolute; left: 0; top: 0; width: 0; height: 0; }
	.badges.bob .bfloat { animation: bdgbob 2.2s ease-in-out .35s infinite; }
	@keyframes bdgin { from { transform: translateX(-50%) translateY(6px) scale(.3); opacity: 0; } }
	@keyframes bdgbob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
	@media (prefers-reduced-motion: reduce) { .bdg, .bfloat { animation: none !important; } }
	.shine { position: absolute; overflow: hidden; clip-path: polygon(50% 0, 100% 13.5%, 100% 45%, 96% 63%, 83% 83%, 50% 100%, 17% 83%, 4% 63%, 0 45%, 0 13.5%); }
	.shine i { position: absolute; top: -20%; bottom: -20%; left: 0; width: 45%; background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.85) 50%, transparent); transform: translateX(-120%) skewX(-12deg);
		animation: shieldglint 3.5s var(--amb-io, steps(13)) infinite; } /* on the 1/12 s grid: the sweep = 13 steps */
	@keyframes shieldglint { 0%, 54.762% { transform: translateX(-120%) skewX(-12deg); } 85.714%, 100% { transform: translateX(260%) skewX(-12deg); } }
	@media (prefers-reduced-motion: reduce) { .shine i { animation: none; opacity: 0; } }
	.mk.base { animation: markpulse 1.75s var(--amb-io, steps(21, jump-none)) infinite; }
	.mk.spin { animation: rimturn 4.5s var(--amb-lin, steps(54)) infinite; }
	.mk.spin.rev { animation-duration: 7s; animation-direction: reverse; }
	@keyframes markpulse { 0%, 100% { opacity: 0.65; } 50% { opacity: 1; } }
	@media (prefers-reduced-motion: reduce) { .mk.base, .mk.spin { animation: none; } }
	.board-wrap.calm .mk.base, .board-wrap.calm .mk.spin { animation: none; }
</style>

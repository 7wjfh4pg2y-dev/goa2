<script lang="ts">
	import { DRAFT_SPLASH_MS } from '$lib/DraftSplash.svelte';
	import { inPlay } from '$lib/busy';
	import { warmSplashes } from '$lib/warmArt';
	import { uiScale } from '$lib/layout';
	import { teamName, aTeam } from '$lib/teams';
	import { sweepJournals } from '$lib/recorder';
	import { onMount, onDestroy, tick } from 'svelte';
	import { replaceState, pushState, goto as gotoPage } from '$app/navigation';
	import { page } from '$app/stores';
	import { browser } from '$app/environment';
	import { base } from '$app/paths';
	import { writable, get, type Readable } from 'svelte/store';
	import logoImage from '$lib/images/goa-logo.webp';
	import coinOrange from '$lib/images/hud/tiebreaker_orange.webp';
	import coinBlue from '$lib/images/hud/tiebreaker_blue.webp';
	import { reveal } from '$lib/transitions';
	import { role, tryAdmin, enterAsPlayer, signOut, leaveRole, gmActive } from '$lib/role';
	import { availableMaps, setPublished, type MapChoice, type GameMap } from '$lib/maps';
	import { loadPublished } from '$lib/mapstore';
	import { announceRoom, browseRooms, type RoomInfo, type SeatInfo } from '$lib/lobby';
	import { cameBack } from '$lib/nav';
	import { claimIdentity, tabClientId, writeTicket, clearTicket, type ResumeTicket } from '$lib/identity';
	import { colorMoves } from '$lib/seatcolor';
	import {
		joinMatch,
		initialMatchState,
		wavesFor,
		lifeFor,
		colorHex,
		PLAYER_COLORS,
		teamForSeat,
		buildDraft,
		placeHeroes,
		placeMinions,
		buildSeatMap,
		seatedPicks,
		draftPoolMin,
		DRAFT_SYSTEMS,
		DRAFT_LABELS,
		DRAFT_SUBS,
		DRAFT_BLURBS,
		type MatchState,
		type Player,
		type MatchSession,
		type ConnStatus,
		type Team,
		type DraftSystem,
		nameKey,
		cachedRoom,
		mapMaxSeats,
		settingsPatch
	} from '$lib/match';
	import { HEROES, HEROES_ALPHA, draftable, FOUR_STAR_LIVE } from '$lib/heroes';
	import { initCards } from '$lib/cards/cardstate';
	import HeroDraft from '$lib/HeroDraft.svelte';
	import GameView from '$lib/GameView.svelte';
	// the pre-game screens: the Tide theme (tide.css is global; pregame.css adds what only these screens use)
	import '$lib/ui/pregame.css';
	import SeaBackdrop from '$lib/ui/SeaBackdrop.svelte';
	import Landing from '$lib/landing/Landing.svelte';
	import Matches from '$lib/landing/Matches.svelte';
	import { buildFeed, statsOfGame } from '$lib/landing/feed';
	import { supabase } from '$lib/supabase';
	import { goto } from '$app/navigation';
	import Icon from '$lib/ui/Icon.svelte';

	type Mode = 'landing' | 'admin' | 'adminhub' | 'menu' | 'create' | 'join' | 'lobby' | 'draft' | 'game';
	let mode: Mode = 'landing';
	$: inPlay.set(mode === 'lobby' || mode === 'draft' || mode === 'game' || editing);
	// hero select's paintings start downloading while people sit in the lobby (warmArt.ts), in the grid's order
	$: if (session && (mode === 'lobby' || mode === 'draft') && $state?.draftStars) warmSplashes(HEROES_ALPHA.filter((hr) => draftable(hr, $state.draftStars, !!$state.draftLab)).map((hr) => hr.id));
	let notice = '';

	// admin
	let pw = '';
	let pwError = false;
	let busy = false;

	// create/join settings
	let name = '';
	let room = '';
	let ruleset: 'quick' | 'long' | 'custom' = 'quick';
	let playerCount = 4;
	let customWaves = 3;
	let customLife = 6;
	// Custom starts from whatever was showing; the ± on the waves / Life counts edit it in place
	function goCustom() { if (ruleset !== 'custom') { customWaves = previewWaves; customLife = previewLife; ruleset = 'custom'; } }
	function stepWaves(d: number) { goCustom(); customWaves = Math.min(7, Math.max(1, customWaves + d)); }
	function stepLife(d: number) { goCustom(); customLife = Math.min(10, Math.max(3, customLife + d)); }
	let draftSystem: DraftSystem = 'all-pick';
	let labRules = false; // GMs: Lab rules = the 1–3★ card automation still in the lab (autocards.ts); these games aren't recorded
	let draftStars = [1, 2, 3]; // 4★ is the host's pick (live for everyone since 2026-10-22)
	let maps: MapChoice[] = [];
	let mapId = '';

	// lobby / session
	let color = 'spectator';
	let ready = false;
	let joinError = '';
	let joining = false;
	let seatNotice = ''; // transient toast for seat-takeover grant/deny
	// a notice (room closed, kicked…) floats as a toast — it never pushes a window — and clears itself
	let noticeTimer: ReturnType<typeof setTimeout> | null = null;
	$: if (notice) { if (noticeTimer) clearTimeout(noticeTimer); noticeTimer = setTimeout(() => (notice = ''), 8000); }
	// the crest glides between its big (landing) and small sizes: one transform animation from the old
	// box to the new one (FLIP), so nothing re-lays out frame by frame
	let homeEl: HTMLElement | null = null;
	let crestWasBig: boolean | null = null;
	$: crestFlip(mode === 'landing');
	function crestFlip(big: boolean) {
		const el = homeEl;
		if (crestWasBig === null || big === crestWasBig || !el) { crestWasBig = big; return; }
		crestWasBig = big;
		const from = el.getBoundingClientRect();
		tick().then(() => {
			const to = el.getBoundingClientRect();
			if (!to.width || !el.animate) return;
			const dx = from.left - to.left, dy = from.top - to.top, k = from.width / to.width;
			el.animate([{ transform: `translate(${dx}px, ${dy}px) scale(${k})` }, { transform: 'none' }],
				{ duration: 650, easing: 'cubic-bezier(0.22, 0.8, 0.22, 1)' });
		});
	}
	// the Create screen's map window: step through the maps
	function cycleMap(d: number) {
		if (maps.length < 2) return;
		const i = Math.max(0, maps.findIndex((m) => m.id === mapId));
		mapId = maps[(i + d + maps.length) % maps.length].id;
	}
	// the player counts this map has hero spawn points for (never fewer than 4 seats); a bigger pick drops to the most it takes
	$: maxSeats = Math.max(4, mapMaxSeats(chosenMap?.data));
	$: if (playerCount > maxSeats) playerCount = [4, 6, 8, 10].filter((n) => n <= maxSeats).pop() ?? 4;
	let session: MatchSession | null = null;
	let players: Readable<Player[]> = writable([]);
	let state: Readable<MatchState> = writable(initialMatchState());
	let connStatus: Readable<ConnStatus> = writable('connecting');
	let copied = false;
	let pick = ''; // colour chosen before flipping in (while still unseated)

	// coin-flip animation (each player flips their own team on joining)
	let coinShown = false;
	let coinRot = 0; // accumulated rotation (deg); lands on orange (mult of 360) or blue (+180)
	let coinDone = false;
	// Menus, lobby and hero select are laid out on a virtual ~1440×900 canvas and
	// scaled to fit the window, so a big laptop, a MacBook and an iPad all see the
	// same proportions (only the spare width changes with the aspect ratio). The
	// board (GameView) is already fluid and isn't scaled.
	let ui = 1;
	// desktop: a virtual 1440×900 canvas scaled to fit. Phones (≤760px wide) render at
	// real size instead — their own portrait CSS takes over (see @media max-width 760px).
	let mobile = false; // phone layout (≤760px wide): also tells the backdrop how to stage the island
	let portrait = false; // a tablet held upright: the menu column is centred over the island
	// a phone on its side (short and wide): the desktop layout, never the portrait phone one. The lobby and hero select
	// are laid out on a SHORTER canvas there (600 tall instead of 900), so their words stay readable.
	let land = false;
	let uiL = 1; // the lobby / hero select scale on a phone on its side
	const fitUi = () => { if (browser) { land = innerWidth > innerHeight && innerHeight <= 520; mobile = innerWidth <= 760 && !land; portrait = innerWidth < innerHeight; ui = mobile ? 1 : uiScale(innerWidth, innerHeight); uiL = land ? Math.min(innerWidth / 1100, innerHeight / 600) : ui; } };
	fitUi();
	let coinCaption = '';
	let coinPending = 'Flipping…'; // caption while the coin spins
	let coinSide: Team = 'orange'; // where this flip lands (tints the caption once it has)
	let coinLabel = 'Coin flip'; // the small heading over the coin
	let coinSub = ''; // a quiet second line once it has landed

	// reconnect/resume: each tab keeps an expiring "resume ticket" for the room
	// it's in (identity.ts), so a refresh — or reopening a closed tab — rejoins
	// as the same player, while other tabs stay separate players. resumeSeed lets
	// a lone creator whose room emptied out while away recreate it.
	let myId = ''; // this tab's player id (claimed on mount)
	let pendingColor = '';
	let pendingSeat = -1;
	let resumeSeed: MatchState | null = null;
	function writeActive(patch: Partial<ResumeTicket>) {
		if (!myId) myId = tabClientId();
		writeTicket(myId, patch, { room, name, color, seat: mySeat, creator: false, seed: null });
	}
	function clearActive() { clearTicket(myId || tabClientId()); }
	// remember the last room the player was in so the Join screen can prefill the
	// code (kept even after an intentional Leave, so getting back is one tap)
	const LAST_ROOM = 'goa2-last-room';
	function rememberRoom(r: string) { try { if (r) localStorage.setItem(LAST_ROOM, r); } catch {} }
	function lastRoom(): string { try { return localStorage.getItem(LAST_ROOM) || ''; } catch { return ''; } }

	// public room directory
	let roomHandle: ReturnType<typeof announceRoom> | null = null;
	let browseHandle: ReturnType<typeof browseRooms> | null = null;
	let openRooms: RoomInfo[] = [];
	// the landing screen: the games on now (the directory) + the latest finished games (goa2_games)
	// eslint-disable-next-line @typescript-eslint/no-explicit-any
	let replayRows: any[] = [];
	$: feed = buildFeed(openRooms, name, replayRows);
	// the doors open once per tab; back on the landing later = straight onto the games
	const DOORS_KEY = 'goa2-doors-open';
	let doorsOpen = false;
	let matchesOpen = false; // the landing's Matches window
	try { doorsOpen = typeof sessionStorage !== 'undefined' && sessionStorage.getItem(DOORS_KEY) === '1'; } catch { /* private mode */ }
	function doorsShut() { doorsOpen = false; try { sessionStorage.removeItem(DOORS_KEY); } catch { /* ignore */ } }
	function doorsOpened() { doorsOpen = true; try { sessionStorage.setItem(DOORS_KEY, '1'); } catch { /* ignore */ } }
	// the landing waits for the games before it shows any strips (a refresh used to flash six random heroes, then the
	// real game). The last list is kept, so a refresh shows it at once; the rooms on now get a moment to answer.
	const FEED_KEY = 'goa2-feed';
	let replaysIn = false, roomsIn = false, feedWait = false;
	$: feedReady = replaysIn && (roomsIn || feedWait);
	try { const c = JSON.parse(localStorage.getItem(FEED_KEY) ?? 'null'); if (Array.isArray(c)) { replayRows = c; replaysIn = true; } } catch { /* none kept */ }
	async function loadReplays() {
		setTimeout(() => (feedWait = true), 1200);
		setTimeout(() => (replaysIn = true), 5000); // never wait longer than this for the record
		try {
			// the record parts the league reads (not the log) — one game's own numbers only: its facts and each hero's K / D
			const L = await import('$lib/league');
			const { data } = await supabase.from('goa2_games').select(L.LEAGUE_SELECT).order('ended_at', { ascending: false }).limit(4); // 3 shown, one spare
			if (!Array.isArray(data)) return;
			replayRows = data.map((r) => {
				const row = L.rowOfSelect(r);
				let stats;
				try { const g = L.gameOfRow(row); if (g) stats = statsOfGame(g); } catch { /* no numbers for this one */ }
				return { id: row.id, room: row.room, ended_at: row.ended_at, winner: row.winner, reason: row.reason, rounds: row.rounds, players: row.data?.players, evv: row.data?.evv, final: row.data?.final as { cards?: Record<string, unknown> } | undefined, stats };
			});
			try { localStorage.setItem(FEED_KEY, JSON.stringify(replayRows)); } catch { /* full / private */ }
		} catch { /* no replays: the landing shows the games on now */ }
		replaysIn = true;
	}
	const paintLanding = (cv: HTMLCanvasElement, w: number, h: number) => (sea ? sea.paintPicture(cv, w, h, { t: 0, r: 0, b: 0, l: 0 }, 0.5) : Promise.resolve(false));
	// Play on the landing opens Create game straight away (2026-12-22, the user); its Back returns to the landing
	let fromLanding = false;
	$: if (mode === 'menu' || mode === 'adminhub') fromLanding = false;
	function landTo(m: 'create' | 'join', code = '') {
		goPlayer();
		fromLanding = true; flipRoom = '';
		if (m === 'join') { room = code; joinError = ''; }
		mode = m;
	}

	// "Flip for a team" on an open game of the landing (2026-12-24, the user): into that room, then the lobby's own team
	// flip by itself. With a name saved it goes straight in; without one the Join form asks for it first
	let flipRoom = '';
	$: flipsIn = !!flipRoom && room.trim().toUpperCase() === flipRoom;
	function landFlip(code: string) {
		landTo('join', code);
		flipRoom = code.trim().toUpperCase();
		if (name.trim()) joinGame();
	}
	// once we're in the lobby AND can see who sits where (presence comes separately from the room's state)
	$: if (flipRoom && session && (mode === 'draft' || mode === 'game')) flipRoom = ''; // it began without us
	$: if (flipsIn && session && mode === 'lobby' && $players.some((p) => p.id === $state.host)) flipOnArrival();
	function flipOnArrival() {
		const s = session;
		flipRoom = '';
		setTimeout(() => {
			if (session !== s || mode !== 'lobby' || mySeat >= 0) return;
			if (seatedCount >= seatCount) { seatNotice = 'The last seat was just taken.'; setTimeout(() => (seatNotice = ''), 3500); return; }
			flipForTeam();
		}, 700);
	}

	// Create | Join at the top of both screens (2026-12-23, the user): Play opens Create, a tap here switches. Each side
	// starts with its own room code: a fresh one to create, the last room played to join (manageBrowse fills it in)
	function playTab(m: 'create' | 'join') {
		if (m === mode || joining) return;
		joinError = ''; flipRoom = '';
		if (m === 'create') randomRoom(); else room = '';
		mode = m;
	}

	// measured heights → animated stage
	let h: Record<string, number> = {};
	$: stageH = h[mode] ?? 0;

	// keep the screen in this history entry, so Back from another page lands here again
	let homeReady = false;
	let keptAt = '';
	// leaving the landing for the menus / GM tools is a history step of its own, so the browser's Back comes back to it
	$: if (homeReady && mode !== keptAt && (mode === 'landing' || mode === 'admin' || mode === 'adminhub' || mode === 'menu' || ((mode === 'create' || mode === 'join') && fromLanding))) {
		const push = keptAt === 'landing' && mode !== 'landing';
		keptAt = mode;
		try { (push ? pushState : replaceState)(base + '/', { home: mode }); } catch { /* router not ready */ }
	}
	// Back / Forward between those history steps
	// (on the browser's own popstate only — a reactive line on $page.state fought the screen changes it caused)
	function onPop() { setTimeout(() => popHome(($page.state as { home?: string })?.home), 0); }
	function popHome(h?: string) {
		if (!homeReady || !h || h === mode || h === keptAt) return;
		if (h === 'landing' && (mode === 'admin' || mode === 'adminhub' || mode === 'menu' || mode === 'join' || mode === 'create')) { keptAt = 'landing'; goHome(); }
		else if (mode === 'landing' && h === 'menu') { keptAt = h; goPlayer(); }
		else if (mode === 'landing' && (h === 'adminhub' || h === 'admin')) { keptAt = h; mode = gmActive() ? 'adminhub' : 'admin'; }
	}
	const goLearn = () => void gotoPage(base + '/learn');

	function randomRoom() { room = Math.random().toString(36).slice(2, 6).toUpperCase(); }
	function ensureLoaded() {
		if (!maps.length) { maps = availableMaps(); mapId = maps[0]?.id ?? ''; }
		try { name ||= localStorage.getItem('goa2-name') ?? ''; } catch {}
	}

	onMount(() => {
		sweepJournals();
		void loadReplays();
		ensureLoaded(); // the maps: the backdrop shows the island from the first screen on
		// maps published from the editor (every host's); the list keeps whichever map was picked
		loadPublished().then((r) => {
			if (r.status !== 'ready') return;
			setPublished(r.maps);
			const keep = mapId; maps = availableMaps();
			mapId = maps.some((m) => m.id === keep) ? keep : maps[0]?.id ?? '';
		});
		// shareable link ?room=CODE → jump straight to Join, prefilled
		const q = new URLSearchParams(location.search).get('room');
		// coming BACK from a GM / learn page: reopen the screen we left (kept in this history entry, or ?at=)
		const at = (cameBack() ? ($page.state as { home?: string })?.home : undefined) ?? new URLSearchParams(location.search).get('at');
		if (!q && (at === 'adminhub' || at === 'menu') && (at !== 'adminhub' || gmActive())) {
			enterAsPlayer(); mode = at;
			ensureLoaded();
		}
		homeReady = true;
		if (q) {
			enterAsPlayer();
			ensureLoaded();
			room = q.toUpperCase();
			mode = 'join';
		}
		// work out who this tab is; if it was in a room (refresh, or reopening a
		// closed tab within the ticket's lifetime), rejoin it as the same player
		let alive = true;
		void claimIdentity().then(({ id, ticket }) => {
			if (!alive) return;
			myId = id;
			if (ticket && !q && !session) resume(ticket);
		});
		// keep this tab's resume ticket fresh while it's in a room
		const beat = setInterval(() => { if (session) writeActive({}); }, 60_000);
		return () => { alive = false; clearInterval(beat); };
	});

	// rejoin a room after a refresh / tab reopen, as the same player
	function resume(active: ResumeTicket) {
		enterAsPlayer();
		ensureLoaded();
		name = active.name || name;
		room = active.room;
		rememberRoom(room);
		pendingColor = active.color && active.color !== 'spectator' ? active.color : '';
		pendingSeat = typeof active.seat === 'number' ? active.seat : -1;
		resumeSeed = active.creator ? (active.seed as MatchState | null) : null; // fallback if room emptied out
		joinError = '';
		joining = true;
		session = joinMatch(room, { name, color: 'spectator' }, {});
		bindSession(false);
	}
	onDestroy(() => {
		session?.leave();
		roomHandle?.leave();
		browseHandle?.leave();
		if (calmT) clearTimeout(calmT);
		if (picT) clearTimeout(picT);
		crestTs.forEach(clearTimeout);
	});

	$: chosenMap = maps.find((m) => m.id === mapId) ?? maps[0];
	// (a map may carry its own wave counts per game length — the same rule initialMatchState applies)
	const mapWaves = (m: GameMap | null | undefined, len: 'quick' | 'long') => m?.waves?.[len] ?? wavesFor(len);
	$: previewWaves = ruleset === 'custom' ? customWaves : mapWaves(chosenMap?.data, ruleset);
	$: previewLife = ruleset === 'custom' ? customLife : lifeFor(ruleset, playerCount);
	// draft pool sizing: eligible heroes must cover the chosen system for the seats
	function toggleStar(s: number) {
		if (s === 4 && !fourOpen) return; // 4★ heroes: GMs (the lab) until one is live
		draftStars = draftStars.includes(s) ? draftStars.filter((x) => x !== s) : [...draftStars, s].sort();
	}
	// 4★: open to everyone once a hero is live; a GM also gets the ones in the lab (a test room)
	$: gmCreate = $role === 'admin';
	$: fourOpen = gmCreate || FOUR_STAR_LIVE.length > 0;
	$: if (!fourOpen && draftStars.includes(4)) draftStars = draftStars.filter((x) => x !== 4);
	$: eligibleCount = HEROES.filter((h) => draftable(h, draftStars, gmCreate)).length;
	$: poolNeed = draftPoolMin(draftSystem, playerCount);
	$: poolShort = eligibleCount < poolNeed;
	$: shareLink = browser && room ? `${location.origin}${base}/?room=${room}` : '';

	// --- lobby derived ---
	$: me = session ? $players.find((p) => p.id === session!.clientId) : undefined;
	$: iAmHost = session ? $state.host === session.clientId : false;
	function toggleTouchDrag() { if (iAmHost && session) session.act($state.touchDrag ? 'locked piece dragging on touch screens' : 'let touch screens drag pieces', { touchDrag: !$state.touchDrag }); }
	// the host's board options, as the lobby shows them
	// the release plays on the classic board, still, for now (the island in the game and its
	// host switches come with the board step) — so the lobby shows exactly that board
	$: seatCount = $state.seats;
	$: half = Math.floor(seatCount / 2);
	// a player is "playing" once they hold a real seat (seat >= 0)
	$: seated = $players.filter((p) => p.seat >= 0 && p.seat < seatCount);
	$: spectators = $players.filter((p) => p.seat < 0);
	$: seatedCount = seated.length;
	$: allReady = seatedCount >= 1 && seated.every((p) => p.ready);
	$: mySeat = me?.seat ?? -1;
	$: myTeam = teamForSeat(mySeat, seatCount);
	// seat index → occupying player (last write wins on the rare collision)
	$: bySeat = (() => { const m: Record<number, Player> = {}; for (const p of $players) if (p.seat >= 0 && p.seat < seatCount && !m[p.seat]) m[p.seat] = p; return m; })();
	$: takenSeats = new Set($players.filter((p) => p.id !== session?.clientId && p.seat >= 0).map((p) => p.seat));
	$: takenColors = new Set($players.filter((p) => p.id !== session?.clientId && p.color !== 'spectator').map((p) => p.color));
	// first colour not taken by someone else (called on demand, not reactive, to
	// avoid a freeColor↔color reactive cycle)
	// the order colours are handed out in: the first 14 (the brightest, easiest to tell apart)
	// before the seven added on 2026-12-22 (maroon / chocolate / forest are dark, so last)
	const LATE_COLORS = new Set(['olive', 'mint', 'lavender', 'indigo', 'forest', 'chocolate', 'maroon']);
	const DEAL_COLORS = [...PLAYER_COLORS.filter((c) => !LATE_COLORS.has(c.id)), ...[...LATE_COLORS].map((id) => PLAYER_COLORS.find((c) => c.id === id)!)];
	function firstFreeColor(): string {
		return DEAL_COLORS.find((c) => !takenColors.has(c.id) && c.id !== color)?.id
			?? DEAL_COLORS.find((c) => !takenColors.has(c.id))?.id ?? DEAL_COLORS[0].id;
	}
	// Two players sitting down together can both take the first free colour (each picked
	// before the other's presence arrived). Settle it the same way on every client
	// (seatcolor.ts: whoever took the colour first keeps it, the other moves on) — but only
	// once my own presence shows the colour I hold, so a move is never made twice. Not in
	// the game: by then the hero pieces carry their colours.
	$: if (session && me && !$state.started && color !== 'spectator' && me.color === color) settleColor($players);
	function settleColor(list: Player[]) {
		const to = colorMoves(list, DEAL_COLORS.map((c) => c.id))[session!.clientId];
		if (!to) return;
		color = to;
		session!.setSelf({ color: to });
		writeActive({ color: to });
	}
	$: orangeSeats = Array.from({ length: half }, (_, i) => i);
	$: blueSeats = Array.from({ length: seatCount - half }, (_, i) => half + i);
	$: orangeCount = seated.filter((p) => p.seat < half).length;
	$: blueCount = seatedCount - orangeCount;

	// --- how the screens are staged (presentation only) ---
	// landing → join share one left column (crest + a stage of steps); create and lobby are their own screens
	$: family = mode === 'landing' || mode === 'admin' || mode === 'adminhub' || mode === 'menu' || mode === 'join';
	// the island behind: large beside the column, pushed away and dimmed behind a form
	$: bgScene = (mode === 'landing' ? 'landing' : mode === 'lobby' ? 'lobby' : mode === 'create' || ((mobile || portrait) && (mode === 'join' || mode === 'admin')) ? 'form' : 'menu') as 'landing' | 'menu' | 'form' | 'lobby';
	// the island behind only redraws when the map's CONTENT changes: the room's copy of the chosen map is a new
	// object, and redrawing ~5k island shapes for the same board was most of the Create game hitch
	let bgMap: GameMap | null = null;
	let bgKey = '';
	$: setBgMap((mode === 'lobby' ? $state.map : null) ?? chosenMap?.data ?? null);
	function setBgMap(m: GameMap | null) {
		if (m === bgMap) return;
		const k = m ? JSON.stringify(m) : '';
		if (k !== bgKey || !bgMap) { bgKey = k; bgMap = m; }
	}
	// the lobby's caption under the live board: the real numbers of this room
	$: lobbyMapName = $state.map?.name?.trim() || maps.find((m) => m.id === $state.mapId)?.label || 'The board';
	$: lobbyWaves = $state.wavesMax;
	$: lobbyLife = $state.lifeMax;
	$: lobbyLength = lobbyLife === lifeFor('quick', seatCount) && lobbyWaves === mapWaves($state.map, 'quick') ? 'Quick game'
		: lobbyLife === lifeFor('long', seatCount) && lobbyWaves === mapWaves($state.map, 'long') ? 'Long game' : 'Custom game';
	// The Create form's map and the lobby's board are PICTURES of the backdrop's island (BoardCanvas.paintPicture:
	// one canvas, the whole island fitted inside the frame clear of its caption) — not second live boards (~2k svg
	// nodes each, the Create game hitch). Painted a beat after the screen opens, so the click stays light; again
	// when the map or the frame's size changes.
	let sea: SeaBackdrop | null = null;
	// Landing (desktop, landscape): the crest sits centred between the screen's left edge and the island's, sized to
	// that gap. `crestL` = the island's left edge in design px (0 = unknown → the CSS default).
	let crestL = 0;
	let crestTs: ReturnType<typeof setTimeout>[] = [];
	function measureCrest() {
		crestTs.forEach(clearTimeout);
		// the backdrop stages the island once it has measured itself, so look again a moment later
		crestTs = [0, 120, 500].map((d) => setTimeout(() => {
			const r = !mobile && !portrait ? sea?.islandRect() : null;
			crestL = r ? r.left / ui : 0;
		}, d));
	}
	$: if (bgMap && sea) measureCrest();
	$: crestW = crestL ? Math.round(Math.max(240, Math.min(400, crestL * 0.62))) : 0;
	let createPic: HTMLCanvasElement | null = null, lobbyPic: HTMLCanvasElement | null = null;
	let cw = 0, ch = 0, lw = 0, lh = 0;
	$: pic = mode === 'create' ? { el: createPic, w: cw, h: ch, inset: mobile ? { t: 2, r: 2, b: 2, l: 2 } : { t: 6, r: 6, b: 24, l: 6 }, sea: 0.4 }
		: mode === 'lobby' ? { el: lobbyPic, w: lw, h: lh, inset: mobile ? { t: 3, r: 3, b: 36, l: 3 } : { t: 8, r: 8, b: 50, l: 8 }, sea: 1.35 }
		: null;
	$: schedulePic(pic, bgKey);
	let picEl: HTMLCanvasElement | null = null, picKey = '';
	let picT: ReturnType<typeof setTimeout> | null = null;
	function schedulePic(p: typeof pic, mapKey: string) {
		if (!p?.el || !p.w || !p.h || !mapKey) return;
		const el = p.el, k = `${mapKey}|${p.w}x${p.h}`;
		if (el === picEl && k === picKey) return;
		if (picT) clearTimeout(picT);
		picT = setTimeout(async () => {
			picT = null;
			if (await sea?.paintPicture(el, p.w, p.h, p.inset, p.sea)) { picEl = el; picKey = k; el.classList.add('on'); }
		}, el === picEl ? 60 : 320);
	}
	// The sea moves only on the landing screens and in the game: on Create and in the lobby it is still (it stops a
	// beat after the Create form opens, in a frame of its own, and stays still into the lobby).
	let seaCalm = false;
	let calmT: ReturnType<typeof setTimeout> | null = null;
	$: armCalm(mode === 'create' || mode === 'lobby');
	function armCalm(still: boolean) {
		if (calmT) clearTimeout(calmT);
		calmT = null;
		if (!still) seaCalm = false;
		else if (!seaCalm) calmT = setTimeout(() => (seaCalm = true), 900);
	}
	const initial = (n: string) => (n.trim()[0] ?? '?').toUpperCase();
	$: myColorLabel = PLAYER_COLORS.find((c) => c.id === (mySeat < 0 ? pick : color))?.label ?? '';

	// react to shared game transitions. The tie-breaker coin plays first (on Begin);
	// once it lands the host builds the draft, so everyone enters the draft screen,
	// then the board when the draft is done.
	$: if (mode === 'lobby' && $state.draft && !$state.started && !coinShown) mode = 'draft';
	$: if ((mode === 'lobby' || mode === 'draft') && $state.started && !coinShown) mode = 'game';
	$: if ((mode === 'lobby' || mode === 'draft' || mode === 'game') && $state.closed) bail(/GM tools/.test($state.log.at(-1)?.text ?? '') ? 'A GM closed the game.' : 'The host closed the game.');
	// host sets the board up once, when it first appears: the minions stand ready and
	// every hero waits off the board until its player places it on a base spawn point
	$: if (mode === 'game' && iAmHost && session && $state.draft && !Object.keys($state.pieces).length && !$state.toSpawn) {
		const s = get(state);
		session.update({
			pieces: placeMinions(s),
			toSpawn: placeHeroes(s, get(players)),
			// only the seated get a deck: a watcher never plays (an old draft may hold a watcher's pick)
			cards: initCards(seatedPicks(s, get(players))),
			// keep owners recorded at draft start (someone may be mid-reconnect)
			seatMap: { ...(s.seatMap ?? {}), ...buildSeatMap(get(players), s.seats) }
		});
	}

	// put the room down — EVERY way out goes through here, so a join or resume that was
	// still in progress ends with it (a `joining` left true kept the Join button on
	// "Joining…" for the rest of the page's life)
	function closeSession() {
		session?.leave();
		session = null;
		roomHandle?.leave();
		roomHandle = null;
		joining = false;
		resumeSeed = null;
	}
	function bail(msg: string) {
		closeSession();
		clearActive();
		leaveRole(); // leaving a room = back to the landing (2026-12-22, the user); a GM unlock stays
		notice = msg;
		mode = 'landing';
	}

	// host keeps the directory entry in sync with the room
	// the directory also says where the room is (lobby / hero select / round N) and who is seated —
	// the seat OWNERS once the draft has begun, so a dropped player finds their game under Rejoin
	$: roomNames = $state.seatMap && Object.keys($state.seatMap).length
		? Object.values($state.seatMap).map((o) => o.name)
		: $players.filter((p) => p.seat >= 0).map((p) => p.name);
	$: roomPhase = ($state.started ? 'game' : $state.draft ? 'draft' : 'lobby') as 'game' | 'draft' | 'lobby';
	// …and each seat's player, hero and colour (the landing screen draws the game from it)
	$: roomSeats = (() => {
		const out: (SeatInfo | null)[] = [];
		for (let i = 0; i < seatCount; i++) {
			const owner = $state.seatMap?.[String(i)];
			const p = owner ? $players.find((q) => q.id === owner.id) : bySeat[i];
			const id = owner?.id ?? p?.id;
			const n = owner?.name ?? p?.name;
			out.push(n ? { n, h: (id && $state.draft?.picks?.[id]) || null, c: colorHex(p?.color ?? '') } : null);
		}
		return out;
	})();
	$: roomExtra = { seatInfo: roomSeats, turn: $state.started ? $state.turn : undefined, lane: $state.started ? $state.lane ?? 1 : undefined, life: $state.started ? [$state.life.orange, $state.life.blue] as [number, number] : undefined, lifeMax: $state.lifeMax, rules: { map: $state.map?.name, waves: $state.wavesMax, life: $state.lifeMax, draft: $state.draftSystem, stars: $state.draftStars }, since: $state.gameId ? parseInt($state.gameId, 36) || undefined : undefined };
	$: if (roomHandle) roomHandle.update({ count: seatedCount, started: $state.started, phase: roomPhase, round: $state.round, names: roomNames, ...roomExtra });

	// (host hand-over lives in match.ts: a grace period, seat order, an epoch so a stale
	// update can't undo it, and the creator takes the role back when they're here)

	// whoever is host keeps the room in the public directory (covers handoff),
	// in every in-game phase so it stays discoverable/spectatable throughout
	$: if (browser && session && iAmHost && !roomHandle && (mode === 'lobby' || mode === 'draft' || mode === 'game')) {
		roomHandle = announceRoom({ room, host: name, seats: $state.seats, count: seatedCount, started: $state.started, phase: roomPhase, round: $state.round, names: roomNames, ...roomExtra });
	}

	// browse open rooms only while on the Join screen
	function manageBrowse(m: Mode) {
		if (m === 'join' || m === 'landing') {
			if (m === 'join' && !room.trim()) room = lastRoom(); // prefill the last room so no retyping
			if (!browseHandle) browseHandle = browseRooms((rs) => { openRooms = rs; roomsIn = true; });
		} else if (browseHandle) {
			browseHandle.leave();
			browseHandle = null;
			openRooms = [];
		}
	}
	$: if (browser) manageBrowse(mode);

	// --- navigation ---
	function onLogo() { goHome(); }
	function goHome() {
		closeSession();
		clearActive();
		leaveRole(); // an active GM unlock stays (Sign out ends it)
		pw = ''; pwError = false; notice = ''; flipRoom = '';
		mode = 'landing';
	}
	function goPlayer() {
		enterAsPlayer();
		ensureLoaded();
		randomRoom();
		notice = '';
		mode = 'menu';
	}
	async function submitAdmin() {
		busy = true; pwError = false;
		const ok = await tryAdmin(pw);
		busy = false;
		if (ok) mode = 'adminhub';
		else { pwError = true; pw = ''; }
	}
	function onKey(e: KeyboardEvent) { if (e.key === 'Enter') submitAdmin(); }


	// --- match ---
	function persistName() {
		name = name.trim();
		try { localStorage.setItem('goa2-name', name); } catch {}
	}
	function bindSession(enterLobby: boolean) {
		const s = session!;
		players = s.players;
		state = s.state;
		connStatus = s.status;
		color = 'spectator';
		ready = false;
		s.kicked.subscribe((v) => { if (v && session === s) bail('You were removed from the game.'); });
		s.notFound.subscribe((v) => { if (v && session === s) failJoin(); });
		// granted a seat takeover → take the seat + colour and remember it for rejoin
		s.seatGranted.subscribe((g) => {
			if (!g || session !== s) return;
			const c = g.color && g.color !== 'spectator' ? g.color : firstFreeColor();
			color = c;
			s.setSelf({ seat: g.seat, color: c, ready: false });
			writeActive({ seat: g.seat, color: c });
			seatNotice = g.back ? 'Welcome back — your seat is yours again.' : 'You took the seat!';
			setTimeout(() => (seatNotice = ''), 3500);
		});
		s.seatDenied.subscribe((t) => { if (t && session === s) { seatNotice = 'The host declined your seat request.'; setTimeout(() => (seatNotice = ''), 3000); } });
		// another player flipped in → show the same coin animation for everyone
		s.joinFlip.subscribe((f) => {
			if (!f || session !== s || f.id === s.clientId) return;
			playCoin(f.side, flipCaps(f.name, f.side));
		});
		if (enterLobby) mode = 'lobby';
	}
	// a join stays on the Join screen ("Joining…") until the room's real state
	// arrives (→ lobby) or it's confirmed there's no such game (→ error)
	// Land straight in whatever stage the room is at. (Going via 'lobby' and
	// relying on the lobby→draft/game rules above doesn't work: those ran earlier
	// in this same update, so a rejoiner sat in the ready-up screen until the
	// next state change — forever, if everyone else had already picked.)
	$: if (joining && $state.rev >= 0) {
		joining = false; resumeSeed = null;
		mode = $state.started ? 'game' : $state.draft ? 'draft' : 'lobby';
	}
	// Re-apply a remembered seat + colour once the room's state has arrived, in ANY
	// mode — a player rejoining a game already in draft/board must get their seat
	// (and hero) back, not come back as a spectator.
	$: if (pendingSeat >= 0 && $state.rev >= 0 && session) {
		const st = pendingSeat; pendingSeat = -1;
		const c = pendingColor || firstFreeColor(); pendingColor = '';
		if (!takenSeats.has(st)) { color = c; session.setSelf({ seat: st, color: c }); writeActive({ seat: st, color: c }); }
	}
	// Once the draft has started the room records who owns each seat (seatMap).
	// If one is yours and it's free, sit back down — covers rejoining by room code
	// (after a kick, or from a fresh tab), not just an auto-resume.
	let reclaimFor: unknown = null;
	$: if (session && reclaimFor !== session && $state.rev >= 0 && pendingSeat < 0 && mySeat < 0 && $state.seatMap) {
		const owned = Object.entries($state.seatMap).find(([, o]) => o.id === session?.clientId);
		if (owned) {
			reclaimFor = session;
			const st = Number(owned[0]);
			if (!takenSeats.has(st)) {
				const c = color !== 'spectator' ? color : firstFreeColor();
				color = c; session.setSelf({ seat: st, color: c }); writeActive({ seat: st, color: c });
			}
		}
	}
	// Our seat handed to us again on another device (same name, new id — match.ts checkReturns): this one
	// steps out to watch, so two screens never drive one hero. Only once the room has recorded the seat as
	// OURS (`ownedSeat`), so a fresh hand-back isn't undone before the new seatMap arrives.
	let ownedSeat = -1;
	$: if (session && $state.seatMap) checkOwned(mySeat, $state.seatMap[String(mySeat)]?.id);
	function checkOwned(seat: number, owner: string | undefined) {
		if (!session || seat < 0) return;
		if (owner === session.clientId) { ownedSeat = seat; return; }
		if (ownedSeat !== seat || !owner) return;
		ownedSeat = -1;
		color = 'spectator';
		session.setSelf({ seat: -1, color: 'spectator', ready: false });
		writeActive({ seat: -1, color: 'spectator' });
		seatNotice = 'Your seat moved to your other device.';
		setTimeout(() => (seatNotice = ''), 4000);
	}
	// Spin the coin so it actually animates: mount at the current angle, then bump
	// the rotation on the next frame so the CSS transition has something to run
	// from (otherwise it appears already at the final face — the "only blue" bug).
	function playCoin(side: Team, opts: { caption?: string; pending?: string; label?: string; sub?: string; after?: () => void } = {}) {
		coinShown = true; coinDone = false;
		coinCaption = opts.caption ?? `You’re ${aTeam(side)}!`;
		coinPending = opts.pending ?? 'Flipping…';
		coinSide = side; coinLabel = opts.label ?? 'Coin flip'; coinSub = opts.sub ?? '';
		const start = coinRot;
		requestAnimationFrame(() => requestAnimationFrame(() => {
			coinRot = Math.ceil((start + 1440) / 360) * 360 + (side === 'blue' ? 180 : 0);
		}));
		setTimeout(() => { coinDone = true; opts.after?.(); }, 1650);
		setTimeout(() => (coinShown = false), 2900);
	}
	// shared tie-breaker flip on Begin: everyone animates the same result
	let lastStartFlip = 0;
	$: if ($state.startFlip && $state.startFlip.at !== lastStartFlip) {
		lastStartFlip = $state.startFlip.at;
		const side = $state.startFlip.side;
		playCoin(side, {
			// turn-based drafts: the team WITHOUT the coin picks first (and last)
			caption: $state.draftSystem === 'single-draft' || $state.draftSystem === 'pick-ban'
				? `The ${teamName(side)} hold the coin · the ${teamName(side === 'orange' ? 'blue' : 'orange')} pick first`
				: `The ${teamName(side)} go first`,
			label: 'Tie-breaker', sub: 'The hero draft begins in a moment…',
			after: () => { if (iAmHost) startDraft(side); }
		});
	}
	// host builds the shared draft from the seed config; the tie-breaker winner drafts first
	function startDraft(startingTeam: Team) {
		const pool = HEROES.filter((hr) => draftable(hr, $state.draftStars, !!$state.draftLab)).map((hr) => hr.id);
		// + the draft-mode splash (and up to 1.2 s while its art loads) on the first turn's clock
		const d = buildDraft($state.draftSystem, pool, $players, $state.seats, startingTeam, DRAFT_SPLASH_MS[$state.draftSystem] + 1200);
		session?.update({ draft: d, startFlip: null, seatMap: buildSeatMap($players, $state.seats), gameId: Date.now().toString(36) });
	}
	// join reached a room code with no host → don't create one
	function failJoin() {
		// everyone dropped out of a game in progress: bring it back from this device's copy (kept by match.ts,
		// 12 h) — the others rejoin it and get their seats back by name
		const cached = cachedRoom(room);
		if (cached) {
			resumeSeed = null; recreateFrom(cached, false);
			notice = 'Everyone had dropped out — the game was restored from this device.';
			return;
		}
		// a lone creator whose room emptied out while away just recreates it
		if (resumeSeed) { const seed = resumeSeed; resumeSeed = null; recreateFrom(seed); return; }
		const st = session ? get(session.status) : 'reconnecting';
		closeSession();
		joinError = st === 'connected'
			? `No open game “${room}”.`
			: `Can't reach the server — try again.`;
		clearActive();
		mode = 'join';
	}
	// recreate a room from a stored seed (creator resuming an emptied room)
	function recreateFrom(seed: MatchState, keepSeed = true) {
		// leave the probing session first: the Supabase client has ONE channel per room, and a second
		// session would be handed the first one's (already subscribed → "cannot add presence callbacks")
		session?.leave();
		joining = false;
		session = joinMatch(room, { name, color: 'spectator' }, { seed });
		roomHandle = announceRoom({ room, host: name, seats: seed.seats, count: 0, started: !!seed.started });
		writeActive(keepSeed ? { creator: true, seed } : { creator: true, seed: null });
		bindSession(false);
		mode = seed.started ? 'game' : seed.draft ? 'draft' : 'lobby';
	}
	function createGame() {
		persistName();
		if (!name) return; // name is required
		// Always mint a fresh room code. The create form has no code field, so a
		// stale/empty `room` must never fall back to a fixed code (e.g. "TABLE") —
		// that collides with a previous game's persisted state on the server and
		// drops the host into that old (often already-started) game instead.
		randomRoom();
		const chosen = maps.find((m) => m.id === mapId) ?? maps[0];
		const seed = initialMatchState({
			length: ruleset === 'custom' ? 'long' : ruleset,
			players: playerCount,
			waves: ruleset === 'custom' ? customWaves : undefined,
			life: ruleset === 'custom' ? customLife : undefined,
			mapId: chosen?.id ?? '',
			map: chosen?.data ?? null,
			draftSystem,
			draftStars,
			draftLab: gmCreate && draftStars.includes(4),
			labRules: gmCreate && labRules
		});
		rememberRoom(room);
		session = joinMatch(room, { name, color: 'spectator' }, { seed });
		roomHandle = announceRoom({ room, host: name, seats: playerCount, count: 0, started: false });
		writeActive({ room, name, color: 'spectator', seat: -1, creator: true, seed });
		bindSession(true);
	}
	function joinGame() {
		persistName();
		if (!name) { joinError = 'Enter your name first.'; return; }
		room = room.trim().toUpperCase();
		if (!room || joining) return;
		joinError = '';
		joining = true;
		rememberRoom(room);
		session = joinMatch(room, { name, color: 'spectator' }, {});
		writeActive({ room, name, color: 'spectator', seat: -1, creator: false, seed: null });
		bindSession(false);
	}
	function leaveRoom() {
		goHome(); // back to the landing (2026-12-22, the user)
		randomRoom();
	}
	function joinFromList(r: RoomInfo) {
		room = r.room;
		joinGame();
	}

	// --- lobby actions ---
	// open seats on a given side (used to keep flips balanced & valid)
	function openSeatsOn(team: Team): number[] {
		return (team === 'orange' ? orangeSeats : blueSeats).filter((i) => !takenSeats.has(i) && i !== mySeat);
	}
	// team-join flip captions, shown to everyone: "X is flipping…" → "X joins the Atlanteans!"
	const flipCaps = (who: string, side: Team) => ({ pending: `${who} is flipping…`, caption: `${who} joins the ${teamName(side)}!` });
	// Flip a coin for your team, then take an open seat on that side. Balanced —
	// if the coin's side is full, you land on the other. (Or just tap a seat.)
	let flipping = false;
	function flipForTeam() {
		if (mySeat >= 0 || flipping) return;
		let side: Team = Math.random() < 0.5 ? 'orange' : 'blue';
		if (openSeatsOn(side).length === 0) side = side === 'orange' ? 'blue' : 'orange';
		const seat = openSeatsOn(side)[0];
		if (seat === undefined) return; // table full
		flipping = true;
		const s = session;
		s?.flipJoin(side, name); // let everyone else see the flip too
		playCoin(side, { ...flipCaps(name, side), after: () => {
			flipping = false;
			if (session !== s || mySeat >= 0) return; // left while it spun
			// someone sat there while it spun: the next open seat on that side
			const at = takenSeats.has(seat) ? openSeatsOn(side)[0] : seat;
			if (at === undefined) { seatNotice = `The ${teamName(side)} just filled up.`; setTimeout(() => (seatNotice = ''), 3500); return; }
			const c = pick || firstFreeColor();
			color = c;
			session?.setSelf({ seat: at, color: c });
			writeActive({ seat: at, color: c });
		} });
	}
	// tap any open seat: take it if you're unseated, or move there if you're
	// already sitting (not while readied or mid-flip)
	function sit(i: number) {
		if (ready || flipping || takenSeats.has(i) || i === mySeat) return;
		if (mySeat < 0) {
			const c = pick || firstFreeColor();
			color = c;
			session?.setSelf({ seat: i, color: c });
			writeActive({ seat: i, color: c });
			return;
		}
		session?.setSelf({ seat: i });
		writeActive({ seat: i });
	}
	// leave the table (back to unseated → must flip again to rejoin)
	function spectate() {
		if (ready) return; // unready first
		color = 'spectator';
		session?.setSelf({ seat: -1, color: 'spectator', ready: false });
		writeActive({ seat: -1, color: 'spectator' });
	}
	// choose a token colour: before flipping it's just a preference; once seated it
	// recolours live — but not while readied (locked in until you unready)
	function pickColor(c: string) {
		if (takenColors.has(c)) return;
		if (mySeat < 0) { pick = c; return; }
		if (ready) return;
		color = c;
		session?.setSelf({ color: c });
		writeActive({ color: c });
	}
	const connLabel = (s: ConnStatus) =>
		s === 'connected' ? 'Connected' : s === 'reconnecting' ? 'Reconnecting…' : s === 'closed' ? 'Disconnected' : 'Connecting…';
	// ── the host changes the room's settings in the lobby (2026-12, the user's ask): the Create form opens on the
	// room's numbers; Apply writes them (match.ts settingsPatch) and every seated player keeps their team, or stands
	// up when their place is gone; everyone un-readies, since the game they readied for changed ──
	let editing = false;
	function openSettings() {
		if (!iAmHost || $state.started || $state.draft) return;
		ruleset = lobbyLength === 'Quick game' ? 'quick' : lobbyLength === 'Long game' ? 'long' : 'custom';
		playerCount = $state.seats;
		customWaves = $state.wavesMax;
		customLife = $state.lifeMax;
		draftSystem = $state.draftSystem ?? 'all-pick';
		draftStars = [...($state.draftStars ?? [1, 2, 3])];
		labRules = !!$state.labRules;
		// a map that isn't in this browser's list (someone else's editor map) stays pickable
		const here = maps.find((m) => m.id === $state.mapId) ?? maps.find((m) => $state.map && JSON.stringify(m.data) === JSON.stringify($state.map));
		if (here) mapId = here.id;
		else if ($state.map) { const id = $state.mapId || 'room-map'; maps = [{ id, label: $state.map.name?.trim() || 'This map', data: $state.map } as MapChoice, ...maps]; mapId = id; }
		editing = true;
		mode = 'create';
	}
	function cancelSettings() { editing = false; mode = 'lobby'; }
	function applySettings() {
		if (!session || !iAmHost || $state.started || $state.draft) { cancelSettings(); return; }
		const chosen = maps.find((m) => m.id === mapId) ?? maps[0];
		const cur = $state;
		const { patch, out } = settingsPatch(cur, {
			ruleset, seats: playerCount, waves: customWaves, life: customLife, mapId: chosen?.id ?? '', map: chosen?.data ?? null,
			draftSystem, draftStars, draftLab: gmCreate && draftStars.includes(4), labRules: gmCreate && labRules
		}, $players);
		const what = [chosen?.label ?? 'the map', `${patch.seats! / 2} v ${patch.seats! / 2}`, ruleset === 'custom' ? 'custom' : ruleset, `${patch.wavesMax} waves`, `${patch.lifeMax} Life`, DRAFT_LABELS[draftSystem]].join(' · ');
		session.act(`changed the game settings: ${what}${out.length ? ` (${out.map((id) => $players.find((p) => p.id === id)?.name ?? 'a player').join(', ')} stood up)` : ''}`, patch);
		editing = false;
		mode = 'lobby';
	}
	// everyone: a settings change moves or stands up my seat, and un-readies me
	let reseatSeen: number | null = null;
	$: if (session && $state) watchReseat($state.reseat ?? null);
	function watchReseat(r: MatchState['reseat']) {
		const n = r?.n ?? 0;
		if (reseatSeen === null) { reseatSeen = n; return; } // what was there when I arrived is old news
		if (n === reseatSeen || !session) return;
		reseatSeen = n;
		const to = r?.seats?.[session.clientId];
		if (to !== undefined && to < 0) {
			color = 'spectator'; ready = false;
			session.setSelf({ seat: -1, color: 'spectator', ready: false });
			writeActive({ seat: -1, color: 'spectator' });
			flashNotice('The host made the table smaller — pick a seat again.');
		} else if (to !== undefined) {
			ready = false;
			session.setSelf({ seat: to, ready: false });
			writeActive({ seat: to });
			if (!iAmHost) flashNotice('The host changed the game settings.');
		} else {
			if (ready) { ready = false; session.setSelf({ ready: false }); }
			if (!iAmHost) flashNotice('The host changed the game settings.');
		}
	}
	function flashNotice(t: string) { seatNotice = t; setTimeout(() => { if (seatNotice === t) seatNotice = ''; }, 3500); }
	function toggleReady() {
		if (mySeat < 0) return;
		ready = !ready;
		session?.setSelf({ ready });
	}
	// host begins: broadcast a shared tie-breaker coin flip. Everyone animates it
	// (via the $state.startFlip reactive); the host flips `started` on once the
	// coin lands, so all players see the result before the board appears.
	function beginGame() {
		if (!iAmHost || !allReady || $state.startFlip) return;
		const side: Team = Math.random() < 0.5 ? 'orange' : 'blue';
		session?.update({ tieBreaker: side, startFlip: { side, at: Date.now() } });
	}
	function closeGame() { session?.update({ closed: true }); }
	function kick(id: string) { session?.kick(id); }
	// the host hands the role on (tap the crown, then tap again)
	let hostArm = '', hostArmT: ReturnType<typeof setTimeout> | null = null;
	function hostTap(id: string) {
		if (hostArm !== id) { hostArm = id; if (hostArmT) clearTimeout(hostArmT); hostArmT = setTimeout(() => (hostArm = ''), 3000); return; }
		hostArm = ''; session?.passHost(id);
	}

	async function copyLink() {
		try { await navigator.clipboard.writeText(shareLink); copied = true; setTimeout(() => (copied = false), 1400); } catch {}
	}
</script>

{#snippet playTabs()}
	<div class="seg seg--fill playtabs" role="group" aria-label="Create or join">
		<button class="seg-opt" class:is-on={mode === 'create'} aria-pressed={mode === 'create'} disabled={joining} on:click={() => playTab('create')}>Create game</button>
		<button class="seg-opt" class:is-on={mode === 'join'} aria-pressed={mode === 'join'} disabled={joining} on:click={() => playTab('join')}>Join game</button>
	</div>
{/snippet}

<svelte:head><title>Guards of Atlantis II</title></svelte:head>

<svelte:window on:resize={() => { fitUi(); measureCrest(); }} on:popstate={onPop} />

<!-- one team's panel in the lobby: the material header, its seats, the faint coin in the corner -->
{#snippet teamPanel(team: Team, seats: number[], count: number)}
	<section class="teamcard" class:is-orange={team === 'orange'} class:is-blue={team === 'blue'} aria-label={teamName(team)}>
		<div class="band" class:band--copper={team === 'orange'} class:band--ice={team === 'blue'}>
			<img src={team === 'orange' ? coinOrange : coinBlue} alt="" />{teamName(team)}<span class="band-count">{count} / {seats.length}</span>
		</div>
		<div class="tseats" class:many={seats.length > 3}>
			<img class="teammark" src={team === 'orange' ? coinOrange : coinBlue} alt="" />
			{#each seats as i (i)}
				{@const p = bySeat[i]}
				{#if p}
					{@const mine = p.id === session?.clientId}
					<div class="tseat seat" class:seat--me={mine} class:mine class:seat--ready={p.ready} class:isready={p.ready}>
						<span class="token" style="--pc:{colorHex(p.color)}">
							{#if p.id === $state.host}<span class="crown" title="Host"><Icon name="crown" fill /></span>{/if}
							{initial(p.name)}
							{#if p.ready}<span class="badge" title="Ready"><Icon name="check" /></span>{/if}
						</span>
						<span class="seat-body">
							<span class="seat-top">
								<span class="seat-name">{p.name}</span>
								{#if mine}<span class="tag">You</span>{/if}
								{#if p.id === $state.host}<span class="tag hosttag">Host</span>{/if}
							</span>
							<span class="state" class:is-ready={p.ready}>{#if p.ready}<Icon name="check" /> Ready{:else}Not ready{/if}</span>
						</span>
						{#if iAmHost && !mine}<button class="seat-kick mkhost" class:arm={hostArm === p.id} title={hostArm === p.id ? `Tap again: ${p.name} becomes the host` : `Make ${p.name} the host`} aria-label="Make {p.name} the host" on:click={() => hostTap(p.id)}><Icon name="crown" fill={hostArm === p.id} /></button>{/if}
						{#if iAmHost && !mine}<button class="seat-kick kick" title="Kick" aria-label="Kick {p.name}" on:click={() => kick(p.id)}><Icon name="x" /></button>{/if}
					</div>
				{:else}
					<button class="tseat open seat seat--open" class:swap={!ready && !flipping} on:click={() => sit(i)} disabled={ready || flipping}>
						<span class="token"><Icon name="plus" /></span>
						<span class="seat-body"><span class="seat-name">Open <span class="deskonly">seat</span></span><span class="state">{#if ready || flipping}Empty{:else}Tap to {mySeat < 0 ? 'sit' : 'move'} <span class="deskonly">here</span>{/if}</span></span>
					</button>
				{/if}
			{/each}
		</div>
	</section>
{/snippet}

{#if mode === 'draft' && session}
	<div class="uiscale" style="--ui:{uiL}">
		<HeroDraft {session} {state} {players} clientId={session.clientId} onLeave={leaveRoom} />
	</div>
{:else if mode === 'game' && session}
	<GameView {session} ms={state} {players} clientId={session.clientId} {room} onLeave={leaveRoom} />
	{#if seatNotice}<div class="seattoast">{seatNotice}</div>{/if}
{:else}
<SeaBackdrop bind:this={sea} scene={bgScene} map={bgMap} mobile={mobile || (portrait && family)} effects={!seaCalm && mode !== 'landing'} />
<div class="uiscale tide pre" class:land={land && mode === 'lobby'} style="--ui:{mode === 'lobby' ? uiL : ui}">
	{#if mode === 'landing'}
		<Landing items={feed} ready={feedReady} logo={logoImage} paint={paintLanding} gate={!doorsOpen} mobile={mobile || portrait} gm={$role === 'admin' || gmActive()} rejoining={joining ? room : ''}
			onPlay={() => landTo('create')} onJoin={(c) => landTo('join', c ?? '')} onFlip={landFlip} onLearn={goLearn}
			onGM={() => (mode = gmActive() ? 'adminhub' : 'admin')} onReplay={(id) => goto(`${base}/replay?game=${encodeURIComponent(id)}`)} onOpened={doorsOpened} onTitle={doorsShut} onMatches={() => (matchesOpen = true)} covered={matchesOpen} />
		{#if matchesOpen}<Matches onClose={() => (matchesOpen = false)} onReplay={(id) => goto(`${base}/replay?game=${encodeURIComponent(id)}`)} />{/if}
	{:else if family}
		<!-- role · admin · menu · join: the crest and one column of steps beside the island -->
		<main class="screen s-col" class:compact={mode === 'join' || mode === 'admin'} class:gmhub={mode === 'adminhub'} class:placed={!!crestW} style:--crest-w={crestW ? crestW + 'px' : null} style:--crest-x={crestW ? Math.round(crestL / 2 - crestW / 2) + 'px' : null} transition:reveal>
			<div class="leftcol">
				<button id="crest-home" class="home" bind:this={homeEl} on:click={onLogo} aria-label="Main menu">
					<img class="logo" src={logoImage} alt="Guards of Atlantis II" />
				</button>
				<div class="stage" style:height={stageH ? stageH + 'px' : ''}>
					{#if mode === 'admin'}
						<div class="step" transition:reveal bind:clientHeight={h['admin']}>
							<header class="head"><span class="t-label">Admin</span><h1 class="t-h1">Enter the password</h1></header>
							<section class="panel formpanel">
								<label class="fld"><span class="t-label">Password</span><input class="field" class:is-error={pwError} type="password" placeholder="Password" bind:value={pw} on:keydown={onKey} autocomplete="off" /></label>
								<p class="msg-error err slot">{pwError ? 'Incorrect password.' : ''}</p>
								<div class="row">
									<button class="btn btn-ghost" on:click={goHome}><Icon name="back" /> Back</button>
									<button class="btn btn-duo" on:click={submitAdmin} disabled={busy || !pw}>{busy ? 'Checking…' : 'Unlock'}</button>
								</div>
							</section>
						</div>
					{:else if mode === 'adminhub'}
						<div class="step" transition:reveal bind:clientHeight={h['adminhub']}>
							<header class="head"><span class="t-label">You're in as Admin</span><h1 class="t-h1">GM tools</h1></header>
							<div class="choices gmgrid">
								<button class="choice card p" on:click={() => (mode = 'menu')}>
									<span class="choice-ic"><Icon name="plus" /></span>
									<span class="choice-txt"><span class="t-h2">Create / Join</span><span class="t-body c-muted">Run a game</span></span>
								</button>
								<a class="choice card a" href={base + '/rooms'}>
									<span class="choice-ic"><Icon name="eye" /></span>
									<span class="choice-txt"><span class="t-h2">Open games</span><span class="t-body c-muted">Watch or end</span></span>
								</a>
								<a class="choice card a" href={base + '/stats'}>
									<span class="choice-ic"><Icon name="trophy" /></span>
									<span class="choice-txt"><span class="t-h2">Hall of Records</span><span class="t-body c-muted">Stats & reports</span></span>
								</a>
								<a class="choice card a" href={base + '/names'}>
									<span class="choice-ic"><Icon name="link" /></span>
									<span class="choice-txt"><span class="t-h2">Names</span><span class="t-body c-muted">Merge players</span></span>
								</a>
								<a class="choice card a" href={base + '/heroes'}>
									<span class="choice-ic"><Icon name="user" /></span>
									<span class="choice-txt"><span class="t-h2">Heroes</span><span class="t-body c-muted">Guides & matchups</span></span>
								</a>
								<a class="choice card a" href={base + '/cards'}>
									<span class="choice-ic"><Icon name="copy" /></span>
									<span class="choice-txt"><span class="t-h2">Cards</span><span class="t-body c-muted">Decks & builds</span></span>
								</a>
								<a class="choice card a" href={base + '/opening-builder'}>
									<span class="choice-ic"><Icon name="flag" /></span>
									<span class="choice-txt"><span class="t-h2">Openings</span><span class="t-body c-muted">Build round one</span></span>
								</a>
								<a class="choice card a" href={base + '/editor'}>
									<span class="choice-ic"><Icon name="pen" /></span>
									<span class="choice-txt"><span class="t-h2">Map editor</span><span class="t-body c-muted">Maps & zones</span></span>
								</a>
								<a class="choice card a gmwide half" href={base + '/heroes-beta'}>
									<span class="choice-ic"><Icon name="user" /></span>
									<span class="choice-txt"><span class="t-h2">Heroes beta</span></span>
								</a>
								<a class="choice card a gmwide half" href={base + '/studio'}>
									<span class="choice-ic"><Icon name="film" /></span>
									<span class="choice-txt"><span class="t-h2">Animation studio</span></span>
								</a>
							</div>
							<button class="btn btn-ghost on-art signout" on:click={() => { signOut(); goHome(); }}><Icon name="lock" /> Sign out</button>
						</div>
					{:else if mode === 'menu'}
						<div class="step" transition:reveal bind:clientHeight={h['menu']}>
							<div class="choices">
								<button class="choice card p" on:click={() => (mode = 'create')}>
									<span class="choice-ic"><Icon name="plus" /></span>
									<span class="choice-txt"><span class="t-h2">Create game</span><span class="t-body c-muted">Set the ruleset & map</span></span>
									<span class="choice-go"><Icon name="go" /></span>
								</button>
								<button class="choice card a" on:click={() => { room = ''; joinError = ''; mode = 'join'; }}>
									<span class="choice-ic"><Icon name="join" /></span>
									<span class="choice-txt"><span class="t-h2">Join game</span><span class="t-body c-muted">Enter a room code</span></span>
									<span class="choice-go"><Icon name="go" /></span>
								</button>
								<!-- the third card hangs below the first two (out of the step's measured height, so they don't move) -->
								<button class="choice card hang" on:click={goLearn}>
									<span class="choice-ic"><Icon name="book" /></span>
									<span class="choice-txt"><span class="t-h2">Learn to play</span><span class="t-body c-muted">Rules, step by step</span></span>
									<span class="choice-go"><Icon name="go" /></span>
								</button>
							</div>
						</div>
					{:else if mode === 'join'}
						<div class="step" transition:reveal bind:clientHeight={h['join']}>
							<section class="panel formpanel">
								{@render playTabs()}
								<label class="fld"><span class="t-label">Name</span><input class="field" bind:value={name} placeholder="Your name" /></label>
								<label class="fld"><span class="t-label">Room code</span><input class="field field--code up" class:is-error={!!joinError} bind:value={room} on:input={() => (joinError = '')} maxlength="8" placeholder="Code" /></label>
								<p class="msg-error err slot">{joinError}</p>
								<div class="row">
									<button class="btn btn-ghost" on:click={() => (fromLanding ? goHome() : (mode = 'menu'))}><Icon name="back" /> Back</button>
									<button class="btn btn-duo" on:click={joinGame} disabled={!room.trim() || !name.trim() || joining}>{joining ? 'Joining…' : flipsIn ? 'Join and flip' : 'Join game'}</button>
								</div>
							</section>
							<section class="panel openpanel">
								<span class="t-label">Open games</span>
								<div class="glist">
									{#if !openRooms.length}<p class="t-small c-muted gempty">No open games right now.</p>{/if}
									{#each openRooms as r (r.room)}
										{@const spectate = r.started || r.count >= r.seats}
										{@const back = !!(r.started || r.phase === 'draft') && !!nameKey(name) && (r.names ?? []).some((n) => nameKey(n) === nameKey(name))}
										<button class="listrow gcard" on:click={() => joinFromList(r)}>
											<span class="state" class:is-live={r.started}></span>
											<span class="who">
												<span class="t-h3">{r.host} <span class="t-small t-mono">{r.room}</span></span>
												<span class="sub">
													<span class="seatdots">{#each Array(r.seats) as _, i (i)}<i class:on={i < r.count}></i>{/each}</span>
													<span class="t-small">{r.started ? (r.round ? `Round ${r.round} · in progress` : 'in progress') : r.phase === 'draft' ? 'Hero select' : `${r.count} / ${r.seats} seated`}</span>
												</span>
											</span>
											<span class="go" class:back>{back ? 'Rejoin' : spectate ? 'Spectate' : 'Join'} <Icon name="go" /></span>
										</button>
									{/each}
								</div>
							</section>
						</div>
					{/if}
				</div>
			</div>
		</main>
	{:else if mode === 'create'}
		{#snippet counts()}
			<span class="pill pstep" class:is-custom={ruleset === 'custom'}>
				<button class="pbtn" on:click={() => stepWaves(-1)} disabled={previewWaves <= 1} aria-label="Fewer waves"><Icon name="minus" /></button>
				<span class="pv"><b>{previewWaves}</b> waves</span>
				<button class="pbtn" on:click={() => stepWaves(1)} disabled={previewWaves >= 7} aria-label="More waves"><Icon name="plus" /></button>
			</span>
			<span class="pill pstep" class:is-custom={ruleset === 'custom'}>
				<button class="pbtn" on:click={() => stepLife(-1)} disabled={previewLife <= 3} aria-label="Less Life"><Icon name="minus" /></button>
				<span class="pv"><b>{previewLife}</b> Life <span class="deskonly">per team</span></span>
				<button class="pbtn" on:click={() => stepLife(1)} disabled={previewLife >= 10} aria-label="More Life"><Icon name="plus" /></button>
			</span>
		{/snippet}
		<main class="screen s-create" in:reveal>
			<div class="cwrap">
				<section class="panel cbox">
					<header class="chead">
						<button class="home" on:click={() => (editing ? cancelSettings() : onLogo())} aria-label={editing ? 'Back to the lobby' : 'Main menu'}><img class="logo" src={logoImage} alt="Guards of Atlantis II" /></button>
						{#if editing}<h1 class="t-h1">Game settings</h1>{:else}{@render playTabs()}{/if}
					</header>
					<div class="cbody">
						<div class="cform">
							<div class="cgrid ctop">
								<div class="ccol">
									{#if editing}
										<label class="fld g-name"><span class="t-label">Room</span><input class="field" value={room} readonly aria-readonly="true" /></label>
									{:else}
										<label class="fld g-name"><span class="t-label">Your name</span><input class="field" bind:value={name} placeholder="Your name" /></label>
									{/if}
									<div class="fld g-length">
										<span class="t-label">Game length</span>
										<div class="seg seg--fill">
											<button class="seg-opt has-sub" class:is-on={ruleset === 'quick'} on:click={() => (ruleset = 'quick')}>Quick<span class="sub">{mapWaves(chosenMap?.data, 'quick')} waves · {lifeFor('quick', playerCount)} Life</span></button>
											<button class="seg-opt has-sub" class:is-on={ruleset === 'long'} on:click={() => (ruleset = 'long')}>Long<span class="sub">{mapWaves(chosenMap?.data, 'long')} waves · {lifeFor('long', playerCount)} Life</span></button>
											<button class="seg-opt has-sub" class:is-on={ruleset === 'custom'} on:click={() => goCustom()}>Custom<span class="sub">Set with ±</span></button>
										</div>
									</div>
									<div class="fld g-seats">
										<span class="t-label">Players (seats)</span>
										<div class="seg seg--fill">
											{#each [4, 6, 8, 10] as n (n)}
												<button class="seg-opt has-sub" class:is-on={playerCount === n} class:is-soon={n > 6} class:locked={n > 6 || n > maxSeats} disabled={n > 6 || n > maxSeats} title={n > 6 ? 'Coming soon' : n > maxSeats ? `This map has hero spawn points for ${maxSeats / 2} v ${maxSeats / 2}` : ''} on:click={() => (playerCount = n)}>{n}{#if n > 6}<span class="soon">soon</span>{:else}<span class="sub">{n / 2} v {n / 2}</span>{/if}</button>
											{/each}
										</div>
									</div>
								</div>
								<i class="vrule"></i>
								<div class="fld g-map">
									<span class="t-label">Map</span>
									<div class="mapbox">
										<div class="mapstage">
											<div class="boardframe mapframe" bind:clientWidth={cw} bind:clientHeight={ch}>
												<canvas class="pic" bind:this={createPic} aria-hidden="true"></canvas>
												<button class="mapnav prev" on:click={() => cycleMap(-1)} disabled={maps.length < 2} aria-label="Previous map"><Icon name="back" /></button>
												<button class="mapnav next" on:click={() => cycleMap(1)} disabled={maps.length < 2} aria-label="Next map"><Icon name="go" /></button>
											</div>
											<div class="mapcap"><span><b>{chosenMap?.label ?? 'No map'}</b></span></div>
										</div>
										<div class="mapmeta">
											<div class="maprow">
											<div class="t-h3 mapname">{chosenMap?.label ?? 'No map'}</div>
											<span class="mapstep">
												<button class="pbtn" on:click={() => cycleMap(-1)} disabled={maps.length < 2} aria-label="Previous map"><Icon name="back" /></button>
												<button class="pbtn" on:click={() => cycleMap(1)} disabled={maps.length < 2} aria-label="Next map"><Icon name="go" /></button>
											</span>
											</div>
											<div class="msum">{@render counts()}</div>
										</div>
									</div>
								</div>
							</div>
							<hr class="rule crule" />
							<div class="cgrid cbot">
								<div class="fld g-draft">
									<span class="t-label">Hero draft</span>
									<div class="seg seg--fill seg--grid">
										{#each DRAFT_SYSTEMS as sys (sys)}
											<button class="seg-opt has-sub" class:is-on={draftSystem === sys} title={DRAFT_BLURBS[sys]} on:click={() => (draftSystem = sys)}>{DRAFT_LABELS[sys]}<span class="sub">{DRAFT_SUBS[sys]}</span></button>
										{/each}
									</div>
								</div>
								<i class="vrule"></i>
								<div class="fld g-cx">
									<!-- GMs: Lab rules sits beside this heading (in the footer it pushed Create game out of the panel) -->
									<div class="lblrow"><span class="t-label">Hero complexity</span>{#if gmCreate}<button class="pill labr" class:on={labRules} aria-pressed={labRules} title="Lab rules: the card automation still being tested (GM test games, not recorded)" on:click={() => (labRules = !labRules)}>Lab rules</button>{/if}</div>
									<div class="cxchips">
										{#each [1, 2, 3, 4] as s (s)}
											{@const shut = s === 4 && !fourOpen}
											<button class="chip star" class:is-on={draftStars.includes(s)} class:is-soon={shut} class:locked={shut} disabled={shut}
												title={shut ? '4★ heroes coming soon' : s === 4 && gmCreate && !FOUR_STAR_LIVE.length ? '4★ lab: GM test games (not recorded)' : ''} aria-label="{s} star{s > 1 ? 's' : ''}{shut ? ', coming soon' : ''}" on:click={() => toggleStar(s)}>
												<span class="stars">{#each Array(s) as _, k (k)}<Icon name="star" fill />{/each}</span>{#if shut}<span class="soon">soon</span>{:else if s === 4 && gmCreate && !FOUR_STAR_LIVE.length}<span class="lab">lab</span>{/if}
											</button>
										{/each}
									</div>
								</div>
							</div>
						</div>
					</div>
					<footer class="cfoot">
						<button class="btn btn-ghost" on:click={() => (editing ? cancelSettings() : fromLanding ? goHome() : (mode = 'menu'))}><Icon name="back" /> {editing ? 'Cancel' : 'Back'}</button>
						<div class="csum">{@render counts()}<span class="pill">{playerCount} seats</span><span class="pill" class:pill--bad={poolShort} title={poolShort ? `Only ${eligibleCount} heroes — ${DRAFT_LABELS[draftSystem]} with ${playerCount} players needs ${poolNeed}` : 'Heroes in the pool'}>{eligibleCount}{poolShort ? ` / ${poolNeed}` : ''} heroes</span></div>
						{#if editing}
							<button class="btn btn-duo createbtn" on:click={applySettings} disabled={poolShort}>Apply</button>
						{:else}
							<button class="btn btn-duo createbtn" on:click={createGame} disabled={poolShort || !name.trim()}>Create game</button>
						{/if}
					</footer>
				</section>
			</div>
		</main>
	{:else if mode === 'lobby'}
		<main class="screen s-lobby" transition:reveal>
			<div class="lbox">
				<div class="lbody">
					<header class="lhead">
						<div class="ltop">
							<button class="home" on:click={onLogo} aria-label="Main menu"><img class="logo" src={logoImage} alt="Guards of Atlantis II" /></button>
							<div class="roomblock"><span class="t-label lbl">Room <span class="deskonly">code</span></span><span class="t-display t-mono roomcode">{room}</span></div>
							<button class="btn btn-secondary copybtn" class:done={copied} on:click={copyLink} aria-label="Copy invite link">
								<Icon name={copied ? 'check' : 'link'} /><span>{#if copied}<span class="deskonly">Link</span> copied{:else}Invite <span class="deskonly">link</span>{/if}</span>
							</button>
						</div>
						<div class="lyou">
							<span class="pill conn {$connStatus}" class:pill--ok={$connStatus === 'connected'} class:pill--warn={$connStatus === 'connecting' || $connStatus === 'reconnecting'} class:pill--bad={$connStatus === 'closed'} title="Realtime connection">
								<span class="dot cdot"></span><span class="connlbl">{connLabel($connStatus)}</span>
							</span>
							<!-- one slot: flip in while spectating, step out to spectate while seated -->
							{#if mySeat < 0}
								<span class="t-h3 you">Tap <span class="deskonly">an open</span><span class="phoneonly">a</span> seat, or</span>
								<button class="btn btn-duo btn-sm flipbtn hero" on:click={flipForTeam} disabled={flipping || seatedCount >= seatCount}><Icon name="coin" /> Flip for your team</button>
							{:else}
								<span class="t-h3 you">You are <span class="youteam {myTeam}" class:c-orange={myTeam === 'orange'} class:c-blue={myTeam === 'blue'}>{aTeam(myTeam)}</span></span>
								{#if ready}
									<span class="t-small swaphint"><Icon name="lock" /> Locked in <span class="deskonly">— unready to change</span></span>
								{:else}
									<button class="btn btn-secondary btn-sm flipbtn" on:click={spectate}><Icon name="eye" /> Spectate</button>
								{/if}
							{/if}
						</div>
					</header>

					<div class="ltable">
						{@render teamPanel('orange', orangeSeats, orangeCount)}
						<div class="boardframe lboard" bind:clientWidth={lw} bind:clientHeight={lh}>
							<canvas class="pic" bind:this={lobbyPic} aria-hidden="true"></canvas>
							<!-- touch screens: may a finger drag pieces? (off = Move, then tap a hex; a drag pans) — the host's switch, everyone sees it -->
							{#if iAmHost && !$state.started && !$state.draft}<button class="setbtn" on:click={openSettings} title="Change the map, players, game length, draft or heroes"><Icon name="wrench" /><span class="slbl">Game settings</span></button>{/if}
							<button class="tdrag" class:on={!!$state.touchDrag} disabled={!iAmHost} on:click={toggleTouchDrag} title={iAmHost ? 'Let phone and tablet players drag pieces on the board. Off: they pick a piece, tap Move, then tap a hex — a drag always pans.' : 'The host decides whether touch screens can drag pieces'}><Icon name="lock" /> Touch drag {$state.touchDrag ? 'on' : 'off'}</button>
							<div class="cap"><span><b>{lobbyMapName}</b> · {lobbyLength.replace(' game', '')} <span class="deskonly">game</span> · {lobbyWaves} waves · {lobbyLife} Life <span class="deskonly">per team</span> · {DRAFT_LABELS[$state.draftSystem ?? 'all-pick']}</span></div>
						</div>
						{@render teamPanel('blue', blueSeats, blueCount)}
					</div>

					<section class="panel setup">
						<div class="scol">
							<div class="lblrow">
								<span class="t-label">Your token</span>
								<span class="t-small hint">{#if mySeat < 0}Pick a colour, then flip in or tap a seat.{:else if ready}<Icon name="lock" /> {myColorLabel}. Locked in.{:else}{myColorLabel}. <span class="deskonly">Change it any time before you ready up.</span>{/if}</span>
							</div>
							<div class="swatches">
								{#each PLAYER_COLORS as c (c.id)}
									<button title={c.label} aria-label={c.label} class="swatch sw" class:is-on={(mySeat < 0 ? pick : color) === c.id} class:sel={(mySeat < 0 ? pick : color) === c.id} class:is-locked={!takenColors.has(c.id)} disabled={takenColors.has(c.id) || (mySeat >= 0 && ready)} style="--sc:{c.hex}" on:click={() => pickColor(c.id)}></button>
								{/each}
							</div>
							<p class="t-small specs slot">{#if spectators.length}<span class="speclbl">Spectating:</span>{#each spectators as sp (sp.id)}<span class="spec"><span class="c-ink">{sp.name}{sp.id === session?.clientId ? ' (you)' : ''}</span>{#if iAmHost && sp.id !== session?.clientId}<button class="seat-kick kickx" title="Kick" aria-label="Kick {sp.name}" on:click={() => kick(sp.id)}><Icon name="x" /></button>{/if}</span>{/each}{/if}</p>
						</div>
					</section>
				</div>

				<!-- the host's way out is Close (ends the room for everyone); guests just Leave -->
				<footer class="panel panel--bar lactions lobbybtns">
					{#if iAmHost}
						<button class="btn btn-danger leave" on:click={closeGame}>Close</button>
					{:else}
						<button class="btn btn-ghost on-art leave" on:click={leaveRoom}>Leave</button>
					{/if}
					<p class="t-small lhint">{#if iAmHost && !allReady}Everyone seated must ready up<span class="deskonly">{' '}before you can begin</span>.{:else if !iAmHost && mySeat >= 0 && ready}Waiting for the host to begin.{/if}</p>
					{#if mySeat >= 0}
						<button class="btn btn-ready btn-lg" class:is-on={ready} class:isready={ready} on:click={toggleReady}>{#if ready}<Icon name="check" /> Ready{:else}Ready up{/if}</button>
					{/if}
					{#if iAmHost}
						<button class="btn btn-duo btn-lg beginbtn" disabled={!allReady} on:click={beginGame}>Begin</button>
					{/if}
				</footer>
			</div>
		</main>
	{/if}
	{#if seatNotice}<div class="toast toast--plain pretoast">{seatNotice}</div>
	{:else if notice}<div class="toast toast--plain pretoast">{notice}</div>
	{:else if mode === 'lobby' && ($connStatus === 'reconnecting' || $connStatus === 'closed')}<div class="toast toast--plain pretoast warntoast">Connection lost — reconnecting. Your seat is held.</div>{/if}
</div>
{/if}

{#if coinShown}
	<div class="tide overlay coinoverlay" style="--ui:{ui}" role="status" aria-live="polite">
		<div class="coinstage">
			<span class="t-label">{coinLabel}</span>
			<div class="coinring" class:done={coinDone} class:is-orange={coinSide === 'orange'} class:is-blue={coinSide === 'blue'}>
				<div class="coin" style="transform: rotateY({coinRot}deg)">
					<img class="face front" src={coinOrange} alt="Atlanteans" />
					<img class="face back" src={coinBlue} alt="Titans" />
				</div>
			</div>
			<p class="t-h1 coincap" class:done={coinDone} class:or={coinSide === 'orange'} class:bl={coinSide === 'blue'}>{coinDone ? coinCaption : coinPending}</p>
			<p class="t-body c-muted coinsub">{coinDone ? coinSub : ''}</p>
		</div>
	</div>
{/if}

<style>
	/* the scaled canvas: sized to the window ÷ scale, then scaled back up/down.
	   --vw/--vh are 1% of the VIRTUAL viewport, for use inside it. (The draft sits in one too.) */
	.uiscale { position: fixed; top: 0; left: 0; width: calc(100vw / var(--ui)); height: calc(100vh / var(--ui)); height: calc(100dvh / var(--ui));
		--vw: calc(1vw / var(--ui)); --vh: calc(1vh / var(--ui));
		transform: scale(var(--ui)); transform-origin: 0 0; overflow-x: hidden; overflow-y: auto; }
	/* the pre-game screens sit over the sea backdrop; each one is a full-canvas layer that scrolls by itself */
	.pre { z-index: 1; overflow: hidden; }
	.screen { position: absolute; inset: 0; display: flex; overflow-x: hidden; overflow-y: auto; }
	.home { display: block; flex: none; background: none; border: 0; padding: 0; }
	.logo { display: block; width: 100%; height: auto; filter: drop-shadow(0 14px 30px rgba(0, 0, 0, 0.6)); }
	.row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
	.vrule { align-self: stretch; width: 1px; background: var(--hair); }
	.pretoast { position: absolute; top: 18px; left: 50%; transform: translateX(-50%); z-index: 30; max-width: calc(100% - 32px); text-align: center; }
	.warntoast { border-color: rgba(240, 160, 60, 0.7); color: #ffd9a8; }
	/* fixed slots: a message that comes and goes never changes a window's size */
	.slot { min-height: 1.35em; margin: 0; line-height: 1.35; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
	.gempty { margin: auto; text-align: center; }
	/* the map window: step through the maps */
	.mapnav { position: absolute; top: 50%; transform: translateY(-50%); z-index: 3; display: grid; place-items: center; width: 34px; height: 34px; border-radius: 50%; cursor: pointer;
		color: var(--brass-hi); background: rgba(4, 14, 26, 0.82); border: 1px solid var(--brass-line); }
	.mapnav.prev { left: 10px; } .mapnav.next { right: 10px; }
	.mapnav:hover:not(:disabled) { border-color: var(--brass); }
	.mapnav:disabled { opacity: 0.35; cursor: default; }
	.mapstep { display: none; align-items: center; gap: 8px; }

	/* ------------------------------------------------ landing · role · admin · menu · join */
	.s-col { padding: 32px max(40px, 7%); }
	.leftcol { width: 420px; max-width: 100%; margin: auto 0; display: flex; flex-direction: column; align-items: flex-start; }
	/* the GM tools: two bubbles a row with the icon beside the words — a little wider so every title fits */
	.s-col.gmhub .leftcol { width: 470px; }
	.s-col .home { width: 168px; margin: 0 0 20px -10px; transform-origin: 0 0; will-change: transform; }
	.s-col.compact .home { width: 124px; margin-bottom: 14px; }
	.stage { position: relative; width: 100%; transition: height 0.32s cubic-bezier(0.2, 0.8, 0.2, 1); }
	.step { position: absolute; top: 0; left: 0; right: 0; display: flex; flex-direction: column; gap: 16px; }
	.phoneonly { display: none; }
	/* a dark pool behind the crest so its banner reads over the island */
	.home { position: relative; isolation: isolate; }
	.home::before { content: ''; position: absolute; inset: -12% -10%; z-index: -1; border-radius: 50%; pointer-events: none;
		background: radial-gradient(closest-side, rgba(3, 12, 24, 0.72), rgba(3, 12, 24, 0.38) 62%, transparent); }
	/* each screen's title sits on a dark plate so it reads over the island */
	.head { display: flex; flex-direction: column; gap: 6px; margin-bottom: 8px; align-self: flex-start; padding: 10px 18px 12px; border-radius: 14px;
		background: linear-gradient(180deg, rgba(4, 14, 26, 0.84), rgba(4, 14, 26, 0.7)); border: 1px solid var(--brass-line); box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4); }
	.head .t-label { color: var(--brass-hi); }
	.head .t-h1 { text-shadow: 0 2px 10px rgba(0, 0, 0, 0.6); }
	/* the menu cards: the two teams' orange → blue */
	.choices :global(.choice) { min-height: 96px; color: #fff; border-color: rgba(255, 255, 255, 0.3);
		background: linear-gradient(105deg, rgba(214, 104, 26, 0.95) 0%, rgba(150, 82, 120, 0.93) 55%, rgba(40, 104, 200, 0.95) 100%); }
	.choices :global(.choice:hover) { border-color: rgba(255, 255, 255, 0.7); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(255, 255, 255, 0.25); }
	.choices :global(.choice-ic) { width: 58px; height: 58px; color: #fff; background: rgba(4, 14, 26, 0.38); border-color: rgba(255, 255, 255, 0.55); box-shadow: none; }
	.choices :global(.choice .c-muted) { color: rgba(255, 255, 255, 0.86); }
	.choices :global(.choice-go) { color: #fff; }
	.choices :global(.choice .t-h2) { text-shadow: 0 1px 3px rgba(0, 0, 0, 0.45); }
	.choices { display: flex; flex-direction: column; gap: 16px; width: 100%; position: relative; }
	/* the menu's third card: hangs one gap below the last, outside the measured height */
	.choices :global(.choice.hang) { position: absolute; left: 0; right: 0; top: calc(100% + 16px); }
	/* the GM tools: every tool one bubble, two across — the icon BESIDE the words (stacked, a short window pushed the
	   icon over the bubble's top edge) */
	.choices.gmgrid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
	.choices.gmgrid :global(.choice) { min-height: 0; height: clamp(64px, 8.6vh, 84px); padding: 6px 10px; flex-direction: row; justify-content: flex-start; align-items: center; text-align: left; gap: 9px; overflow: hidden; }
	.choices.gmgrid :global(.choice-ic) { width: 36px; height: 36px; flex: none; font-size: 20px; }
	.choices.gmgrid :global(.choice-ic svg) { width: 1em; height: 1em; }
	.choices.gmgrid :global(.choice.gmwide) { grid-column: 1 / -1; height: 52px; flex-direction: row; gap: 10px; }
	.choices.gmgrid :global(.choice.gmwide.half) { grid-column: auto; }
	.choices.gmgrid :global(.choice.gmwide.half .t-h2) { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.choices.gmgrid :global(.choice.gmwide .choice-ic) { width: 30px; height: 30px; font-size: 16px; }
	.choices.gmgrid :global(.choice.gmwide .choice-txt) { flex-direction: row; align-items: baseline; gap: 10px; }
	.choices.gmgrid :global(.choice-txt) { align-items: flex-start; min-width: 0; max-width: 100%; }
	.choices.gmgrid :global(.choice .t-h2), .choices.gmgrid :global(.choice .t-body) { max-width: 100%; overflow: hidden; text-overflow: ellipsis; }
	.choices.gmgrid :global(.choice .t-h2) { font-size: 19px; line-height: 1.1; white-space: nowrap; }
	.choices.gmgrid :global(.choice .t-body) { font-size: 13px; white-space: nowrap; }
	.step .signout { align-self: stretch; justify-content: center; }
	.step .formpanel { display: flex; flex-direction: column; gap: 16px; padding: 24px 26px; }
	.step .formpanel .row { margin-top: 4px; }
	.field.up { text-transform: uppercase; }
	.field--code::placeholder { letter-spacing: 0.12em; }
	.step .openpanel { display: flex; flex-direction: column; gap: 10px; padding: 18px 26px 22px; }
	/* a fixed-size list (it never grows the window): as tall as the screen allows, up to three rows */
	/* exactly three rows tall; a fourth game scrolls */
	.glist { --gr: 64px; --gg: 8px; display: flex; flex-direction: column; gap: var(--gg); height: calc(var(--gr) * 3 + var(--gg) * 2); overflow-y: auto; flex: none; }
	.glist .gcard { flex: none; min-height: 0; height: var(--gr); }
	/* your own game in progress (your name is in its seats) — green = yes, come back in */
	.glist .gcard .go.back { color: #4ade80; }

	/* ------------------------------------------------------------------- create game */
	/* a little more water over the island behind a full screen of panels */
	.s-create, .s-lobby { background: linear-gradient(180deg, rgba(4, 17, 32, 0.5) 0%, rgba(4, 17, 32, 0.22) 26%, rgba(4, 17, 32, 0.22) 72%, rgba(4, 17, 32, 0.55) 100%); }
	.s-create { padding: 20px 32px; }
	.cwrap { width: min(1080px, 100%); margin: auto; padding-top: 58px; }
	.cwrap .cbox { padding: 0 44px 24px; }
	/* the tide line along the top edge, the crest sitting on it */
	.cbox::before { content: ''; position: absolute; left: 18px; right: 18px; top: -1px; height: 3px; border-radius: 3px;
		background: linear-gradient(90deg, transparent 0%, var(--orange) 14%, var(--brass) 50%, var(--blue) 86%, transparent 100%); }
	.chead { position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; margin: -58px 0 16px; }
	.chead .home { width: 120px; }
	.chead .playtabs { width: min(340px, 100%); margin-top: 4px; }
	.playtabs :global(.seg-opt) { white-space: nowrap; }
	.cform { display: flex; flex-direction: column; }
	.cgrid { display: grid; grid-template-columns: minmax(0, 1fr) 1px minmax(0, 1fr); gap: 0 40px; }
	.ccol { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
	.cform .crule { margin: 18px 0; }
	.g-map { min-height: 0; }
	.mapbox { flex: 1; display: flex; flex-direction: column; min-height: 0; }
	.mapframe { flex: 1; min-height: 240px; }
	/* the map's name sits on the picture's bottom edge, half in, half out (the stage leaves room under the frame) */
	.mapstage { position: relative; flex: 1; display: flex; flex-direction: column; min-height: 0; padding-bottom: 22px; }
	.mapcap { position: absolute; left: 50%; bottom: 22px; z-index: 3; max-width: 86%; transform: translate(-50%, 50%); pointer-events: none; }
	.mapcap > span { display: block; padding: 8px 20px; border-radius: var(--r-pill); background: linear-gradient(180deg, #0f2c48, #071a2e); border: 1px solid var(--brass);
		box-shadow: 0 0 0 3px rgba(216, 179, 106, 0.14), 0 6px 14px rgba(0, 0, 0, 0.5); font-size: var(--fs-h3); color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.mapcap b { font-weight: 400; color: var(--brass-hi); }
	.mapmeta .mapname, .mapmeta .msum { display: none; } /* (phones show these beside a small picture) */
	.cxchips { display: flex; gap: 8px; }
	.cxchips .chip { flex: 1 1 0; min-width: 0; min-height: 56px; padding: 0 4px; }
	.cxchips :global(.ico) { width: 20px; height: 20px; }
	.cfoot { display: flex; align-items: center; gap: 16px; margin-top: 18px; padding-top: 18px; border-top: 1px solid var(--hair); }
	.labr { cursor: pointer; flex: none; }
	.lblrow { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 0; }
	.lblrow .labr { padding-block: 2px; font-size: 12px; line-height: 1.2; }
	.labr.on { border-color: var(--brass, #d8b36a); color: var(--brass, #d8b36a); box-shadow: inset 0 0 0 1px var(--brass, #d8b36a); }
	.csum { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 6px 8px; margin: 0 auto; min-width: 0; white-space: nowrap; }
	/* waves / Life with their own ± — the counts are edited where they are shown */
	.pstep { gap: 6px; padding-left: 4px; padding-right: 4px; }
	.pstep.is-custom { border-color: var(--brass); }
	.pstep .pv b { font-weight: 400; color: var(--brass-hi); }
	.pbtn { display: grid; place-items: center; width: 24px; height: 24px; padding: 0; border-radius: 50%; cursor: pointer;
		color: var(--brass-hi); background: rgba(13, 40, 66, 0.9); border: 1px solid var(--brass-line); font-size: 12px; }
	.pbtn:hover:not(:disabled) { border-color: var(--brass); }
	.pbtn:disabled { opacity: 0.35; cursor: default; }
	.createbtn { min-width: 220px; flex: none; }

	/* ------------------------------------------------------------------------- lobby */
	.s-lobby { padding: 0 28px; }
	.lbox { width: min(1240px, 100%); margin: auto; padding: 18px 0; display: flex; flex-direction: column; gap: 16px; }
	.lbody { display: flex; flex-direction: column; gap: 16px; }
	.lhead { display: flex; align-items: center; gap: 20px; }
	.ltop { display: flex; align-items: center; gap: 18px; }
	.ltop .home { width: 84px; }
	.roomblock { display: flex; flex-direction: column; gap: 2px; }
	.roomblock .roomcode { color: var(--ink); text-shadow: 0 2px 12px rgba(0, 0, 0, 0.6); }
	.copybtn.done { border-color: var(--ready); color: var(--ready-hi); }
	.lyou { display: flex; align-items: center; gap: 14px; margin-left: auto; }
	.you { text-shadow: 0 2px 10px rgba(0, 0, 0, 0.7); white-space: nowrap; }
	.lyou .swaphint { display: inline-flex; align-items: center; gap: 6px; color: var(--ink); white-space: nowrap; }
	.conn.connecting .cdot, .conn.reconnecting .cdot { animation: blink 1s ease-in-out infinite; }
	@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
	.connbanner { justify-content: center; }
	.ltable { display: grid; grid-template-columns: 330px minmax(0, 1fr) 330px; gap: 20px; height: 404px; }
	.tseats { position: relative; flex: 1; display: flex; flex-direction: column; gap: 10px; padding: 14px; min-height: 0; }
	.tseats.many { gap: 6px; padding: 10px; }
	.tseats.many .seat { min-height: 56px; padding: 4px 10px; }
	.tseats.many .token { width: 40px; height: 40px; font-size: 17px; border-width: 4px; }
	.tseats.many .seat.seat--open .token { border-width: 2px; }
	.tseats .seat--open .token :global(.ico) { width: 20px; height: 20px; }
	.seat-top { display: flex; align-items: center; gap: 6px; min-width: 0; }
	.seat-top :global(.tag) { flex: none; }
	.tseats .crown :global(.ico), .tseats .badge :global(.ico) { width: 1em; height: 1em; stroke-width: 3; }
	.lboard { min-width: 0; }
	.lboard .setbtn { position: absolute; top: 8px; left: 8px; z-index: 2; display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 12px; border-radius: 999px; font: inherit; font-size: 12px; color: #1b1408; background: linear-gradient(180deg, #f4dfa8, #d8b36a); border: 1px solid #f4dfa8; cursor: pointer; }
	.lboard .setbtn:hover { filter: brightness(1.06); }
	.lboard .tdrag { position: absolute; top: 8px; right: 8px; z-index: 2; display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 10px; border-radius: 999px; font: inherit; font-size: 12px; color: var(--ink-2, #c9d3dd); background: rgba(6, 18, 32, 0.82); border: 1px solid rgba(216, 179, 106, 0.45); cursor: pointer; }
	.lboard .tdrag.on { color: #2a1c06; background: linear-gradient(180deg, #f6e2ad, #d8b36a); border-color: #f9ebc6; }
	.lboard .tdrag:disabled { cursor: default; opacity: 0.85; }
	.lboard .tdrag :global(svg) { width: 13px; height: 13px; }
	.lbody .setup { display: grid; grid-template-columns: minmax(0, 1fr); gap: 26px; padding: 16px 24px 18px; }
	.scol { display: flex; flex-direction: column; gap: 10px; min-width: 0; }
	.lblrow { display: flex; align-items: center; gap: 12px; min-width: 0; min-height: 24px; }
	.lblrow .t-label { white-space: nowrap; }
	.lblrow .hint { display: inline-flex; align-items: center; gap: 6px; min-width: 0; color: var(--ink-2); }
	.scol .swatches { flex-wrap: nowrap; align-items: center; gap: 8px; min-height: 44px; }
	.swatch.is-locked:disabled { opacity: 0.5; background: var(--sc); box-shadow: inset 0 2px 3px rgba(255, 255, 255, 0.25), 0 0 0 1px rgba(255, 255, 255, 0.3); }
	.swatch.is-locked.is-on:disabled { opacity: 1; box-shadow: inset 0 2px 3px rgba(255, 255, 255, 0.25), 0 0 0 2px var(--deep), 0 0 0 4px var(--brass-hi); }
	.specs { display: flex; flex-wrap: nowrap; align-items: center; gap: 2px 16px; height: 30px; overflow: hidden; }
	.speclbl { margin-right: -8px; }
	.spec { display: inline-flex; align-items: center; gap: 2px; }
	.spec .kickx { width: 30px; height: 30px; }
	/* a guest reads the host's choice: still brass (blue only ever means the Titans), just quieter */
	.lbox .lactions { display: flex; align-items: center; gap: 14px; padding: 12px 14px; }
	.boardframe .pic { position: absolute; inset: 0; width: 100%; height: 100%; display: block; opacity: 0; transition: opacity 0.35s ease; }
	.boardframe .pic:global(.on) { opacity: 1; }
	.lactions .lhint { flex: 1; min-height: 1.35em; margin: 0; text-align: right; color: var(--ink); text-shadow: 0 1px 6px rgba(0, 0, 0, 0.8); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.lactions .btn-lg { min-width: 190px; }
	.lactions .leave { min-width: 120px; margin-right: auto; }

	/* in-game toast for a seat takeover (the game branch above) */
	.seattoast { position: fixed; top: 14px; left: 50%; transform: translateX(-50%); z-index: 40; padding: 8px 16px; border-radius: 999px;
		background: rgba(9, 13, 22, 0.92); border: 1px solid rgba(199, 154, 78, 0.5); color: #f6ead2; font-weight: 700; font-size: 0.85rem; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.5); }

	/* --------------------------------------------------------------------- coin flip */
	.coinstage { display: flex; flex-direction: column; align-items: center; transform: scale(var(--ui)); }
	.coinring { position: relative; width: 230px; height: 230px; margin-top: 22px; border-radius: 50%; perspective: 900px; transition: box-shadow 0.5s ease; }
	.coinring::before { content: ''; position: absolute; inset: -70px; border-radius: 50%; background: radial-gradient(closest-side, rgba(216, 179, 106, 0.2), rgba(216, 179, 106, 0) 100%); }
	.coinring.done { box-shadow: 0 0 0 2px var(--brass), 0 0 0 10px rgba(216, 179, 106, 0.12), 0 0 70px var(--tc-line), 0 30px 60px rgba(0, 0, 0, 0.6); }
	.coin { width: 100%; height: 100%; position: relative; transform-style: preserve-3d; transition: transform 1.55s cubic-bezier(0.2, 0.75, 0.2, 1); }
	.coin .face { position: absolute; inset: 0; width: 100%; height: 100%; backface-visibility: hidden; border-radius: 50%; filter: drop-shadow(0 14px 30px rgba(0, 0, 0, 0.55)); }
	.coin .back { transform: rotateY(180deg); }
	.coinstage .coincap { margin-top: 34px; color: var(--ink-2); text-shadow: 0 2px 14px rgba(0, 0, 0, 0.6); }
	.coinstage .coincap.done { color: var(--ink); }
	.coinstage .coincap.done.or { color: var(--orange-hi); }
	.coinstage .coincap.done.bl { color: var(--blue-hi); }
	.coinsub { margin-top: 10px; min-height: 1.3em; }

	/* ------------------------------------------- an upright tablet: the column centred over the island */
	@media (min-width: 761px) and (max-aspect-ratio: 1/1) {
		.s-col { padding: 32px 40px; }
		.leftcol { margin: auto; align-items: center; }
		.s-col .home, .s-col.compact .home { margin-left: 0; }
		.head { align-items: center; text-align: center; }
	}
	/* a narrow window (the canvas is under 1440 wide): the lobby's settings stack */
	@media (min-width: 761px) and (max-width: 1007px), (orientation: landscape) and (max-height: 520px) {
		.ltable { grid-template-columns: 290px minmax(0, 1fr) 290px; gap: 14px; }
		.lbody .setup { grid-template-columns: minmax(0, 1fr); gap: 14px; }
		.seat-top { flex-wrap: wrap; row-gap: 2px; }
		.lhead { gap: 12px; }
		.lyou { gap: 10px; }
		}

	/* a phone on its side: the desktop lobby on a 600-tall canvas (`uiL`) — everything fits one screen: a slim header,
	   the teams and the board filling the middle, the token colours on one line, the buttons along the foot */
	.pre.land .s-lobby { padding: 0 20px; overflow: hidden; }
	.pre.land .lbox { width: 100%; height: 100%; margin: 0; padding: 10px 0; gap: 10px; }
	.pre.land .lbody { flex: 1; min-height: 0; gap: 10px; }
	.pre.land .ltable { flex: 1; min-height: 0; height: auto; grid-template-columns: 300px minmax(0, 1fr) 300px; gap: 14px; }
	.pre.land .ltop .home { width: 58px; }
	.pre.land .roomblock .roomcode { font-size: 40px; }
	.pre.land .lbody .setup { padding: 8px 16px; }
	.pre.land .scol { flex-direction: row; align-items: center; gap: 16px; }
	.pre.land .scol .lblrow { flex: none; }
	.pre.land .lblrow .hint { display: none; }
	/* 21 colours (2026-12-22): two rows of 11 — one row squeezed them to 12 px on a sideways phone */
	.pre.land .scol .swatches { flex: 0 1 auto; min-width: 0; min-height: 0; display: grid; grid-template-columns: repeat(11, 38px); gap: 6px 8px; }
	.pre.land .scol .swatches .swatch { width: 38px; min-width: 0; max-width: 38px; height: auto; aspect-ratio: 1; }
	.pre.land .specs { flex: 1; min-width: 0; height: auto; justify-content: flex-end; }
	.pre.land .lbox .lactions { padding: 8px 12px; }
	.pre.land .lhead { gap: 14px; }
	.pre.land .lyou { gap: 10px; min-width: 0; }
	.pre.land .lyou .connlbl { display: none; }
	.pre.land .lyou .you { font-size: 18px; white-space: nowrap; }

	/* ------------------------------------------------------------------------ phones */
	@media (max-width: 760px) and (orientation: portrait) {
		.deskonly { display: none; }
		.phoneonly { display: inline; }
		.pre, .coinoverlay { --fs-label: 15px; } /* labels are sentences here: nothing under 15px on a phone */
		.s-col { padding: clamp(10px, 2.4dvh, 20px) 16px clamp(12px, 2.8dvh, 24px); }
		.leftcol { width: 100%; margin: auto; align-items: center; }
		.s-col .home { width: 132px; margin: 0 0 14px; }
		.s-col.compact .home { width: 96px; margin-bottom: 10px; }
		.head { align-items: center; text-align: center; align-self: center; padding: 8px 16px 10px; }
		.step .formpanel { padding: 16px; gap: 14px; }
		.step .openpanel { padding: 14px 16px 16px; }
		.choices { gap: 12px; }
		.choices :global(.choice.hang) { top: calc(100% + 12px); }
		.choices :global(.choice) { min-height: 88px; padding: 12px 16px; gap: 14px; }
		.choices :global(.choice-ic) { width: 52px; height: 52px; font-size: 24px; }
		.choices.gmgrid { gap: 8px; }
		.choices.gmgrid :global(.choice) { height: clamp(56px, 9.2dvh, 90px); padding: 4px 6px; gap: 3px; flex-direction: column; justify-content: center; text-align: center; }
		.choices.gmgrid :global(.choice-txt) { align-items: center; }
		.choices.gmgrid :global(.choice-ic) { width: clamp(28px, 4.6dvh, 40px); height: clamp(28px, 4.6dvh, 40px); font-size: 18px; }
		.choices.gmgrid :global(.choice .t-h2) { font-size: 17px; }
		.choices.gmgrid :global(.choice .t-body) { display: none; }
		.choices.gmgrid :global(.choice.gmwide) { height: 40px; }
		.step .signout { min-height: 40px; height: 40px; }

		/* create: a top line, one scrolling panel, the actions pinned to the bottom edge */
		.s-create { padding: 0; overflow: hidden; }
		.cwrap { width: 100%; height: 100%; margin: 0; padding: 0; }
		.cwrap .cbox { height: 100%; display: flex; flex-direction: column; padding: 0; border: 0; border-radius: 0; background: none; box-shadow: none; -webkit-backdrop-filter: none; backdrop-filter: none; }
		.cbox::before { display: none; }
		.chead { flex: none; flex-direction: row; gap: 12px; margin: 0; padding: 12px 12px 8px; }
		.chead .home { width: 46px; }
		.chead .playtabs { flex: 1; width: auto; min-width: 0; margin: 0; }
		.cbody { flex: 1; min-height: 0; overflow-y: auto; padding: 2px 12px 14px; }
		/* the form sits in the middle of the room between the title and the buttons (2026-12-22, the user: centre it on every phone) */
		.cbody { display: flex; flex-direction: column; }
		.cform { margin-block: auto; flex: none; }
		.cform { gap: 12px; padding: 14px; border-radius: var(--r-lg); border: 1px solid var(--brass-line); background: var(--glass); box-shadow: var(--sh-2), inset 0 1px 0 rgba(255, 255, 255, 0.07); }
		.cgrid, .ccol { display: contents; }
		.cform .vrule, .crule { display: none; }
		.g-map { order: 9; }
		.cform :global(.seg-opt.has-sub) { min-height: 46px; }
		.cform :global(.seg-opt .sub) { display: none; }
					.cxchips { gap: 6px; }
		.cxchips .chip { min-height: 46px; }
		.cxchips :global(.ico) { width: 15px; height: 15px; }
		.mapbox { flex-direction: row; align-items: center; gap: 12px; }
		.mapbox .mapframe { flex: none; width: 118px; height: 72px; min-height: 0; border-radius: var(--r-md); }
		.mapstage { flex: none; padding-bottom: 0; }
		.mapcap { display: none; }
		.mapmeta { display: flex; flex-direction: column; align-items: flex-start; gap: 6px; min-width: 0; }
		.mapmeta .mapname { display: inline-flex; }
		.mapmeta .msum { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
		.msum .pstep { padding-top: 2px; padding-bottom: 2px; }
		.msum .pbtn { width: 22px; height: 22px; }
			.cfoot { flex: none; gap: 8px; margin: 0; padding: 10px 12px 12px; background: rgba(4, 15, 28, 0.95); border-top: 1px solid var(--brass-line); box-shadow: 0 -12px 30px rgba(0, 6, 14, 0.5); }
		.csum { display: none; }
		.createbtn { flex: 1; min-width: 0; }

		/* lobby: the room line, the board as a strip, the two teams side by side, one panel of settings */
		.s-lobby { padding: 0; overflow: hidden; }
		.lbox { width: 100%; height: 100%; margin: 0; padding: 0; gap: 0; }
		.lbody { flex: 1; min-height: 0; overflow-y: auto; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-content: start; grid-auto-rows: max-content; gap: 10px; padding: 10px 12px 14px; }
		.lhead, .ltable { display: contents; }
		.ltop, .lyou, .lboard, .setup, .connbanner { grid-column: 1 / -1; }
		.ltop { order: 1; gap: 10px; }
		.lboard { order: 2; height: 124px; }
		.lyou { order: 3; margin: 0; gap: 10px; flex-wrap: wrap; min-height: 44px; }
		.connbanner { order: 4; }
		.lbody :global(.teamcard) { order: 5; border-radius: var(--r-md); }
		.setup { order: 6; }
		.ltop .home { width: 46px; }
		.roomblock { flex-direction: row; align-items: baseline; gap: 8px; margin-right: auto; }
		.roomblock .roomcode { font-size: 30px; }
		.ltop .copybtn { min-height: 44px; padding: 0 14px; font-size: var(--fs-body); }
		.lyou .you { flex: 1; order: -1; font-size: 16px; }
		.connlbl { display: none; }
		.lyou .conn { padding: 0 11px; }
		.lyou .flipbtn { padding: 0 12px; }
		.lyou .flipbtn :global(.ico) { display: none; }
		.conn.reconnecting .connlbl, .conn.closed .connlbl, .conn.connecting .connlbl { display: inline; }
		.lyou .swaphint { font-size: 15px; }
		.lboard :global(.cap) { left: 8px; right: 8px; bottom: 8px; }
		.lboard .setbtn { width: 26px; padding: 0; justify-content: center; } .lboard .setbtn .slbl { display: none; }
		.lboard :global(.cap > span) { padding: 5px 12px; white-space: normal; text-align: center; border-radius: 14px; }
		.lbody :global(.band) { min-height: 44px; padding: 0 8px; gap: 5px; font-size: 16px; letter-spacing: 0.02em; }
		.lbody :global(.band img) { width: 22px; height: 22px; }
		.lbody :global(.band-count) { letter-spacing: 0; word-spacing: -0.12em; }
		.lbody :global(.teammark) { width: 130px; height: 130px; right: -24px; bottom: -26px; }
		.tseats, .tseats.many { gap: 6px; padding: 8px; }
		.tseats .seat, .tseats.many .seat { min-height: 62px; padding: 5px 6px; gap: 8px; }
		.tseats .token { width: 40px; height: 40px; font-size: 17px; border-width: 4px; }
		.tseats .seat.seat--open .token { border-width: 2px; }
		.tseats :global(.seat-name) { font-size: 17px; }
		.tseats :global(.seat-body) { gap: 3px; }
		.tseats :global(.state) { font-size: 15px; }
		.tseats .seat-top { flex-direction: column; align-items: flex-start; gap: 3px; }
		.tseats .seat-top :global(.seat-name) { max-width: 100%; }
		.tseats .hosttag { display: none; }
		.tseats div.seat :global(.state:not(.is-ready)), .tseats .seat--me :global(.state), .tseats :global(.state .ico) { display: none; }
		.tseats :global(.seat-kick) { width: 34px; margin-right: -2px; }
		.lbody .setup { display: flex; flex-direction: column; gap: 14px; padding: 12px; }
		.lblrow { flex-wrap: wrap; gap: 2px 10px; }
		.scol .swatches { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; justify-items: center; }
		.swatches .swatch { width: 100%; max-width: 44px; }
						.lbox .lactions { flex: none; flex-wrap: wrap; gap: 8px; padding: 10px 12px 12px; border: 0; border-radius: 0; background: rgba(4, 15, 28, 0.95); border-top: 1px solid var(--brass-line); box-shadow: 0 -12px 30px rgba(0, 6, 14, 0.5); }
		.lactions .lhint { order: -1; flex: 1 0 100%; text-align: center; }
		.lactions .btn-lg { flex: 1 1 0; min-width: 0; padding: 0 10px; }
		.lactions .leave { flex: 0 0 92px; min-width: 0; margin: 0; padding: 0 8px; min-height: var(--h-btn-lg); }

		.coinring { width: 190px; height: 190px; }

		/* ONE screen on every phone: Create and the lobby size themselves to the screen's height
		   (dvh = the visible height, browser bars excluded), so nothing ever scrolls */
		.mapnav { display: none; }
		.mapstep { display: inline-flex; }
		.mapstep .pbtn { width: 26px; height: 26px; }
		.s-create, .s-lobby { --h-btn: clamp(38px, 6.2dvh, 50px); --h-btn-lg: clamp(42px, 7dvh, 56px); }
		.chead { padding: clamp(6px, 1.2dvh, 12px) 12px clamp(4px, 0.9dvh, 8px); }
		.chead .home { width: clamp(34px, 6dvh, 46px); }
		.cbody { overflow: hidden; padding: clamp(6px, 1.2dvh, 14px) 12px; }
		.cform { gap: clamp(5px, 1.1dvh, 12px); padding: clamp(9px, 1.6dvh, 14px); }
		.cform :global(.fld) { gap: clamp(3px, 0.7dvh, 8px); }
		.cform :global(.seg-opt.has-sub), .cform :global(.seg-opt) { min-height: clamp(32px, 5.3dvh, 46px); }
		.cxchips .chip { min-height: clamp(32px, 5.3dvh, 46px); }
		.mapbox .mapframe { width: clamp(84px, 14dvh, 118px); height: clamp(52px, 8.6dvh, 72px); }
		.mapmeta { gap: clamp(3px, 0.6dvh, 6px); }
		.cfoot { padding: clamp(6px, 1.1dvh, 10px) 12px clamp(8px, 1.4dvh, 12px); }

		.lbody { overflow: hidden; gap: clamp(5px, 1dvh, 10px); padding: clamp(6px, 1.1dvh, 10px) 12px clamp(6px, 1.2dvh, 14px); }
		.ltop .home { width: clamp(34px, 6dvh, 46px); }
		.roomblock .roomcode { font-size: clamp(22px, 3.8dvh, 30px); }
		.ltop .copybtn { min-height: clamp(34px, 5.6dvh, 44px); }
		.lboard { height: clamp(48px, 11dvh, 124px); }
		.lyou { min-height: clamp(34px, 5.6dvh, 44px); }
		.lyou .flipbtn { min-height: clamp(34px, 5.6dvh, 44px); }
		.lbody :global(.band) { min-height: clamp(32px, 5.2dvh, 44px); }
		.tseats, .tseats.many { gap: clamp(3px, 0.7dvh, 6px); padding: clamp(4px, 0.9dvh, 8px); }
		.tseats .seat, .tseats.many .seat { min-height: clamp(40px, 7dvh, 62px); padding-top: 3px; padding-bottom: 3px; }
		.tseats .token { width: clamp(28px, 5dvh, 40px); height: clamp(28px, 5dvh, 40px); font-size: clamp(13px, 2.1dvh, 17px); }
		.lbody .setup { gap: clamp(5px, 1dvh, 14px); padding: clamp(7px, 1.2dvh, 12px); }
		.scol .swatches { gap: clamp(4px, 0.8dvh, 8px); min-height: 0; }
		.swatches .swatch { max-width: clamp(28px, 5dvh, 44px); }
		.specs { height: clamp(20px, 3.2dvh, 30px); }
		.lbox .lactions { gap: clamp(5px, 0.9dvh, 8px); padding: clamp(6px, 1.1dvh, 10px) 12px clamp(8px, 1.4dvh, 12px); }
		.lactions .lhint { white-space: nowrap; }
		/* "soon" options: a dimmed style is enough on a phone (no extra line of text) */
		.cform :global(.seg-opt .soon), .cxchips :global(.soon), .cxchips .lab { display: none; }
		.maprow { display: flex; align-items: center; gap: 8px; min-width: 0; }
		.maprow .mapname { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 15px; }
		.mapstep { flex: none; gap: 4px; white-space: nowrap; }
		.lboard :global(.cap > span) { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; font-size: 13px; padding: 3px 10px; }
		.mapmeta .msum { flex-direction: row; flex-wrap: nowrap; gap: 4px; }
		.msum .pstep { font-size: 13px; gap: 3px; padding-left: 2px; padding-right: 2px; }
		/* join: the crest and the open-games list follow the screen's height */
		.s-col.compact .home { width: clamp(48px, 9dvh, 96px); margin-bottom: clamp(4px, 1dvh, 10px); }
		.glist { --gr: clamp(41px, 6.4dvh, 60px); --gg: 6px; }
		.formpanel .playtabs :global(.seg-opt) { min-height: clamp(32px, 5.3dvh, 46px); }
		.glist .gcard { padding-top: 0; padding-bottom: 0; gap: 10px; }
		.glist .gcard .who { gap: 2px; }
		.step .openpanel { padding: 10px 14px 12px; gap: 6px; }
		.step .formpanel { gap: clamp(8px, 1.6dvh, 14px); padding: clamp(10px, 1.8dvh, 16px); }
		/* the lobby on a short screen: the seat's second line goes, the swatches shrink */
		.tseats :global(.state) { font-size: 13px; }
		.swatches .swatch { max-width: clamp(26px, 4.6dvh, 44px); }
	}
	@media (max-width: 380px) {
		.lbody :global(.band) { font-size: 14px; }
	}
	@media (max-width: 760px) and (orientation: portrait) and (max-height: 800px) {
		.tseats .seat.seat--open :global(.state) { display: none; }
		.tseats .seat, .tseats.many .seat { min-height: clamp(36px, 6dvh, 50px); }
		.lblrow .hint { display: none; }
	}
	.cxchips .lab { margin-left: 6px; font-size: 10px; letter-spacing: 0.14em; text-transform: uppercase; color: #5eead4; }
</style>

<script lang="ts">
	import { hasPower, emActing, warpSlots, crackNow, lineHexes, RE_REWIND, RE_WARP, RE_TEMPORAL, heroPidOf, bodiesOf, isDouble, crowdOn, crowdBonus, crowdField, type TurnCtx } from '$lib/heropower';
	import { afterUpdate, onDestroy, onMount } from 'svelte';
	import { readable, type Readable } from 'svelte/store';
	import BoardCanvas from '$lib/BoardCanvas.svelte';
	import CardLayer from '$lib/CardLayer.svelte';
	import SpellToast from '$lib/hud2/SpellToast.svelte';
	import EssenceWisps from '$lib/hud2/EssenceWisps.svelte';
	import { castNow as gyCastNow, guardNow, castsAttack, spellNums, attackSpell } from '$lib/gydion';
	import { schoolIcon, schoolOf, SCHOOL_COLOR } from '$lib/cards/spells';
	const guardIcon = schoolIcon('abjuration');
	import DefeatSplash from '$lib/DefeatSplash.svelte';
	import BattleSplash from '$lib/BattleSplash.svelte';
	import ForfeitAsk from '$lib/hud2/ForfeitAsk.svelte';
	import NebkherSplash from '$lib/hud2/NebkherSplash.svelte';
	import EmmittSplash from '$lib/hud2/EmmittSplash.svelte';
	import IgnatiaSplash from '$lib/hud2/IgnatiaSplash.svelte';
	import EquilibriumSwirl from '$lib/hud2/EquilibriumSwirl.svelte';
	import ChaosFlip from '$lib/hud2/ChaosFlip.svelte';
	import TakaSwapToast from '$lib/hud2/TakaSwapToast.svelte';
	import TokenWave from '$lib/hud2/TokenWave.svelte';
	import ReadyForWar from '$lib/hud2/ReadyForWar.svelte';
	import SnorriSplash from '$lib/hud2/SnorriSplash.svelte';
	import LaughBurst from '$lib/hud2/LaughBurst.svelte';
	import ComicBurst from '$lib/hud2/ComicBurst.svelte';
	import ApplauseSign from '$lib/hud2/ApplauseSign.svelte';
	import CrowdTicket from '$lib/hud2/CrowdTicket.svelte';
	import { COMIC_TIMING } from '$lib/hud2/comic';
	import PushSplash from '$lib/PushSplash.svelte';
	import VictorySplash from '$lib/VictorySplash.svelte';
	import ControlWheel, { type WheelItem } from '$lib/ControlWheel.svelte';
	import { boardPrefs, type BoardPrefs, type HeroFx } from '$lib/boardPrefs';
	import { rethemesFor, themeFor, mapKey } from '$lib/board/rethemes';
	import type { Order } from '$lib/hud2/HudDash.svelte';
	import { privRadius } from '$lib/privateRadius';
	import HudTop from '$lib/hud2/HudTop.svelte';
	import PhoneTop from '$lib/hud2/PhoneTop.svelte';
	import AttackSplash from '$lib/hud2/AttackSplash.svelte';
	import GameLobby from '$lib/hud2/GameLobby.svelte';
	import { LANE } from '$lib/battle';
	import { heroById, heroLogo, portraitCss } from '$lib/heroes';
	import { teamName, teamAdj, aMinion, placeName } from '$lib/teams';
	import { createRecorder } from '$lib/recorder';
	import { statsFromJournal } from '$lib/gamestats'; // battle report
	import { zoneName, zoneTable } from '$lib/zones';
	import { effectLabel } from '$lib/effects';
	import { battleZone, canBattleRemove, pushLane, laneNotes, heavyImmune, returnPatch, minionCount, inZone } from '$lib/battle';
	import lifeSplit from '$lib/images/life_split.png';
	import { heroCards } from '$lib/cards/deck';
	import { attackFigures } from '$lib/attackValue';
	import { ultimateIndex, allowedMoves } from '$lib/cards/cardstate';
	import { uiLayout, layoutVars } from '$lib/layout';
	import { placeToken, moveToken, effectiveHex, MINES, tokenName, tokensLeft, removalOptions, applyRemoval, removalLog, canRemove, type ArmToken, type RemovalOption } from '$lib/tokens';
	import {
		colorHex, movePiece, teamForSeat, throneHex, minionCoins, heroDefeatSummary, canRespawn, freeSpawns, teamOf, clearable, turnKey, 
		type MatchState, type Player, type MatchSession, type Team, type ConnStatus, type Piece
	, minionDefense, hurrying, actorOf as actorNow, heroSpawns } from '$lib/match';
	import { autoOn, cardOf, behindRule, spacesBehind, heroesOn, leapSpaces, swapMinions, spawnPoints, auraRadius, immuneNow, attackBarred, discardOffer, giftOffer, saveCards, markOf } from '$lib/autocards';

	export let session: MatchSession;
	export let ms: Readable<MatchState>;
	export let players: Readable<Player[]>;
	export let clientId: string;
	export let room: string;
	export let onLeave: () => void;
	/** something extra drawn on the board, above the pieces (the replay's hero paths); board units, never hit-tested */
	/** the replay: no card-reveal curtain */
	export let noCurtain = false;
	/** a replay: the board, the sea and the big moments' splashes only — no HUD of any kind; the caller lays its own
	 *  controls over it and says how much room they take (`bareInset`, px) */
	export let bare = false;
	/** watch from this team's side (the replay's flip): its base at the bottom, the splashes drawn from its side */
	export let viewAs: Team | null = null;
	export let bareInset = { t: 60, b: 80, l: 0, r: 0 };
	export let boardOver: import('svelte').Snippet<[{ at: (hex: string) => { x: number; y: number }; size: number; rot: number }]> | undefined = undefined;
	// quietly journal the game; a full game (first turn → win) is filed away when it ends
	const recorder = createRecorder(room, clientId);
	$: recorder.tick($ms);
	$: gameStats = $ms.wonBy ? statsFromJournal(recorder.journal()) : null; // battle report: this browser's journal (null = it did not see the whole game)
	// pings (match.ts): the dash button arms one (the next board tap pings; pressed again =
	// a general ping on your own hero), Alt+click / a long press ping straight away
	const pingsS = session.pings ?? readable([]);
	let pingArmed = false;
	$: boardPings = $pingsS.map((p) => ({ id: p.id, hex: p.hex, color: colorHex(p.color) }));
	function doPing(hex: string | null) { pingArmed = false; if (hex && !watcher) session.ping?.(hex); }
	function pingButton() {
		if (watcher) return;
		if (!pingArmed) { pingArmed = true; return; }
		const me = $ms.pieces?.[clientId];
		pingArmed = false;
		if (me) session.ping?.(me.hex);
	}

	const status = session.status;
	const canUndo = session.canUndo;
	let logOpen = true;
	$: lifeMax = $ms.lifeMax || ($ms.lifeTok?.orange?.length ?? 8);

	// real game art for the HUD (life-counter medallions + tie-breaker token)
	const art = import.meta.glob('./images/hud/*.webp', { eager: true, import: 'default' }) as Record<string, string>;
	const lifeArt = (t: Team, side: 'front' | 'back') => art[`./images/hud/life_${t}_${side}.webp`];
	const tieArt = (t: Team) => art[`./images/hud/tiebreaker_${t}.webp`];
	const atkIcon = (import.meta.glob('./cards/images/attack.png', { eager: true, import: 'default' }) as Record<string, string>)['./cards/images/attack.png'];
	// waves = the shared minion waves; no dedicated counter art in the lib, so we
	// use the minion sprite as the wave token.
	const minionArt = import.meta.glob('./images/minions/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	const waveIcon = minionArt['./images/minions/orange_melee.png'];

	// per-token flip animation (like the tie-breaker), keyed per token
	let flips: Record<string, boolean> = {};
	function flip(key: string) {
		flips = { ...flips, [key]: false };
		requestAnimationFrame(() => {
			flips = { ...flips, [key]: true };
			setTimeout(() => (flips = { ...flips, [key]: false }), 450);
		});
	}

	// Each token toggles independently: click a token to flip it full ↔ spent.
	// Life tokens, wave tokens and the tie-breaker: the HOST only (2026-10-27, the user — players kept flipping them by accident)
	function toggleLife(team: Team, i: number) {
		if (!iAmHost) return;
		const arr = [...($ms.lifeTok?.[team] ?? [])];
		arr[i] = !arr[i];
		const count = arr.filter(Boolean).length;
		session.act(`${teamAdj(team)} Life ${$ms.life[team]} → ${count}`,
			{ lifeTok: { ...$ms.lifeTok, [team]: arr }, life: { ...$ms.life, [team]: count } });
	}
	function toggleWave(i: number) {
		if (!iAmHost) return;
		const arr = [...($ms.waveTok ?? [])];
		arr[i] = !arr[i];
		const count = arr.filter(Boolean).length;
		session.act(`Waves ${$ms.waves} → ${count}`, { waveTok: arr, waves: count });
	}

	// Flip animations are driven by the SHARED state: whenever a life/wave token or
	// the tie-breaker changes — whoever clicked it — every client plays the flip.
	function playTieFlip() {
		tieFlip = false; // restart the flip even on rapid re-clicks
		requestAnimationFrame(() => { tieFlip = true; setTimeout(() => (tieFlip = false), 450); });
	}
	let prevTok: { orange: boolean[]; blue: boolean[]; wave: boolean[]; tie: Team } | null = null;
	$: watchFlips($ms.lifeTok, $ms.waveTok, $ms.tieBreaker);
	function watchFlips(lifeTok: MatchState['lifeTok'] | undefined, waveTok: boolean[] | undefined, tie: Team) {
		const cur = { orange: [...(lifeTok?.orange ?? [])], blue: [...(lifeTok?.blue ?? [])], wave: [...(waveTok ?? [])], tie };
		if (prevTok) {
			const was = prevTok;
			(['orange', 'blue'] as Team[]).forEach((t) => cur[t].forEach((v, i) => { if (was[t][i] !== undefined && was[t][i] !== v) flip(`l${t}${i}`); }));
			cur.wave.forEach((v, i) => { if (was.wave[i] !== undefined && was.wave[i] !== v) flip(`w${i}`); });
			if (was.tie !== tie) playTieFlip();
		}
		prevTok = cur;
	}

	// orient the board so the local player's base sits at the bottom
	$: mySeat = $players.find((p) => p.id === clientId)?.seat ?? -1;
	$: myTeam = teamForSeat(mySeat, $ms.seats);
	$: orientation = (viewAs ?? myTeam) === 'orange' ? 180 : 0;
	// splashes are drawn from your side: your team on the right (spectators watch as blue)
	// forfeit vote (match.ts applyForfeit): only the voting team sees it
	$: seatedMe = mySeat >= 0 && mySeat < $ms.seats;
	$: ffVote = $ms.forfeit && seatedMe && $ms.forfeit.team === myTeam && !$ms.wonBy ? $ms.forfeit : null;
	$: ffLobby = (!seatedMe || $ms.wonBy ? 'off' : ffVote ? 'asked' : 'can') as 'off' | 'can' | 'asked';
	$: ffMembers = ffVote ? Object.entries($ms.seatMap ?? {}).filter(([seat]) => teamForSeat(Number(seat), $ms.seats) === ffVote.team)
		.map(([, v]) => ({ id: v.id, name: v.name, color: colorHex($players.find((p) => p.id === v.id)?.color ?? ''), yes: ffVote.votes.includes(v.id) })) : [];
	$: ffAsker = ffVote ? ($ms.seatMap ? Object.values($ms.seatMap).find((v) => v.id === ffVote.by)?.name : null) ?? 'A teammate' : '';
	const forfeitVote = (yes: boolean) => session.cardAction({ kind: 'forfeit', pid: clientId, yes });
	// the host: forfeit for away players (not while the OTHER team is voting)
	$: ffAway = iAmHost && !$ms.wonBy ? Object.fromEntries(seatRows.filter((r) => r.id && !r.present && r.team && (!$ms.forfeit || $ms.forfeit.team === r.team))
		.map((r) => [r.id, $ms.forfeit?.votes.includes(r.id) ? 'yes' : 'can'])) as Record<string, 'can' | 'yes'> : {};
	const forfeitFor = (id: string) => session.cardAction({ kind: 'forfeit', pid: clientId, yes: true, for: id });
	$: viewTeam = (viewAs ?? (mySeat >= 0 && mySeat < $ms.seats ? myTeam : 'blue')) as Team;
	$: iAmHost = $ms.host === clientId;
	// a WATCHER (no seat, not the host) only watches: they can look around the board, read cards and the log, and ask
	// for a seat — but never move, remove, spawn or ping anything. A host without a seat keeps every host power.
	$: watcher = !(mySeat >= 0 && mySeat < $ms.seats) && !iAmHost;
	$: if (watcher) { selPieceId = null; pingArmed = false; }

	// ── in-game manage menu: seats, spectators, kick, seat-takeover approvals ──
	let manageOpen = false;
	$: presentIds = new Set($players.map((p) => p.id));
	$: spectators = $players.filter((p) => p.seat < 0);
	$: seatRequests = $ms.seatRequests ?? [];
	$: myRequestSeat = seatRequests.find((r) => r.id === clientId)?.seat ?? -1;
	$: seatRows = Array.from({ length: $ms.seats }, (_, seat) => {
		const owner = $ms.seatMap?.[String(seat)] ?? $players.find((p) => p.seat === seat) ?? null;
		const id = owner ? ('id' in owner ? owner.id : (owner as Player).id) : '';
		const nm = owner ? ('name' in owner ? owner.name : (owner as Player).name) : '';
		const hero = id ? ($ms.cards?.[id]?.hero ?? $ms.draft?.picks?.[id] ?? '') : '';
		return { seat, id, name: nm, hero, team: teamForSeat(seat, $ms.seats), present: !!id && presentIds.has(id) };
	});
	function kickSeat(id: string) { if (iAmHost && id) session.kick(id); }
	function requestSeat(seat: number) { session.requestSeat(seat); }
	function resolveSeat(id: string, ok: boolean) { if (iAmHost) session.resolveSeat(id, ok); }
	function giveSeat(id: string, seat: number) { if (iAmHost && id) session.giveSeat(id, seat); }
	function passHost(id: string) { if (iAmHost && id) session.passHost(id); }
	let hostArm = '', hostArmT: ReturnType<typeof setTimeout> | null = null;
	function hostTap(id: string) {
		if (hostArm !== id) { hostArm = id; if (hostArmT) clearTimeout(hostArmT); hostArmT = setTimeout(() => (hostArm = ''), 3000); return; }
		hostArm = ''; passHost(id);
	}
	// the host's quiet coin fix: on desktop in the lobby's Deck window, on phones (no host deck there) a pill in the lobby
	function hostCoins(id: string, d: number) { if (iAmHost && id) session.cardAction({ kind: 'hostCoins', pid: clientId, target: id, delta: d }); }
	$: purses = iAmHost && mobile ? Object.fromEntries(Object.entries($ms.cards ?? {}).map(([id, c]) => [id, c.coins])) : {};
	function openDeckFor(id: string) { if (iAmHost && id) cardLayer?.openDeckFor(id); }
	function openRunesFor(id: string) { if (iAmHost && id) cardLayer?.openRunesFor(id); }
	function openGoldFor(id: string) { if (iAmHost && id) cardLayer?.openGoldFor(id); }
	function openBookFor(id: string) { if (iAmHost && id) cardLayer?.openBookFor(id); }

	$: boardPieces = Object.values(poofLinger.length ? { ...$ms.pieces, ...Object.fromEntries(poofLinger.map((q) => [q.id, q])) } : $ms.pieces).map((p) => ({
		id: p.id, hex: effectiveHex($ms.pieces, p), team: p.team, role: p.role, token: p.token === 'companion' ? undefined : p.token,
		// a marker riding on a hero is drawn as a small badge on that hero
		attachTo: p.attachedTo && $ms.pieces[p.attachedTo] ? p.attachedTo : undefined,
		// Min's mines: skull side up until flipped; the owner gets a tiny reminder of which is which
		mine: p.token && MINES.has(p.token) ? (p.faceDown ? 'down' : 'up') as 'down' | 'up' : undefined,
		peek: p.faceDown && p.owner === clientId ? (p.token === 'token_blast' ? 'B' : 'D') : undefined,
		// hero pieces draw the player icon (portrait); companions are letter discs
		hero: p.hero && !p.token ? p.hero : undefined,
		face: p.face || undefined, // Razzle's bodies: which face each wears
		letter: p.token === 'companion' ? (p.label?.[0] ?? '?').toUpperCase() : undefined,
		sym: p.hero ? heroLogo(p.hero) : undefined,
		label: p.hero ? (heroById(p.hero)?.name?.[0]?.toUpperCase() ?? '?') : (p.label ?? ''),
		color: p.color ? colorHex(p.color) : undefined,
		// heavies are immune while another minion of theirs stands in the battle zone (host can override)
		immune: p.role === 'heavy' && heavyImmune($ms, p.id) ? true : undefined,
		// Gydion's Shield / Invulnerability for the round: the Abjuration hand on his piece
		guard: p.kind === 'hero' && (($ms.cards?.[p.id]?.hero === 'gydion' && guardNow($ms, p.id, $ms.round).length) || immuneNow($ms, heroPidOf(p) ?? p.id).length) ? guardIcon : undefined,
		// hover label (mouse): the same name the toolbar shows, heroes/minions in their team colour
		name: labelOf(p), nameColor: teamText(p),
		hidden: poofHide.includes(p.id) || undefined,
		locked: watcher || clearing || (p.role === 'heavy' && !iAmHost && heavyImmune($ms, p.id)) ? true : undefined
	}));

	let board: BoardCanvas;
	let cardLayer: CardLayer;
	// the board: the host's three switches (shared state; unset = island, outline on, effects on), set from the
	// control centre. The outline follows the lane and goes once the game is won.
	// the board's look and its effects are each player's OWN choice (boardPrefs: this browser only, all effects
	// off by default) — switching one changes nobody else's screen
	$: boardLook = $boardPrefs.look;
	// a retheme of THIS map the player picked (board/rethemes.ts; Version bubble) — it replaces the look
	$: mapThemes = rethemesFor($ms.map?.name);
	$: boardTheme = themeFor($ms.map?.name, $boardPrefs.themes);
	const pickTheme = (id: string | null) => boardPrefs.set({ themes: { ...$boardPrefs.themes, [mapKey($ms.map?.name)]: id ?? '' } });
	// the 2.0 HUD (each player's own choice; phones keep their own layout)
	$: hud2 = !mobile;
	// the 2.0 phone (segment 9): PhoneTop + beam, the restyled strip, PhoneDash, PhoneBoard, ☰ = the lobby with the log
	// a phone on its side (2026-10-23): always the 2.0 phone pieces, laid out as Others | Board | You (see `.land`)
	$: phone2 = mobile;
	// a phone on its side: the side columns can be shelved (CardLayer drives these from boardPrefs shelfL / shelfR)
	let lShut = false, rShut = false;
	// a phone on its side: which long edge holds the notch / camera (the device turned anticlockwise puts its top on the
	// LEFT). The browser reports the same safe-area inset on both sides, so only the notch side keeps the full inset; the
	// other side and the corners (the top bar, the action pill) only clear the rounded corner. Unknown = both full.
	let notch: 'l' | 'r' | null = null;
	function readNotch() {
		if (typeof window === 'undefined') return;
		const wo = (window as unknown as { orientation?: number }).orientation;
		let a = typeof wo === 'number' ? wo : screen.orientation?.angle;
		if (a == null) { notch = null; return; }
		a = ((a % 360) + 360) % 360;
		notch = a === 90 ? 'l' : a === 270 ? 'r' : null;
	}
	onMount(() => {
		readNotch();
		const on = () => setTimeout(readNotch, 60);
		window.addEventListener('orientationchange', on);
		screen.orientation?.addEventListener?.('change', on);
		window.addEventListener('resize', on);
		return () => { window.removeEventListener('orientationchange', on); screen.orientation?.removeEventListener?.('change', on); window.removeEventListener('resize', on); };
	});
	let lobbyOpen = false;
	$: zoneNow = battleZone($ms);
	// how many minions each team's wave started with in the battle zone (its spawn points there)
	$: waveStarts = (() => {
		const cells = $ms.map?.cells ?? {}, zt = zoneTable($ms.map);
		const n = { orange: 0, blue: 0 };
		for (const h in cells) if (zt[h] === zoneNow) { if (cells[h] === 'spawnOrange') n.orange++; else if (cells[h] === 'spawnBlue') n.blue++; }
		return n;
	})();
	$: beamWon = $ms.wonBy && /throne|push/i.test($ms.wonBy.reason ?? '') ? $ms.wonBy.team : null;
	$: designW = gvw / lay.s;
	// the board's resting view leaves room for the bar, the columns and the dash (px)
	// the compact HUD parts (each player's own; see boardPrefs) and the room they leave the island
	$: allCompact = $boardPrefs.compact && $boardPrefs.cTop && $boardPrefs.cOrder && $boardPrefs.cLog;
	$: platesTop = $boardPrefs.compact && $boardPrefs.cTop;
	let topW = 640; // (from CardLayer) the compact top bar's width
	$: boardInset = bare ? bareInset : land ? { t: 4, b: 34, l: 0, r: 0 } : hud2 ? {
		t: ($boardPrefs.cTop ? 62 + ($boardPrefs.cOrder ? 30 : 60) + 6 : 172) * lay.s,
		b: 112 * lay.s,
		l: (platesTop ? 40 : $boardPrefs.compact ? 372 : 372) * lay.s,
		r: (platesTop && $boardPrefs.cLog ? 40 : 372) * lay.s
	} : null;
	// a piece's pills sit on four sides of its token, one family a side — Fight on top, Move right, Off the board below,
	// card Powers left — so each kind of action is always in the same place; an empty side borrows one from the fullest
	// (the opposite side first), and the rows / columns are placed so nothing can overlap (see `fanOf`)
	type Fam = 'fight' | 'move' | 'off' | 'power';
	type Pill = { label: string; fam: Fam; run?: () => void; kind?: 'go' | 'bad' | 'rem' | 'move' | 'imm' | 'force' | 'swap' | 'time'; coin?: number; off?: boolean; title?: string };
	$: if (!selPieceId) carryingSel = false;
	$: pills = !(hud2 || land) || !selPiece || ringAsk || carryingSel || swapFrom ? [] : forceMenu ? ([
		{ label: 'Discard', fam: 'fight', kind: 'force', run: () => forceSel(false), title: 'They discard a card' },
		{ label: 'Discard or die', fam: 'fight', kind: 'bad', coin: heroDefeatSummary($ms, clientId, selHero ?? '').coins, run: () => forceSel(true), title: 'They discard a card — or are defeated (you take the rewards)' },
		{ label: 'Back', fam: 'off', run: () => (forceMenu = false) }
	] as Pill[]) : ([
		selImmune ? { label: 'Immune', fam: 'fight', kind: 'imm', title: 'Heavy minions can\'t be moved, defeated or removed while another minion of their team is in the battle zone' } : null,
		canDefeatSel && selPiece.kind === 'hero' ? { label: attacks[selHero ?? ''] ? 'Under attack…' : selBarred ? 'Immune' : 'Attack', fam: 'fight', kind: 'go', off: !!attacks[selHero ?? ''] || selBarred, run: () => attackSel('attack'), title: selBarred ? 'A card makes them immune to your attacks' : undefined } : null,
		canBehindSel ? { label: `${behindCard} · ${behindHeroes.length}`, fam: 'power', kind: 'bad', off: !behindHeroes.length, run: behindSel, title: `An enemy hero in the ${behind?.n} spaces behind it discards a card${behind?.die ? ', or is defeated' : ''}` } : null,
		canDefeatSel && selPiece.kind === 'hero' ? { label: 'Defeat', fam: 'fight', kind: 'bad', coin: heroDefeatSummary($ms, clientId, selHero ?? '').coins, run: () => attackSel('defeat'), title: 'Not an attack: defeat them outright — same rewards' } : null,
		canDefeatSel && selPiece.kind === 'hero' ? { label: $ms.forced?.[selHero ?? ''] ? 'Discarding…' : 'Forced discard', fam: 'fight', kind: 'force', off: !!$ms.forced?.[selHero ?? ''], run: () => (forceMenu = true), title: 'A card makes them discard (or be defeated)' } : null,
		canDefeatSel && selPiece.kind !== 'hero' && (!selImmune || iAmHost) ? { label: 'Defeat', fam: 'fight', kind: 'bad', coin: minionCoins(selPiece.role), run: defeatSel } : null,
		selMovable ? { label: 'Move', fam: 'move', kind: 'move', run: moveSel, title: 'Pick it up — click a hex to put it down (or drag the piece)' } : null,
		selSwappable ? { label: 'Swap', fam: 'move', kind: 'swap', run: startSwap, title: 'Swap places with another piece' } : null,
		canMainSel ? { label: 'Make main', fam: 'move', kind: 'move', off: !!attacks[selHero ?? ''] || !!$ms.forced?.[selHero ?? ''], run: makeMain, title: 'Make this one your main piece — your radius and the rest measure from here' } : null,
		// powers come from the card in play: Emmitt's Rewind / Warp, Min's mines, the attack card's Clear (tokens next to you)
		canRewindSel ? { label: 'Rewind', fam: 'power', kind: 'time', run: rewindSel, title: 'Back to the Future: back to where they stood as the turn began' } : null,
		canWarpSel ? { label: 'Warp', fam: 'power', kind: 'time', run: warpSel, title: 'Time Warp: they swap their card in play for one of their resolved cards' } : null,
		canHurrySel ? { label: 'Hurry up', fam: 'power', kind: 'time', run: hurrySel, title: 'Hurry up!: their unresolved card counts as printed initiative 11' } : null,
		canFlip ? { label: selPiece.faceDown ? 'Flip — reveal' : 'Flip face down', fam: 'power', run: flipMine } : null,
		ownHeroSel && ownAttack && selPiece.id === clientId ? { label: `Clear${clearCount ? ` ${clearCount}` : ''}`, fam: 'power', off: !clearCount, run: startClear, title: 'Your attack card: remove tokens next to your hero' } : null,
		ownHeroSel ? { label: 'Defeated', fam: 'off', kind: 'bad', run: selfDefeatAsk, title: 'You were defeated (not by an Attack): choose who gets the reward' } : null,
		// Razzle with doubles takes her bodies off from her hero button's panel (her reds, after the attack); the host may
		// take another player's double off any time
		ownHeroSel && myBodies <= 1 ? { label: 'Remove', fam: 'off', kind: 'rem', run: selfRemoveAsk, title: 'A card effect takes your hero off the board — back with your next card' } : null,
		!ownHeroSel && iAmHost && isDouble(selPiece) ? { label: 'Remove', fam: 'off', kind: 'rem', run: bodyRemoveAsk, title: 'Take this double off the board' } : null,
		canBattleSel ? { label: 'For the battle', fam: 'off', kind: 'rem', run: battleTakeSel, title: 'Remove it for the minion battle' } : null,
		canRemoveSel && selPiece.kind !== 'hero' && (!selImmune || iAmHost) ? { label: 'Remove', fam: 'off', kind: 'rem', run: openRemove } : null
	].filter(Boolean) as Pill[]);
	$: fan = fanOf(pills);
	const PILL_H = 32, PILL_GAP = 6;
	const SIDES: [Fam, string][] = [['fight', 'top'], ['move', 'right'], ['off', 'bottom'], ['power', 'left']];
	/** the pills by side; empty sides borrow the last pill of the fullest side (the opposite one first) for balance */
	function fanOf(list: Pill[]) {
		const side: Record<Fam, Pill[]> = { fight: [], move: [], off: [], power: [] };
		for (const p of list) side[p.fam].push(p);
		const opp: Record<Fam, Fam> = { fight: 'off', off: 'fight', move: 'power', power: 'move' };
		for (let moved = true; moved; ) {
			moved = false;
			for (const f of ['power', 'off', 'move', 'fight'] as Fam[]) {
				if (side[f].length) continue;
				const donors = (Object.keys(side) as Fam[]).filter((d) => side[d].length > 1 && !(d === 'fight' && side[d][side[d].length - 1].kind === 'imm'))
					.sort((a, b) => side[b].length - side[a].length || (b === opp[f] ? 1 : 0) - (a === opp[f] ? 1 : 0));
				if (!donors.length) continue;
				side[f].push(side[donors[0]].pop()!); moved = true;
			}
		}
		// the side columns are centred on the token; the top / bottom rows clear the token AND the taller column
		const n = Math.max(side.move.length, side.power.length);
		const colH = n ? n * PILL_H + (n - 1) * PILL_GAP : 0;
		return { ...side, half: colH / 2 + PILL_GAP };
	}
	const touchOnly = typeof matchMedia !== 'undefined' && matchMedia('(hover: none)').matches;
	$: glowZone = (boardLook === 'island' || !!boardTheme) && $boardPrefs.zone && !$ms.wonBy ? battleZone($ms) : null;

	// ── the control centre: one button → a wheel over the board (view controls inside, the board's switches outside)
	let wheelOpen = false;
	let deckCovered = false;
	let phoneStatus: { planning: boolean; countdown: boolean; dots: { color: string; ok: boolean }[]; order: { portrait: string; color: string; team: string }[]; acting: number; reversed?: boolean } | null = null; // the phone top bar's middle: planning dots / the acting order // the deck / a level-up choice is open: the sea, rims and wisps rest under it
	const ICON = {
		recenter: '<circle cx="12" cy="12" r="7" /><path d="M12 2v4M12 18v4M2 12h4M18 12h4" /><circle cx="12" cy="12" r="1.4" />',
		rotl: '<path d="M4 10a8 8 0 1 1 2 6" /><path d="M4 4v6h6" />',
		rotr: '<path d="M20 10a8 8 0 1 0-2 6" /><path d="M20 4v6h-6" />',
		zin: '<circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5L21 21M10.5 7.5v6M7.5 10.5h6" />',
		zout: '<circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5L21 21M7.5 10.5h6" />',
		views: '<path d="M3 8.5a2 2 0 0 1 2-2h2.2l1.4-2h6.8l1.4 2H19a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /><circle cx="12" cy="13" r="3.6" />',
		island: '<path d="M12 2.5l8.2 4.75v9.5L12 21.5l-8.2-4.75v-9.5z" /><path d="M7 14c1.5-2 3-2.6 5-1.2s3.4.8 5-1.3" />',
		doodle: '<path d="M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z" /><path d="M9 15.5l2-5 1.4 2.4 1.2-1.4 1.9 4" />',
		ink: '<path d="M18.5 3.5l2 2-9.8 9.8-3 1 1-3z" /><path d="M14.5 7.5l2 2" /><path d="M4 20c2.5-1.6 5-1.6 7.5 0s5 1.6 8.5-.4" />',
		classic: '<path d="M12 2.5l8.2 4.75v9.5L12 21.5l-8.2-4.75v-9.5z" /><path d="M12 2.5v19M3.8 7.25l16.4 9.5M20.2 7.25l-16.4 9.5" />',
		zone: '<path d="M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z" stroke-dasharray="3 2.4" /><circle cx="12" cy="12" r="2.4" />',
		rims: '<circle cx="12" cy="12" r="8" /><path d="M12 4v2M20 12h-2M12 20v-2M4 12h2M17.7 6.3l-1.4 1.4M17.7 17.7l-1.4-1.4M6.3 17.7l1.4-1.4M6.3 6.3l1.4 1.4" />',
		waves: '<path d="M2 9c2.5-2.5 4.5-2.5 7 0s4.5 2.5 7 0 4.5-2.5 6 0" /><path d="M2 15c2.5-2.5 4.5-2.5 7 0s4.5 2.5 7 0 4.5-2.5 6 0" />',
		fx: '<path d="M2 15c2.5-2.5 4.5-2.5 7 0s4.5 2.5 7 0 4.5-2.5 6 0" /><path d="M12 3v3M6.5 5.5l1.6 2M17.5 5.5l-1.6 2" />',
		wisps: '<path d="M12 12a1.5 1.5 0 0 1 3 0a3 3 0 0 1-6 0a4.5 4.5 0 0 1 9 0a6 6 0 0 1-12 0a7.5 7.5 0 0 1 15 0" />',
		dash: '<path d="M12 3c1 3.5 4.5 5 4.5 9.5a4.5 4.5 0 0 1-9 0c0-2 1-3.2 2-4.2.2 1.6 1 2.6 2 2.7-.7-2.6-.2-5.4.5-8z" />',
		laugh: '<path d="M4.5 12a7.5 7.5 0 1 0 15 0 7.5 7.5 0 1 0-15 0" /><path d="M8 13.5q4 4 8 0z" /><path d="M8.5 9.5l1.6 1M15.5 9.5l-1.6 1" />',
		cue: '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z" />',
		beam: '<path d="M2 14h7M15 14h7" /><circle cx="12" cy="14" r="2.6" /><path d="M12 8.5v-3M8.6 9.8 7 8M15.4 9.8 17 8" />',
		hud: '<rect x="3" y="4" width="18" height="16" rx="2" /><path d="M3 9h18M8 9v11M16 9v11" />',
		heroes: '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5l-5.3 2.9 1.2-6-4.5-4.1 6-.7z" />',
		back: '<path d="M15 6l-6 6 6 6" />',
		lock: '<rect x="5" y="10.5" width="14" height="10" rx="2" /><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" />',
		hudAll: '<rect x="3" y="4" width="18" height="16" rx="2" /><path d="M7 9h10M7 13h10M7 17h6" />',
		hudTop: '<rect x="3" y="4" width="18" height="6" rx="1.5" /><path d="M3 14h18M3 18h18" stroke-opacity=".35" />',
		hudBoards: '<rect x="3" y="5" width="8" height="5" rx="1.2" /><rect x="13" y="5" width="8" height="5" rx="1.2" /><path d="M5 12v3M8 12v5M15 12v2M18 12v4" />',
		hudOrder: '<rect x="3" y="9" width="18" height="6" rx="3" /><circle cx="7.5" cy="12" r="1.3" /><circle cx="12" cy="12" r="1.3" /><circle cx="16.5" cy="12" r="1.3" />',
		hudLog: '<rect x="3" y="13" width="9" height="7" rx="1.5" /><path d="M14 15h7M14 18h5M5.5 15.5h4M5.5 18h3" />',
		spawn: '<path d="M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z" /><path d="M12 8v8M8 12h8" />',
		push: '<path d="M2 9c2.5-2.5 4.5-2.5 7 0s4.5 2.5 7 0 4.5-2.5 6 0" /><path d="M2 15c2.5-2.5 4.5-2.5 7 0s4.5 2.5 7 0 4.5-2.5 6 0" />',
		// a breaking wave, curling to the right (mirrored for the left)
		waveR: '<path d="M2 19.5h20" /><path d="M3 19.5c1-6.5 5-10.5 10-10.5 3.6 0 6 2.3 6 5 0 1.8-1.4 3-3 3-1.4 0-2.4-1-2.4-2.3 0-1 .7-1.7 1.6-1.7" />',
		waveL: '<g transform="matrix(-1 0 0 1 24 0)"><path d="M2 19.5h20" /><path d="M3 19.5c1-6.5 5-10.5 10-10.5 3.6 0 6 2.3 6 5 0 1.8-1.4 3-3 3-1.4 0-2.4-1-2.4-2.3 0-1 .7-1.7 1.6-1.7" /></g>',
		zoom: '<circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5L21 21M8 8.8h5M10.5 6.3v5M8 12.6h5" />',
		turn: '<path d="M4.5 11a7.5 7.5 0 0 1 13.2-4.6M19.5 13a7.5 7.5 0 0 1-13.2 4.6" /><path d="M18.4 2.8v4h-4M5.6 21.2v-4h4" />',
		version: '<path d="M12 3l9 5-9 5-9-5z" /><path d="M3 12.5l9 5 9-5" /><path d="M3 16.5l9 5 9-5" />',
		ok: '<path d="M5 12.5l4.5 4.5L19 7.5" />',
		no: '<path d="M6 6l12 12M18 6L6 18" />'
	};
	// the host's wave push from the wheel: pick a side, then a green Confirm (or a red Cancel) — no accidental pushes
	let pushAsk: Team | null = null;
	$: if (!wheelOpen) pushAsk = null;
	function wheelPush(t: Team) {
		pushAsk = null;
		const patch = pushLane($ms, t);
		session.act(laneNotes($ms, patch).join(' · ') + ' (by hand)', patch);
		wheelOpen = false;
	}
	const minionSprites = import.meta.glob('./images/minions/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	// the board's own minion token (board/MinionDefs, on the page with the board), sized to the wheel's 24-unit icon
	const minionIcon = (t: Team, r: string) => `<use href="#mn-token-${t}-${r}" transform="translate(12 12) scale(0.118)" />`;
	void minionSprites;
	const ROLE_NAME: Record<string, string> = { melee: 'Melee', ranged: 'Ranged', heavy: 'Heavy' };
	const TEAM_LBL: Record<Team, string> = { orange: '#ffb27a', blue: '#9cc8ff' };
	// the wheel's Heroes bubble: each 4★ hero in this game with effects; a tap shows that hero's switches
	const HERO_FX_SW: Record<string, [HeroFx, string, string][]> = {
		ignatia: [['igEq', 'Balance', "Ignatia's 'Controlled Chaos' toast"], ['igSwirl', 'Swirl', 'The tomoe swirling round her token as Equilibrium starts'], ['igChaos', 'Chaos', "Chaos Incarnate's coin flip"]],
		snorri: [['snInscribe', 'Runes', "Snorri's 'inscribes the runes' banner"], ['runeFlare', 'Ignite', 'A rune flaring as it becomes active']],
		takahide: [['tkSwap', 'Swap', "Takahide's gold swap toast"], ['tkWave', 'Wave', 'The gold wave off his token on a swap'], ['tkWar', 'War', 'Ready for War']],
		emmitt: [['emToast', 'Reverse', "Emmitt's 'next turn runs backwards' toast"], ['emClock', 'Clock', "The reversed turn's hourglass"]],
		nebkher: [['laugh', 'Laugh', "NebKher's laugh bursting from his token"]],
		razzle: [['rzTickets', 'Tickets', "Crowd Control's tickets landing on her doubles"], ['rzApplause', 'Applause', 'The APPLAUSE sign when she survives an attack with her silver'], ['rzPoof', 'Poof', 'A comic smoke cloud as her doubles appear and vanish'], ['rzComic', 'Comics', "Razzle's comic bursts (POW!, BAM!…)"], ['rzShuffle', 'Shuffle', "Razzle's tokens shuffling when one of her is attacked"]],
		gydion: [['spells', 'Spells', "Gydion's spell toast"], ['essence', 'Essence', "Prepare Spells' essence wisps"]]
	};
	let heroFx: string | null = null;
	$: boardPrefs.useGame(`${room}-${$ms.gameId ?? 0}`);
	function heroWheelOf(p: BoardPrefs, cards: Record<string, { hero?: string }> | undefined, me: string, pick: string | null): WheelItem[] {
		const mine = cards?.[me]?.hero;
		const present = Object.keys(HERO_FX_SW).filter((h) => Object.values(cards ?? {}).some((c) => c.hero === h));
		const sw = (h: string): [HeroFx, string, string][] => [
			...(h === mine && hasPower(h) ? [['dash', 'Dashboard', "Your hero button's effects"] as [HeroFx, string, string]] : []),
			...HERO_FX_SW[h],
			...(h === 'razzle' && mine === 'razzle' ? [['sparkle', 'Sparkles', 'The sparkles round your button (ultimate)'] as [HeroFx, string, string]] : [])
		];
		if (pick && present.includes(pick)) {
			const list = sw(pick);
			const allOn = list.every(([k]) => p[k]);
			return [
				{ id: 'hx-back', label: 'Back', icon: ICON.back, title: 'Back to the heroes', act: () => (heroFx = null) },
				{ id: 'hx-all', label: allOn ? 'All off' : 'All on', icon: ICON.fx, on: allOn, title: `Every ${heroById(pick)?.name ?? pick} effect ${allOn ? 'off' : 'on'}`,
					act: () => boardPrefs.set(Object.fromEntries(list.map(([k]) => [k, !allOn]))) },
				...list.map(([k, label, what]) => ({ id: `hx-${k}`, label, icon: ICON.cue, on: p[k], title: `${what}: ${p[k] ? 'on' : 'off'}`, act: () => boardPrefs.set({ [k]: !p[k] }) }))
			];
		}
		return present.map((h) => ({ id: `hx-${h}`, label: heroById(h)?.name ?? h, raw: true, on: sw(h).some(([k]) => p[k]),
			icon: `<image href="${heroLogo(h)}" x="1" y="1" width="22" height="22" />`, title: `${heroById(h)?.name ?? h}'s effects`, act: () => (heroFx = h) }));
	}
	$: heroWheel = heroWheelOf($boardPrefs, $ms.cards, clientId, heroFx);
	const wheelHub: WheelItem = { id: 'recenter', label: 'Recenter', icon: ICON.recenter, act: () => board?.reset() };
	$: onIsland = boardLook === 'island' && !boardTheme;
	$: drawnLand = boardLook === 'island' || !!boardTheme; // the zone outline is drawn on the island and on a retheme
	$: wheelRing = [
		{ id: 'fx', label: 'Effects', icon: ICON.fx, title: 'Effects — only on your screen', act: () => {}, sub: [
			{ id: 'rims', label: 'Rims', icon: ICON.rims, on: $boardPrefs.rims, title: `The minions' turning rims: ${$boardPrefs.rims ? 'on' : 'off'}`, act: () => boardPrefs.set({ rims: !$boardPrefs.rims }) },
			{ id: 'zone', label: 'Zone', icon: ICON.zone, on: drawnLand && $boardPrefs.zone, disabled: !drawnLand,
				title: drawnLand ? `Battle zone outline: ${$boardPrefs.zone ? 'on' : 'off'}` : 'The battle zone outline is drawn on the island only', act: () => boardPrefs.set({ zone: !$boardPrefs.zone }) },
			{ id: 'sea', label: 'Waves', icon: ICON.waves, on: onIsland && $boardPrefs.sea, disabled: !onIsland,
				title: onIsland ? `Moving sea: ${$boardPrefs.sea ? 'on' : 'off'}` : 'The sea is drawn on the island only', act: () => boardPrefs.set({ sea: !$boardPrefs.sea }) },
			{ id: 'wisps', label: 'Wisps', icon: ICON.wisps, on: $boardPrefs.wisps, title: `The spirit swirl on spaces to act on: ${$boardPrefs.wisps ? 'on' : 'off'}`, act: () => boardPrefs.set({ wisps: !$boardPrefs.wisps }) },
			{ id: 'cue', label: 'Cue', icon: ICON.cue, on: $boardPrefs.turnCue, title: `The YOUR TURN cue when your card acts: ${$boardPrefs.turnCue ? 'on' : 'off'}`, act: () => boardPrefs.set({ turnCue: !$boardPrefs.turnCue }) },
			...(hud2 || phone2 ? [{ id: 'beam', label: 'Beam', icon: ICON.beam, on: $boardPrefs.beam, title: `The beam's spark and pulses: ${$boardPrefs.beam ? 'on' : 'off'}`, act: () => boardPrefs.set({ beam: !$boardPrefs.beam }) }] : [])
		] },
		// the 4★ heroes in this game with effects of their own: a hero → its switches (on for every new game)
		...(heroWheel.length ? [{ id: 'heroes', label: 'Heroes', icon: ICON.heroes, title: 'Hero effects — only on your screen, this game only', act: () => {}, sub: heroWheel }] : []),
		{ id: 'zoom', label: 'Zoom', icon: ICON.zoom, title: 'Zoom in / out', act: () => {}, sub: [
			{ id: 'zout', label: 'Out', icon: ICON.zout, act: () => board?.zoomBtn(1 / 1.2) },
			{ id: 'zin', label: 'In', icon: ICON.zin, act: () => board?.zoomBtn(1.2) },
			// phones: a pinch that zooms by accident — the lock keeps the zoom where it is (the buttons still work)
			...(mobile ? [{ id: 'zlock', label: $boardPrefs.zoomLock ? 'Locked' : 'Lock', icon: ICON.lock, on: $boardPrefs.zoomLock,
				title: $boardPrefs.zoomLock ? 'Zoom lock on: pinching does not zoom' : 'Zoom lock: stop pinch-zoom', act: () => boardPrefs.set({ zoomLock: !$boardPrefs.zoomLock }) }] : [])
		] },
		{ id: 'turn', label: 'Turn', icon: ICON.turn, title: 'Turn the board', act: () => {}, sub: [
			{ id: 'rotl', label: 'Left', icon: ICON.rotl, title: 'Turn anticlockwise (45°)', act: () => board?.rotateBy(-45) },
			{ id: 'rotr', label: 'Right', icon: ICON.rotr, title: 'Turn clockwise (45°)', act: () => board?.rotateBy(45) }
		] },
		// the HUD: each part expanded or compact (lit = compact), or all at once — only on your screen, remembered
		...(hud2 ? [{ id: 'hud', label: 'HUD', icon: ICON.hud, on: allCompact, title: 'The HUD: expanded or compact, part by part (only on your screen)', act: () => {}, sub: [
			{ id: 'hud-all', label: allCompact ? 'Expand' : 'Compact', icon: ICON.hudAll, on: allCompact, title: allCompact ? 'Expand every part' : 'Make every part compact',
				act: () => { const c = !allCompact; boardPrefs.set({ compact: c, cTop: c, cOrder: c, cLog: c }); } },
			{ id: 'hud-top', label: 'Top bar', icon: ICON.hudTop, on: $boardPrefs.cTop, title: `Top bar: ${$boardPrefs.cTop ? 'compact' : 'expanded'}`, act: () => boardPrefs.set({ cTop: !$boardPrefs.cTop }) },
			{ id: 'hud-boards', label: 'Boards', icon: ICON.hudBoards, on: $boardPrefs.compact, title: `Player boards: ${$boardPrefs.compact ? 'nameplates' : 'expanded'}`, act: () => boardPrefs.set({ compact: !$boardPrefs.compact }) },
			{ id: 'hud-order', label: 'Order', icon: ICON.hudOrder, on: $boardPrefs.cOrder, title: `Initiative / planning bar: ${$boardPrefs.cOrder ? 'compact' : 'expanded'}`, act: () => boardPrefs.set({ cOrder: !$boardPrefs.cOrder }) },
			{ id: 'hud-log', label: 'Log', icon: ICON.hudLog, on: $boardPrefs.cLog, title: `Chronicle: ${$boardPrefs.cLog ? 'compact, bottom left' : 'expanded'}`, act: () => boardPrefs.set({ cLog: !$boardPrefs.cLog }) }
		] }] : []),
		{ id: 'views', label: 'Views', icon: ICON.views, title: 'Saved views', act: () => {} },
		// which version of things you see: the map's look and (desktop) the HUD — only on your screen
		{ id: 'version', label: 'Version', icon: ICON.version, title: 'Map look — only on your screen', act: () => {}, sub: [
			{ id: 'look', label: boardLook === 'island' ? 'Island' : 'Classic', icon: boardLook === 'island' ? ICON.island : ICON.classic, on: onIsland,
				title: `Map: ${boardLook === 'island' ? 'the island' : 'classic tiles'} (only on your screen)`,
				// with a retheme on, the first tap goes back to the plain look; then it switches Island / Classic
				act: () => (boardTheme ? pickTheme(null) : boardPrefs.set({ look: boardLook === 'island' ? 'classic' : 'island' })) },
			// this map's own rethemes (any future ones land here too)
			...mapThemes.map((t) => ({ id: `theme-${t.id}`, label: t.label, icon: t.id === 'doodle' ? ICON.doodle : ICON.ink, on: boardTheme === t.id,
				title: `${t.title} — ${boardTheme === t.id ? 'on' : 'off'} (only on your screen)`, act: () => pickTheme(boardTheme === t.id ? null : t.id) }))
		] },
		{ id: 'spawn', label: 'Spawn', icon: ICON.spawn, disabled: !iAmHost, title: iAmHost ? 'Spawn a minion — then tap a hex' : 'Spawn a minion (the host)', act: () => {},
			sub: (['orange', 'blue'] as Team[]).flatMap((t) => MINION_ROLES.map((r) => ({ id: `sp-${t}-${r}`, label: ROLE_NAME[r] ?? r, labelColor: TEAM_LBL[t], raw: true, icon: minionIcon(t, r),
				title: `${t === 'orange' ? 'Atlantean' : 'Titan'} ${r} minion`, act: () => { armSpawn(t, r); wheelOpen = false; } }))) },
		// the push: each side's wave breaks the way that side pushes on YOUR screen (your team towards the left);
		// a pick turns that bubble into Confirm and the other into Cancel, where they stand
		{ id: 'push', label: 'Push', icon: ICON.push, disabled: !iAmHost || !!$ms.wonBy, title: iAmHost ? 'Push the wave (host override)' : 'Push the wave (the host)', act: () => {},
			sub: (['blue', 'orange'] as Team[]).map((t) => pushAsk
				? (t === pushAsk ? { id: 'push-ok', label: 'Confirm', icon: ICON.ok, tone: 'ok', act: () => pushAsk && wheelPush(pushAsk) } : { id: 'push-no', label: 'Cancel', icon: ICON.no, tone: 'bad', act: () => (pushAsk = null) })
				: { id: `push-${t}`, label: t === 'blue' ? 'Titan' : 'Atlantean', icon: t === viewTeam ? ICON.waveL : ICON.waveR, tone: t, title: `${t === 'blue' ? 'Titan' : 'Atlantean'} push`, act: () => (pushAsk = t) }) }
	] as WheelItem[];
	// every lingering card effect in play (switched on from a played card)
	$: activeFx = $ms.effects ?? [];
	// area radii (set from each player's dash): centred on that player's hero, in their colour
	$: myPriv = $privRadius && $privRadius.key === `${$ms.round}-${$ms.turn}` && $ms.pieces?.[clientId] ? $privRadius.n : 0;
	// NebKher's Crack in Reality / Shift Reality: the straight line through his space, this turn, on everyone's board
	$: crack = turnCtx ? crackNow($ms, turnCtx) : null;
	// …and the line NebKher is choosing, dimmer, only on his own screen until he confirms it
	let crackPreview: { hex: string; dir: number } | null = null;
	$: crackShown = crackPreview ? { ...crackPreview, alpha: 0.24 } : crack ? { ...crack, alpha: 0.38 } : null;
	$: crackArea = crackShown ? [{ hex: crackShown.hex, r: 0, color: '#c58cff', alpha: crackShown.alpha, hexes: lineHexes(crackShown.hex, crackShown.dir, (h) => !!$ms.map?.cells?.[h]) }] : [];
	$: areas = [...crackArea, ...auraAreas, ...Object.entries($ms.radii ?? {}).flatMap(([pid, r]) => {
		const hero = $ms.pieces?.[pid];
		return hero && r > 0 && !(pid === clientId && myPriv) ? [{ hex: hero.hex, r, color: colorHex(hero.color ?? '') }] : [];
	}), ...(myPriv ? [{ hex: $ms.pieces[clientId].hex, r: myPriv, color: colorHex($ms.pieces[clientId].color ?? '') }] : [])];
	// single hexes to act on: a spirit swirl round each (BoardCanvas `marks`)
	// Gydion's Create Undead: the empty friendly spawn points he may raise a minion on (CardLayer decides when)
	let gyRaise: string[] = [];
	$: raiseMarks = gyRaise.map((hex) => ({ hex, r: 0, team: myTeam ?? 'orange', color: '' }));
	$: boardMarks = [...battleMarks, ...spawnMarks, ...clearMarks, ...strayMarks, ...raiseMarks, ...pickMarks, ...hintMarks, ...saveMarks];

	// ── minion battle / lane (battle.ts) ──
	// the minions the battle's loser may take off glow red on the board
	// the minion battle splash plays first; the removal step shows once it has slashed away
	let battleDoneId: string | null = $ms.battleNews?.id ?? null; // joining mid-game: no replay
	// NebKher's acts (laugh · steal · swap · doubt · crack): a toast for everyone (4 s; a plain laugh 3 s) and his laugh
	// bursting out of his token (the Effects → Laugh switch); each news id plays once, never on joining mid-game
	let nkSplash: NebkherSplash, nkBurst: LaughBurst, nkSeen: string | null = $ms.nkNews?.id ?? null, nkX = 0, nkY = 0, nkR = 48, nkUlt = false;
	$: nkNews = $ms.nkNews ?? null;
	$: if (nkNews && nkNews.id !== nkSeen) playNk(nkNews);
	// Emmitt turned the next turn round: everyone's toast, each id once, never on joining (Effects → Reverse)
	// Snorri inscribed his runes: everyone's banner, each id once (Effects → Runes)
	let snSplash: SnorriSplash, snSeen: string | null = $ms.snNews?.id ?? null;
	$: snNews = $ms.snNews ?? null;
	$: if (snNews && snNews.id !== snSeen) { snSeen = snNews.id; if (Math.abs(Date.now() - snNews.at) < 10000 && $boardPrefs.snInscribe) snSplash?.play(snNews.order); }
	let emSplash: EmmittSplash, emSeen: string | null = $ms.emNews?.id ?? null;
	$: emNews = $ms.emNews ?? null;
	$: if (emNews && emNews.id !== emSeen) { emSeen = emNews.id; if (Math.abs(Date.now() - emNews.at) < 10000 && $boardPrefs.emToast) emSplash?.play(); }
	// Ignatia / Takahide moments (heropower FxNews): each id once, never on joining, each look behind its own switch
	let igSplash: IgnatiaSplash, eqSwirl: EquilibriumSwirl, chaosFlip: ChaosFlip, tkToast: TakaSwapToast, tkWave: TokenWave, tkWar: ReadyForWar;
	let fxSeen: string | null = $ms.fxNews?.id ?? null;
	$: fxNews = $ms.fxNews ?? null;
	$: if (fxNews && fxNews.id !== fxSeen) playFx(fxNews);
	function playFx(n: NonNullable<typeof fxNews>) {
		fxSeen = n.id;
		if (Math.abs(Date.now() - n.at) > 10000) return;
		const at = () => board?.clientPos(n.by);
		if (n.kind === 'eq') {
			if ($boardPrefs.igEq) igSplash?.play();
			const p = $boardPrefs.igSwirl ? at() : null;
			if (p) eqSwirl?.play(p.x, p.y, p.r * 2);
		} else if (n.kind === 'flip') {
			if ($boardPrefs.igChaos && n.to) chaosFlip?.play(n.to);
		} else if (n.kind === 'war') {
			if ($boardPrefs.tkWar) tkWar?.play();
		} else {
			// a gold swap: the wave off his token for both kinds; the toast only when the new gold is face up (his gold)
			const p = $boardPrefs.tkWave ? at() : null;
			if (p) tkWave?.play(p.x, p.y, p.r * 2);
			const deck = heroCards('takahide');
			if (n.kind === 'swap' && $boardPrefs.tkSwap && n.from != null && n.card != null) tkToast?.play(deck[n.from]?.name ?? '', deck[n.card]?.name ?? '');
		}
	}
	// Imbue Doubt dealt: the hero who must discard gets the toast the moment the cards are revealed (the ring alone was
	// easy to miss; 2026-11-19), once per forced entry, never on joining
	let dbSeen = $ms.forced?.[clientId]?.color ? $ms.forced[clientId].at : 0;
	$: myDoubt = $ms.forced?.[clientId]?.color ? $ms.forced[clientId] : null;
	let dbShow: string | null = null; // the colour waiting for the reveal curtain (or deck) to close
	$: if (myDoubt && myDoubt.at !== dbSeen) { dbSeen = myDoubt.at; if (Math.abs(Date.now() - myDoubt.at) < 10000) dbShow = myDoubt.color!; }
	$: if (!myDoubt) dbShow = null;
	$: if (dbShow && !deckCovered) { const c = dbShow; dbShow = null; setTimeout(() => nkSplash?.play('discard', c[0] + c.slice(1).toLowerCase(), false, 4500)); }
	function playNk(n: NonNullable<typeof nkNews>) {
		nkSeen = n.id;
		if (Math.abs(Date.now() - n.at) > 10000) return;
		// the toast is for the heroes it targets (and NebKher himself); the laugh bursts out of his token for everyone
		if (!n.to || n.to.includes(clientId) || n.by === clientId) nkSplash?.play(n.kind, n.detail ?? '', !!n.ult, n.kind === 'laugh' && !n.ult ? 3000 : 4000);
		const p = $boardPrefs.laugh ? board?.clientPos(n.by) : null;
		if (p) { nkX = p.x; nkY = p.y; nkR = Math.max(34, Math.min(80, p.r * 2)); nkUlt = !!$ms.cards?.[n.by]?.ultimate; setTimeout(() => nkBurst?.play(), 0); }
	}
	// Gydion casting (Prepare / Wish / a spell): a toast for everyone (Effects → Spells); each id once, never on joining
	let spellToast: SpellToast, gySeen: string | null = $ms.gyNews?.id ?? null;
	$: gyNews = $ms.gyNews ?? null;
	$: if (gyNews && gyNews.id !== gySeen) playGy(gyNews);
	let essence: EssenceWisps;
	const ESS: Record<string, string> = { gold: '#ffd25e', red: '#ff5a4e', green: '#4fe07a', blue: '#5b9bff', purple: '#c08cff' };
	function playGy(n: NonNullable<typeof gyNews>) {
		gySeen = n.id;
		if (Math.abs(Date.now() - n.at) > 10000) return;
		// Prepare: a wisp per spell coming back, out of his token and into his grimoire (his screen) / his token (everyone else's)
		if (n.spell === 'prepare' && n.moved?.length && $boardPrefs.essence) {
			const p = board?.clientPos(n.by);
			const book = n.by === clientId ? (document.querySelector('.gyb') as HTMLElement | null)?.getBoundingClientRect() : null;
			if (p) essence?.play({ x: p.x, y: p.y }, book && book.width ? { x: book.left + book.width / 2, y: book.top + book.height / 2 } : { x: p.x, y: p.y }, n.moved.map((id) => ESS[SCHOOL_COLOR[schoolOf(id)] ?? 'gold'] ?? ESS.gold));
		}
		if (!$boardPrefs.spells) return;
		const nm = spellNums($ms, n.by, n.spell);
		const line = [nm.attack != null && `Attack ${nm.attack}`, nm.move != null && `Move ${nm.move}`, nm.range != null && `Range ${nm.range}`, nm.radius != null && `Radius ${nm.radius}`, nm.coins != null && `+${nm.coins} coins`].filter(Boolean).join(' · ');
		spellToast?.play(n.spell, line, n.wish ?? 0, n.moved ?? []);
	}
	$: battleNews = $ms.battleNews ?? null;
	$: battleSplashing = !!battleNews && battleNews.id !== battleDoneId && Date.now() - battleNews.at < 15000;
	$: armBattleFallback(battleSplashing ? battleNews?.id ?? null : null);
	function armBattleFallback(id: string | null) { if (id) setTimeout(() => (battleDoneId = id), 5000); } // if the splash never reports back
	$: battle = battleSplashing ? null : $ms.battle ?? null;
	let bbMin = false; // the battle panel folded to a pill (phones: it covered the minions and the piece toolbar)
	let bbKey = '';
	$: { const k = battle ? `${$ms.round}:${battle.loser}` : ''; if (k !== bbKey) { bbKey = k; bbMin = false; } }
	$: battleMarks = battle ? Object.values($ms.pieces ?? {}).filter((p) => canBattleRemove($ms, p.id)).map((p) => ({ hex: p.hex, r: 0, team: battle?.loser ?? 'orange', color: '' })) : []; // the losing team's own colour
	$: iChooseBattle = !!battle && (iAmHost || (iPlay && myTeam === battle.loser));
	// a minion left outside the battle zone with several ways back: its team (or the host) picks the space
	// the minions the battle would count right now (only those inside the battle zone)
	$: zoneCount = minionCount($ms);
	$: strays = Object.entries($ms.strays ?? {}).filter(([id, opts]) => $ms.pieces?.[id] && opts?.length);
	// its team picks; the host only when nobody of that team is here
	$: myStray = strays.find(([id]) => (iPlay && $ms.pieces[id].team === myTeam) || iAmHost) ?? null;
	$: strayWait = !myStray ? strays[0] ?? null : null;
	// the choices glow in the minion's team colour (its team and the host may pick)
	$: strayMarks = myStray ? myStray[1].map((hex) => ({ hex, r: 0, team: $ms.pieces[myStray[0]].team, color: '' })) : [];
	$: selImmune = !!selPiece && selPiece.role === 'heavy' && heavyImmune($ms, selPiece.id);
	$: canBattleSel = !!selPiece && iChooseBattle && canBattleRemove($ms, selPiece.id);
	function battleTakeSel() {
		if (!selPiece) return;
		const id = selPiece.id;
		const go = () => session.cardAction({ kind: 'battleRemove', pid: clientId, piece: id });
		if (useRing) { askRing(id, 'Remove', `${cap(selPiece.role ?? '')} minion · battle`, 'bad', go); return; }
		board?.release();
		go();
	}
	const battleAutoAll = () => session.cardAction({ kind: 'battleAuto', pid: clientId });
	// host override (edge cases): push the lane by hand — tap once to arm, again to confirm
	let pushArm: Team | null = null;
	let pushArmT: ReturnType<typeof setTimeout> | null = null;
	function manualPush(t: Team) {
		if (pushArm !== t) { pushArm = t; if (pushArmT) clearTimeout(pushArmT); pushArmT = setTimeout(() => (pushArm = null), 3000); return; }
		pushArm = null;
		const patch = pushLane($ms, t);
		session.act(laneNotes($ms, patch).join(' · ') + ' (by hand)', patch);
	}
	const cap = (t: string) => t[0].toUpperCase() + t.slice(1);

	// ── game over ──
	// a team's Life hit 0: the host confirms before the game ends (a mis-click on a token can't end it)
	$: lifeOut = !$ms.wonBy ? ($ms.life.orange <= 0 ? 'orange' : $ms.life.blue <= 0 ? 'blue' : null) as Team | null : null;
	let lifeDismissed = '';
	$: askLifeEnd = iAmHost && !!lifeOut && lifeDismissed !== lifeOut;
	$: if (!lifeOut) lifeDismissed = '';
	function endOnLife() {
		if (!lifeOut) return;
		const win: Team = lifeOut === 'orange' ? 'blue' : 'orange';
		session.act(`🏆 ${teamName(win)} win — ${teamName(lifeOut)} ran out of Life Tokens`, { wonBy: { team: win, reason: `${teamName(lifeOut)} ran out of Life Tokens` } });
	}
	// the victory splash: everyone, as soon as a winner is set (and again from the gold banner)
	let victoryClosed = false;
	$: if (!$ms.wonBy) victoryClosed = false;
	// a game-winning push plays "The throne falls / Final push" first, then the victory screen
	let victoryHold = false;
	let wonSeen: string | null | undefined = undefined;
	$: watchWon($ms.wonBy ? `${$ms.wonBy.team}:${$ms.wonBy.reason}` : null);
	function watchWon(k: string | null) {
		if (k === wonSeen) return;
		wonSeen = k;
		const p = $ms.pushNews;
		const wait = k && p?.won ? 5000 - (Date.now() - p.at) : 0;
		if (wait > 0) { victoryHold = true; setTimeout(() => (victoryHold = false), wait); }
	}

	// gear/star throne hexes, so the board can draw them and heroes/minions spawn there
	$: thrones = [
		{ hex: throneHex($ms.map ?? null, 'orange'), team: 'orange' },
		{ hex: throneHex($ms.map ?? null, 'blue'), team: 'blue' }
	].filter((t): t is { hex: string; team: string } => !!t.hex);

	function move(id: string, hex: string) {
		if (watcher) return;
		const p = $ms.pieces[id];
		if (heavyImmune($ms, id) && !iAmHost) return; // immune heavy: stays put
		const label = p?.hero ? heroById(p.hero)?.name ?? 'a piece' : 'a piece';
		if (p?.kind === 'token') {
			session.act(`moved ${p.token ? tokenName(p.token) : 'a token'} → ${placeName(zoneName($ms.map, hex))}`, { pieces: moveToken($ms.pieces, id, hex) });
			return;
		}
		const moved = movePiece($ms, id, hex);
		// a minion that ends outside the battle zone goes straight back in (rulebook p.18): one way back → there;
		// several → its team or the host picks (strays)
		if (p?.kind === 'minion') {
			const back = returnPatch({ ...$ms, ...moved } as MatchState, id);
			const to = back.pieces?.[id]?.hex;
			const note = to ? ' · back into the battle zone' : back.strays?.[id] ? ` · outside the battle zone: the ${teamName(p.team)} choose where it goes back in` : '';
			session.act(`moved ${aMinion(p.team, p.role)} → ${placeName(zoneName($ms.map, to ?? hex))}${note}`, { ...moved, ...back });
			return;
		}
		session.act(`moved ${label} → ${placeName(zoneName($ms.map, hex))}`, moved);
	}

	// ── minion spawn (temporary manual controls) + piece delete ────────────────
	let spawnTeam: Team | null = null; // which team's spawn menu is open
	const MINION_ROLES: Array<'melee' | 'ranged' | 'heavy'> = ['melee', 'ranged', 'heavy'];
	// pick a role → arm placement; the next hex tap drops the minion there.
	let pendingSpawn: { team: Team; role: 'melee' | 'ranged' | 'heavy' } | null = null;
	function armSpawn(team: Team | null, role: 'melee' | 'ranged' | 'heavy') {
		if (!team) return;
		pendingSpawn = { team, role };
		spawnTeam = null;
	}
	// a token / marker picked off the dash shelf, waiting for its hex
	let pendingToken: ArmToken | null = null;
	function armToken(t: ArmToken) { pendingSpawn = null; pendingRespawn = false; pendingDouble = null; pendingToken = t; selPieceId = null; }
	$: if (pendingSpawn) pendingToken = null;
	// Razzle: a double picked off her shelf (the face it wears), waiting for its space
	let pendingDouble: number | null = null;
	function armDouble(face: number | null) { pendingSpawn = null; pendingRespawn = false; pendingToken = null; pendingDouble = face; selPieceId = null; }
	$: if (pendingDouble != null && (pendingSpawn || pendingToken || pendingRespawn)) pendingDouble = null;
	// a defeated hero coming back: tap a hex (a spawn point) to place yourself
	// (or, at the start of the game, entering it for the first time)
	let pendingRespawn = false;
	$: myDefeat = $ms.defeated?.[clientId];
	$: iCanRespawn = !!myDefeat && canRespawn($ms, clientId);
	$: myEntry = $ms.toSpawn?.[clientId] ?? null;
	$: heroToPlace = myDefeat?.piece ?? myEntry;
	$: if (!heroToPlace) pendingRespawn = false;
	$: placing = !!pendingSpawn || !!pendingToken || pendingRespawn || pendingDouble != null || !!myStray || gyRaise.length > 0;
	function placeMyHero() { cancelPlace(); selPieceId = null; actId = null; pendingRespawn = true; }
	// the free spawn points of your base light up while you place your hero
	$: spawnMarks = pendingRespawn && heroToPlace ? freeSpawns($ms, heroToPlace.team as Team).map((hex) => ({ hex, r: 0, team: heroToPlace?.team ?? 'orange', color: '#fff3a8' })) : [];
	// what's held, drawn by the board as a see-through ghost under the cursor
	$: myMain = $ms.pieces?.[clientId];
	$: placeGhost = pendingDouble != null && myMain
		? { id: '__ghost', hex: '', team: myMain.team, hero: myMain.hero, face: pendingDouble, color: myMain.color ? colorHex(myMain.color) : undefined }
		: pendingRespawn && heroToPlace
		? { id: '__ghost', hex: '', team: heroToPlace.team, hero: heroToPlace.hero, sym: heroLogo(heroToPlace.hero ?? ''),
			label: heroById(heroToPlace.hero ?? '')?.name?.[0]?.toUpperCase() ?? '?', color: heroToPlace.color ? colorHex(heroToPlace.color) : undefined }
		: pendingSpawn
		? { id: '__ghost', hex: '', team: pendingSpawn.team, role: pendingSpawn.role }
		: pendingToken
			? pendingToken.token === 'companion'
				? { id: '__ghost', hex: '', team: pendingToken.team, letter: pendingToken.letter, color: colorHex(pendingToken.color ?? '') }
				: { id: '__ghost', hex: '', team: pendingToken.team, token: pendingToken.token }
			: null;
	// the hex under a held object lights up in your chosen colour
	$: myHoldColor = colorHex($players.find((p) => p.id === clientId)?.color ?? '');
	function cancelPlace() { pendingSpawn = null; pendingToken = null; pendingRespawn = false; pendingDouble = null; }
	// board hex tapped while holding something: drop it right there
	function onBoardHex(hex: string) {
		if (watcher) return;
		if (myStray && !pendingSpawn && !pendingToken && !pendingRespawn && pendingDouble == null) {
			const [id, opts] = myStray;
			if (!opts.includes(hex)) return;
			const m = $ms.pieces[id];
			const rest = { ...($ms.strays ?? {}) };
			delete rest[id];
			session.act(inZone($ms, m.hex) ? `placed ${aMinion(m.team, m.role)} (its spawn point was blocked)` : `put ${aMinion(m.team, m.role)} back into the battle zone`, { ...movePiece($ms, id, hex), strays: rest });
			return;
		}
		if (gyRaise.length && !pendingSpawn && !pendingToken && !pendingRespawn && pendingDouble == null) {
			// Gydion raises a minion on a glowing spawn point (the engine checks it again)
			if (gyRaise.includes(hex)) session.cardAction({ kind: 'power', pid: clientId, op: 'gyRaise', hex });
			return;
		}
		if (pendingDouble != null) {
			// Razzle's double onto the space tapped (the engine refuses a taken space or a face already out)
			session.cardAction({ kind: 'power', pid: clientId, op: 'rzSpawn', hex, face: pendingDouble });
			pendingDouble = null;
			return;
		}
		if (pendingRespawn) {
			// only your base's free spawn points take a hero (a map without them: anywhere)
			const team = heroToPlace?.team as Team | undefined;
			if (team && throneHexesOf(team).length && !freeSpawns($ms, team).includes(hex)) return;
			session.cardAction(myDefeat ? { kind: 'respawn', pid: clientId, hex } : { kind: 'spawn', pid: clientId, hex });
			pendingRespawn = false;
			return;
		}
		if (pendingToken) {
			const t = pendingToken;
			const unique = t.token.startsWith('marker_') || t.token.startsWith('rune_'); // placing again moves it
			if (!unique && tokensLeft($ms.pieces ?? {}, t.owner, t.token) <= 0) { pendingToken = null; return; }
			const id = `tok_${t.owner}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 5)}`;
			const pieces = placeToken($ms.pieces, { id, hex, team: t.team, token: t.token, owner: t.owner, label: t.label, color: t.color });
			const what = t.token === 'companion' ? `deployed ${t.label}` : MINES.has(t.token) ? 'laid a mine' : `placed ${tokenName(t.token)}`;
			const on = pieces[id].attachedTo ? ` on ${heroById($ms.pieces[pieces[id].attachedTo!]?.hero ?? '')?.name ?? 'a hero'}` : ` → ${placeName(zoneName($ms.map, hex))}`;
			session.act(what + on, { pieces });
			pendingToken = null;
			return;
		}
		if (!pendingSpawn) return;
		const { team, role } = pendingSpawn;
		const id = `minion_${team}_${role}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 5)}`;
		session.act(`spawned ${aMinion(team, role)}`, { pieces: { ...$ms.pieces, [id]: { id, hex, team, kind: 'minion' as const, role } } });
		pendingSpawn = null;
	}

	let selPieceId: string | null = null;
	let previewId: string | null = null; // clicking a hero token opens that player's board
	function onSelectPiece(id: string | null) {
		// Swap: the next piece tapped trades places with the first
		if (swapFrom) {
			const a = swapFrom;
			swapFrom = null;
			if (id && id !== a) { doSwap(a, id); queueMicrotask(() => board?.release()); selPieceId = null; return; }
		}
		// Arien's Torrent with several heroes behind: the tap picks one of them
		if (autoPick) {
			const ap = autoPick;
			if (id && ap.ids.includes(id)) { queueMicrotask(() => board?.release()); autoPick = null; ap.run(id); return; }
			autoPick = null;
		}
		const pc = id ? $ms.pieces[id] : null;
		// tapping any piece (heroes included) just picks it up to move it — a
		// player's board opens from the right-hand HUD instead. Minions / tokens
		// also get the delete toolbar (heroes don't).
		if (clearing) {
			// Clear: a tap on a token next to your hero ticks / unticks it (nothing is picked up)
			if (id && clearCands.some((p) => p.id === id)) clearSel = clearSel.includes(id) ? clearSel.filter((x) => x !== id) : [...clearSel, id];
			if (id) queueMicrotask(() => board?.release()); // so the same token can be tapped again
			return;
		}
		if (placing) return;
		selPieceId = pc && !watcher ? id : null;
	}
	$: selPiece = selPieceId ? $ms.pieces[selPieceId] : null;
	// the player a hero piece belongs to (one of Razzle's doubles → Razzle's player)
	$: selHero = selPiece?.kind === 'hero' ? heroPidOf(selPiece) : null;
	$: myBodies = bodiesOf($ms, clientId).length;
	// Move: pick the selected piece up (a click only selects it; a drag still moves it straight away)
	$: selMovable = !!selPiece && !(selImmune && !iAmHost);
	// Move picks it up: the pills step aside until it is put down
	let carryingSel = false;
	// the host's switch: may touch screens drag pieces? (off by default — phone players moved pieces by accident while panning)
	function setTouchDrag(on: boolean) { if (iAmHost) session.act(on ? 'let touch screens drag pieces' : 'locked piece dragging on touch screens (Move, then tap a hex)', { touchDrag: on }); }
	function moveSel() { if (selPiece) { board?.carry(selPiece.id); carryingSel = true; } }
	// ── Swap (any player, any two pieces): the second piece tapped trades places with the first ──
	let swapFrom: string | null = null;
	$: if (swapFrom && (watcher || !$ms.pieces[swapFrom])) swapFrom = null;
	$: selSwappable = selMovable && !watcher && !selPiece?.attachedTo;
	function startSwap() { if (selPiece) swapFrom = selPiece.id; }
	// while picking the second piece the prompt sits on the action ring — pills round the piece covered the very
	// neighbours one swaps with (Twist Fate: an Illusion next to you ↔ the enemy beside it; audit 2026-10-18)
	$: swapAsk = swapFrom && (hud2 || phone2) ? ({ label: 'Swap', sub: 'Pick a piece', kind: 'wait', run: () => {}, cancel: () => (swapFrom = null) } as Order) : null;
	const pieceLabel = (p: Piece | undefined) => !p ? 'a piece' : p.kind === 'hero' ? heroById(p.hero ?? '')?.name ?? 'a hero' : p.kind === 'minion' ? aMinion(p.team as Team, p.role) : p.token ? tokenName(p.token) : 'a token';
	// Emmitt's own time tricks wind his clock back for the rest of the turn
	const emShen = (by: string | null) => (by && $ms.cards?.[by]?.hero === 'emmitt' ? { power: { ...$ms.power, [by]: { ...$ms.power?.[by], shen: turnKey($ms) } } } : {});
	function doSwap(a: string, b: string) {
		const pa = $ms.pieces[a], pb = $ms.pieces[b];
		if (!pa || !pb || watcher || pa.attachedTo || pb.attachedTo) return;
		if (!iAmHost && (heavyImmune($ms, a) || heavyImmune($ms, b))) return;
		let next: Partial<MatchState> = { pieces: { ...$ms.pieces, [a]: { ...pa, hex: pb.hex }, [b]: { ...pb, hex: pa.hex } } };
		// a minion swapped out of the battle zone goes straight back in, like any move (rulebook p.18)
		for (const id of [a, b]) if ($ms.pieces[id].kind === 'minion') next = { ...next, ...returnPatch({ ...$ms, ...next } as MatchState, id) };
		session.act(`swapped ${pieceLabel(pa)} with ${pieceLabel(pb)}`, { ...next, ...emShen(clientId) });
	}
	// ── Emmitt's Back to the Future (Rewind) and Time Warp: while that card acts, he (or the host) picks an enemy hero ──
	let turnCtx: TurnCtx | null = null;
	$: rewindBy = turnCtx ? emActing($ms, turnCtx, RE_REWIND) : null;
	$: warpBy = turnCtx ? emActing($ms, turnCtx, RE_WARP) : null;
	const enemyHeroOf = (by: string | null) => !!by && (clientId === by || iAmHost) && !!selPiece && selPiece.kind === 'hero' && selPiece.team !== teamOf($ms, by);
	$: startHex = selPiece && $ms.turnStart?.key === turnKey($ms) ? $ms.turnStart.pos[selPiece.id] : undefined;
	$: canRewindSel = enemyHeroOf(rewindBy) && !!startHex && startHex !== selPiece?.hex;
	$: canWarpSel = enemyHeroOf(warpBy) && !!turnCtx && !!selHero && turnCtx.order.indexOf(selHero) > turnCtx.at && $ms.power?.[warpBy ?? '']?.warp?.target !== selHero
		&& warpSlots($ms.cards?.[selHero], $ms.turn - 1).length > 0; // they need a resolved card to swap for
	function rewindSel() {
		if (!selPiece || !startHex) return;
		const p = selPiece, to = startHex;
		if (Object.values($ms.pieces).some((q) => q.id !== p.id && q.hex === to && q.kind !== 'token')) return; // someone stands there now
		board?.release();
		session.act(`rewound ${pieceLabel(p)} to where they stood as the turn began (Back to the Future)`, { ...movePiece($ms, p.id, to), ...emShen(rewindBy) });
	}
	function warpSel() {
		if (!selPiece || !selHero) return;
		const id = selHero;
		askRing(selPiece.id, 'Warp', heroById(selPiece.hero ?? '')?.name ?? '', 'go', () => session.cardAction({ kind: 'power', pid: clientId, op: 'emWarp', target: id }));
	}
	// Hanu's Hurry up!: while that card acts, he (or the host) sets another hero's unresolved card to initiative 11
	$: hurryBy = (() => { const a = actorNow($ms); return a && hurrying($ms, a) ? a : null })();
	$: canHurrySel = !!hurryBy && (clientId === hurryBy || iAmHost) && !!selPiece && selPiece.kind === 'hero' && !!turnCtx && !!selHero && selHero !== hurryBy
		&& turnCtx.order.indexOf(selHero) > turnCtx.at && $ms.hurry?.[selHero]?.key !== turnKey($ms);
	function hurrySel() {
		if (!selPiece || !selHero) return;
		const id = selHero;
		askRing(selPiece.id, 'Hurry up', heroById(selPiece.hero ?? '')?.name ?? '', 'go', () => session.cardAction({ kind: 'hurry', pid: clientId, target: id }));
	}
	// ── 1–3★ card automation (autocards.ts — Lab rules until a hero goes live) ──
	$: selBarred = !!selHero && attackBarred($ms, clientId, selHero);
	// the card I'm acting with, when my hero is automated
	$: myActCard = !!turnCtx && turnCtx.revealed && turnCtx.order[turnCtx.at] === clientId && autoOn($ms, clientId) ? cardOf($ms.cards?.[clientId], $ms.cards?.[clientId]?.pending) : undefined;
	$: myHex = $ms.pieces?.[clientId]?.hex;
	// Arien's Dangerous Current / Raging Stream / Violent Torrent: on the unit next to him he attacks, the enemy heroes
	// in the spaces straight behind it — one of them discards (or is defeated)
	$: behind = behindRule(myActCard);
	$: behindCard = myActCard?.name ?? '';
	$: behindLine = behind && selPiece && myHex && selPiece.id !== clientId && selPiece.team !== myTeam && (selPiece.kind === 'hero' || selPiece.kind === 'minion') ? spacesBehind(myHex, selPiece.hex, behind.n) : [];
	$: canBehindSel = !watcher && behindLine.length > 0;
	$: behindHeroes = canBehindSel ? heroesOn($ms, clientId, behindLine) : [];
	// a card asks to pick one of several pieces: they glow, the next tap picks one (anything else lets it go)
	let autoPick: { ids: string[]; run: (pieceId: string) => void; key: string } | null = null;
	$: if (autoPick && autoPick.key !== (myActCard ? `${$ms.round}-${$ms.turn}:${turnCtx?.at}` : '')) autoPick = null;
	$: pickMarks = (autoPick?.ids ?? []).map((id) => ({ hex: $ms.pieces[id]?.hex ?? '', r: 0, team: myTeam ?? 'orange', color: '' })).filter((m) => m.hex);
	const pickKey = () => `${$ms.round}-${$ms.turn}:${turnCtx?.at}`;
	function behindAsk(pieceId: string) {
		const pc = $ms.pieces[pieceId], pid = pc ? heroPidOf(pc) ?? pc.id : null, die = !!behind?.die;
		autoPick = null;
		if (!pc || !pid) return;
		const go = () => session.cardAction({ kind: 'force', pid: clientId, target: pid, die });
		// the question is about the hero behind, not the unit picked: let go of the pick, or the ring drops it
		if (useRing) { selPieceId = null; askRing(pieceId, die ? 'Discard or die' : 'Discard', `${heroOf(pid)} · ${behindCard}`, 'bad', go); }
		else { go(); selPieceId = null; }
	}
	function behindSel() {
		if (!behindHeroes.length) return;
		if (behindHeroes.length === 1) { behindAsk(behindHeroes[0].id); return; }
		board?.release(); selPieceId = null; autoPick = { ids: behindHeroes.map((p) => p.id), run: behindAsk, key: pickKey() };
	}
	// Liquid Leap / Magical Current / Stranger Tide: where he may land · Arcane Whirlpool / Ebb and Flow: the minions he
	// may swap with — lit while his hero is picked (or the swap waits for its second piece)
	$: allSpawns = spawnPoints($ms.map, [...heroSpawns($ms, 'orange'), ...heroSpawns($ms, 'blue')]);
	$: meSel = selHero === clientId || swapFrom === clientId;
	$: leapHexes = myActCard && meSel ? leapSpaces($ms, clientId, myActCard, allSpawns) ?? [] : [];
	$: whirlHexes = myActCard && meSel ? (swapMinions($ms, clientId, myActCard) ?? []).map((id) => $ms.pieces[id].hex) : [];
	$: hintMarks = [...leapHexes, ...whirlHexes].map((hex) => ({ hex, r: 0, team: myTeam ?? 'orange', color: '' }));
	// Spell Break / Slippery Ground / Deluge: while the effect is on, his radius on everyone's board
	$: auraAreas = ($ms.effects ?? []).flatMap((e) => {
		const cs = $ms.cards?.[e.pid], hero = $ms.pieces?.[e.pid];
		if (!cs || !hero || !autoOn($ms, e.pid)) return [];
		const r = auraRadius(cs, heroCards(e.hero)[e.idx]);
		return r ? [{ hex: hero.hex, r, color: colorHex(hero.color ?? ''), alpha: 0.12 }] : [];
	});
	// ── the acting card's own moves on the ring (autocards): who discards, coins to a friend; × = not this time ──
	let autoNo: string[] = []; // offers waved off (mark:card:what), local
	$: actMark = turnCtx ? markOf($ms, turnCtx.at) : '';
	const heroPiece = (pid: string) => $ms.pieces[pid]?.id ?? pid;
	// Shield Bash / Counterattack: an adjacent enemy who played an attack card this turn discards (or is defeated)
	$: dOffer = myActCard ? discardOffer($ms, clientId, myActCard) : null;
	$: dTargets = dOffer ? dOffer.targets.filter((t) => !$ms.forced?.[t]) : [];
	let dSent = ''; // this card's discard was asked for
	$: offerAsk = dOffer && dTargets.length && dSent !== actMark && !autoNo.includes(`${actMark}:d`) ? discardAsk(dOffer.die, dOffer.card, dTargets) : null;
	function discardAsk(die: boolean, card: string, targets: string[]): Order {
		const go = (pid: string) => { dSent = actMark; session.cardAction({ kind: 'force', pid: clientId, target: pid, die }); };
		const label = die ? 'Discard or die' : 'Discard';
		if (targets.length === 1) return { label, sub: `${heroOf(targets[0])} · ${card}`, kind: 'bad', pulse: true, run: () => go(targets[0]), cancel: () => (autoNo = [...autoNo, `${actMark}:d`]) };
		return { label, sub: `Pick a hero · ${card}`, kind: 'bad', pulse: true, run: () => (autoPick = { ids: targets.map(heroPiece), key: pickKey(), run: (pc) => { const pid = heroPidOf($ms.pieces[pc]) ?? pc; askRing(pc, label, `${heroOf(pid)} · ${card}`, 'bad', () => go(pid)); } }), cancel: () => (autoNo = [...autoNo, `${actMark}:d`]) };
	}
	// War Drummer / Master Skald: coins to a friendly hero in range (3 / 4 once a hero has fallen this round)
	$: gOffer = myActCard ? giftOffer($ms, clientId, myActCard) : null;
	$: giftAsk = gOffer && gOffer.targets.length && $ms.auto?.[clientId]?.gift !== actMark && !autoNo.includes(`${actMark}:g`) ? giftOrder(gOffer.amount, gOffer.card, gOffer.targets) : null;
	function giftOrder(n: number, card: string, targets: string[]): Order {
		const go = (pid: string) => session.cardAction({ kind: 'gift', pid: clientId, target: pid });
		const label = `+${n} coin${n === 1 ? '' : 's'}`;
		if (targets.length === 1) return { label, sub: `${heroOf(targets[0])} · ${card}`, kind: 'go', pulse: true, run: () => go(targets[0]), cancel: () => (autoNo = [...autoNo, `${actMark}:g`]) };
		return { label, sub: `Pick a hero · ${card}`, kind: 'go', pulse: true, run: () => (autoPick = { ids: targets.map(heroPiece), key: pickKey(), run: (pc) => { const pid = heroPidOf($ms.pieces[pc]) ?? pc; askRing(pc, label, `${heroOf(pid)} · ${card}`, 'go', () => go(pid)); } }), cancel: () => (autoNo = [...autoNo, `${actMark}:g`]) };
	}
	// Brogan's Shield / Bolster / Fortify: a friendly minion fell in his radius — discard to keep it (× lets it fall)
	$: saving = $ms.saving ?? null;
	$: saveMarks = saving && $ms.pieces[saving.piece.id] ? [{ hex: saving.piece.hex, r: 0, team: (saving.piece.team as Team) ?? 'orange', color: '' }] : [];
	$: saveAsk = saving && saving.saver === clientId ? saveOrder(saving) : null;
	function saveOrder(sv: NonNullable<MatchState['saving']>): Order | null {
		const cs = $ms.cards?.[clientId];
		const opts = cs ? saveCards(cs, sv.kind) : [];
		if (!opts.length) return null;
		const nm = (i: number) => heroCards(cs!.hero)[i]?.name ?? 'card';
		const pay = (i?: number) => session.cardAction({ kind: 'save', pid: clientId, idx: i });
		return { label: 'Save', sub: `Discard ${nm(opts[0])}`, kind: 'go', pulse: true, run: () => pay(opts[0]), cancel: () => pay(),
			...(opts[1] != null ? { alt: { label: nm(opts[1]), run: () => pay(opts[1]) } } : {}) };
	}
	$: autoAsk = saveAsk ?? offerAsk ?? giftAsk;
	// Temporal Punch / Slam / Judgment: the defender uses Initiative instead of Defense
	$: temporalIn = !!incoming && RE_TEMPORAL.test(heroCards($ms.cards?.[incoming.by]?.hero ?? '')[$ms.cards?.[incoming.by]?.pending ?? -1]?.description ?? '');
	// ── a board action waiting for its yes: the action ring (2.0 HUD, 2.0 phone) asks, with Cancel beside it ──
	$: useRing = hud2 || phone2;
	let ringAsk: Order | null = null;
	let ringFor: string | null = null;
	function askRing(id: string, label: string, sub: string, kind: 'go' | 'bad', run: () => void) {
		actId = id; ringFor = id; board?.release();
		ringAsk = { label, sub, kind, pulse: true, run: () => { run(); ringDone(); }, cancel: ringDone };
	}
	function ringDone() { ringAsk = null; ringFor = null; actId = null; selPieceId = null; }
	// picking another piece, or the piece leaving the board, drops the question
	$: if (ringAsk && ((selPieceId && selPieceId !== ringFor) || (ringFor && !$ms.pieces[ringFor]))) { ringAsk = null; ringFor = null; }
	// the piece a Defeat/Remove dialog is about — remembered before the board puts it down
	let actId: string | null = null;
	$: actPiece = actId ? $ms.pieces[actId] ?? null : null;
	$: actLabel = labelOf(actPiece);
	// Defeat: whoever presses it defeated the unit and collects the reward (match.ts rules)
	$: iPlay = !!$ms.cards?.[clientId];
	$: canDefeatSel = !!selPiece && iPlay && !!myTeam && (selPiece.kind === 'minion' || selPiece.kind === 'hero') && selPiece.team !== myTeam;
	// a small confirm takes the toolbar's place, right above the piece: attack a hero / remove a minion
	let confirmKind: 'attack' | 'defeat' | 'remove' | 'selfremove' | null = null;
	$: if (confirmKind && !actPiece) confirmKind = null;
	$: attackSum = (confirmKind === 'attack' || confirmKind === 'defeat') && actPiece ? heroDefeatSummary($ms, clientId, heroPidOf(actPiece) ?? actPiece.id) : null;
	function defeatSel() {
		if (!selPiece) return;
		const p = selPiece;
		board?.release();
		if (p.kind !== 'minion') return;
		const go = () => session.cardAction({ kind: 'defeatMinion', pid: clientId, piece: p.id });
		if (useRing) askRing(p.id, 'Defeat', `${cap(p.role ?? '')} minion · +${minionCoins(p.role)}`, 'bad', go);
		else { go(); selPieceId = null; }
	}
	// a hero can be attacked (they may defend) or simply defeated (a discard-or-die effect,
	// anything that isn't an attack) — same rewards and splash either way
	function attackSel(kind: 'attack' | 'defeat' = 'attack') {
		if (!selPiece || !selHero) return;
		if (useRing) {
			const id = selHero, body = selPiece.id, sum = heroDefeatSummary($ms, clientId, id);
			const guard = $ms.cards?.[id]?.hero === 'gydion' ? guardNow($ms, id, $ms.round) : [];
			const gtxt = guard.length === 2 ? 'Immune to attacks' : guard[0] === 'shield' ? 'Immune: basic attacks' : guard[0] === 'invulnerability' ? 'Immune: non-basic' : '';
			askRing(body, kind === 'attack' ? 'Attack' : 'Defeat', gtxt && kind === 'attack' ? `${heroOf(id)} · ${gtxt}` : `${heroOf(id)} · +${sum.coins}`, kind === 'attack' ? 'go' : 'bad',
				() => session.cardAction(kind === 'attack' ? { kind: 'attack', pid: clientId, target: id, body } : { kind: 'defeatHero', pid: clientId, target: id }));
			return;
		}
		actId = selPiece.id; confirmKind = kind;
		board?.release();
	}
	function doDefeatHero() {
		if (actPiece) session.cardAction({ kind: 'defeatHero', pid: clientId, target: heroPidOf(actPiece) ?? actPiece.id });
		closeConfirm();
	}
	function doAttack() {
		if (actPiece) session.cardAction({ kind: 'attack', pid: clientId, target: heroPidOf(actPiece) ?? actPiece.id, body: actPiece.id });
		closeConfirm();
	}
	function closeConfirm() { confirmKind = null; actId = null; selPieceId = null; }
	// your OWN hero: take it off the board (a card effect), say who defeated you (they get the
	// reward, their teammates the assists), or Clear instead of an attack (choose which of the
	// tokens next to you leave — yours, a friend's or the enemy's; rulebook p.13)
	$: ownHeroSel = !!selPiece && selPiece.kind === 'hero' && heroPidOf(selPiece) === clientId;
	$: ownCs = $ms.cards?.[clientId];
	$: ownCardIdx = ownCs ? (ownCs.turns?.[$ms.turn - 1] ?? ownCs.pending) : null;
	$: ownAttack = !!ownCs && ownCardIdx != null && ownCardIdx >= 0 && (heroCards(ownCs.hero)[ownCardIdx]?.primaryAction === 'ATTACK' || (ownCs.hero === 'gydion' && !!turnCtx && castsAttack($ms, clientId, turnCtx)));
	$: clearCount = ownHeroSel && ownAttack ? clearable($ms, clientId).length : 0;
	// Clear mode: the tokens next to you glow; tap the ones to remove, then confirm
	let clearing = false;
	let clearSel: string[] = [];
	$: clearCands = clearing ? clearable($ms, clientId) : [];
	$: clearPick = clearSel.filter((id) => clearCands.some((p) => p.id === id)); // still there and still adjacent
	$: clearMarks = clearCands.map((p) => ({ hex: p.hex, r: 0, team: viewTeam, picked: clearPick.includes(p.id), color: '' }));
	$: if (clearing && !ownAttack) cancelClear(); // the turn moved on
	function startClear() { board?.release(); selPieceId = null; actId = null; cancelPlace(); clearSel = []; clearing = true; }
	function cancelClear() { clearing = false; clearSel = []; }
	function clearAll() { clearSel = clearCands.map((p) => p.id); }
	let pickKiller = false;
	$: killers = pickKiller ? Object.keys($ms.cards ?? {}).filter((id) => id !== clientId && teamOf($ms, id) && teamOf($ms, id) !== teamOf($ms, clientId)) : [];
	function selfRemoveAsk() {
		if (!selPiece) return;
		if (useRing) { askRing(selPiece.id, 'Remove', 'Your hero', 'bad', () => session.cardAction({ kind: 'removeHero', pid: clientId })); return; }
		actId = selPiece.id; confirmKind = 'selfremove'; board?.release();
	}
	// Razzle: make a double her main piece (they trade places and faces; her own call, or the host's)
	$: canMainSel = !!selPiece && isDouble(selPiece) && (ownHeroSel || iAmHost);
	function makeMain() { if (!selPiece) return; const id = selPiece.id; board?.release(); session.cardAction({ kind: 'power', pid: clientId, op: 'rzMain', id }); selPieceId = heroPidOf(selPiece); }
	// Razzle: one body off the board (a double; her own piece hands its place to a double)
	function bodyRemoveAsk() {
		if (!selPiece) return;
		const id = selPiece.id, own = heroPidOf(selPiece) === clientId;
		const go = () => session.cardAction({ kind: 'power', pid: clientId, op: 'rzRemove', id });
		if (useRing) { askRing(id, 'Remove', own ? 'This one of you' : 'Double', 'bad', go); return; }
		board?.release(); selPieceId = null; go();
	}
	function doSelfRemove() { session.cardAction({ kind: 'removeHero', pid: clientId }); closeConfirm(); }
	function selfDefeatAsk() { board?.release(); pickKiller = true; }
	function selfDefeat(killer: string) { session.cardAction({ kind: 'defeatHero', pid: killer, target: clientId }); pickKiller = false; selPieceId = null; }
	function doClear() { if (clearPick.length) session.cardAction({ kind: 'clearAround', pid: clientId, ids: clearPick }); cancelClear(); }
	// attacks in flight (match.ts): the defender answers, the attacker waits
	$: attacks = $ms.attacks ?? {};
	// you're under attack until it's answered (Defeated, or Defended once you've discarded — the action button)
	$: incoming = attacks[clientId] ?? null;
	// Razzle: what her Crowd Control would add — her own reminder, on her notice only (silver in hand)
	$: myCrowd = incoming && crowdOn($ms, clientId) ? crowdBonus($ms, clientId, incoming.body ?? clientId) : null;
	// Razzle's shell game: one of her bodies attacked → her tokens on the board swap places in pairs and end where they
	// were (BoardCanvas.shuffle); once per attack, for everyone, never for an attack already open when we joined
	let rzSeen = new Set(Object.entries($ms.attacks ?? {}).map(([t, a]) => `${t}:${a.at}`));
	$: for (const [t, a] of Object.entries(attacks)) {
		const k = `${t}:${a.at}`;
		if (rzSeen.has(k)) continue;
		rzSeen.add(k);
		if ($ms.cards?.[t]?.hero !== 'razzle' || !$boardPrefs.rzShuffle || Date.now() - (a.at ?? 0) > 10000) continue;
		const ids = bodiesOf($ms, t).map((b) => b.id);
		const dur = ids.length > 1 ? board?.shuffle(ids) ?? 0 : 0;
		if (dur) rzShufUntil = Date.now() + dur;
	}
	// Razzle's comic bursts: the engine writes `comicNews` once per real moment (heropower comicNewsOf — her own move,
	// or what is done to her); every screen plays it once, never one older than 10 s or already there when we joined.
	// Her 'attacked' waits for the shuffle to finish, so it bursts over the body hit once it is back on its space.
	let tickets: CrowdTicket, applause: ApplauseSign, comic: ComicBurst, comicSeen: string | null = $ms.comicNews?.id ?? null, rzShufUntil = 0;
	$: comicNews = $ms.comicNews ?? null;
	$: if (comicNews && comicNews.id !== comicSeen) { comicSeen = comicNews.id; playComic(comicNews); }
	// a poof: the cloud comes FIRST — a new double stays hidden, a leaving one stays drawn, until the cloud covers it
	let poofHide: string[] = [], poofLinger: Piece[] = [];
	// her moments play ONE AFTER ANOTHER, never on top of each other: shuffle → attacked → tickets → applause / OOF!.
	// rzSlot books the next free stretch (not before `earliest`) and says how long to wait; a backlog > 6 s is dropped
	let rzBusyUntil = 0, ticketWait: string[] = [];
	function rzSlot(dur: number, earliest = 0): number {
		const now = Date.now(), start = Math.max(now, rzBusyUntil, earliest);
		if (start - now > 6000) return -1;
		rzBusyUntil = start + dur + 150; // a breath between them: one pops away before the next pops in
		return start - now;
	}
	function playTickets(n: NonNullable<typeof comicNews>) {
		const ids = n.ids ?? [], STAGGER = 160;
		// the shields stay grey until their ticket lands (set a microtask on: we're inside the reactive pass)
		queueMicrotask(() => (ticketWait = [...ticketWait, ...ids]));
		const lands = (id: string) => (ticketWait = ticketWait.filter((x) => x !== id));
		setTimeout(() => {
			const wait = rzSlot((ids.length - 1) * STAGGER + (tickets?.TICKET_MS ?? 1300));
			if (wait < 0) { ids.forEach(lands); return; }
			setTimeout(() => {
				const at = ids.map((id) => ({ id, p: board?.clientPos(id) }))
				// her doubles left the board meanwhile (she fell): no tickets, and the next moment needn't wait for them
				if (!tickets || !at.some((x) => x.p)) { ids.forEach(lands); rzBusyUntil = Date.now(); return; }
				at.forEach(({ id, p }, i) => { if (!p) { lands(id); return; } setTimeout(() => lands(id), tickets!.play(p.x, p.y, p.r * 2, i * STAGGER)); });
			}, wait);
			setTimeout(() => ids.forEach(lands), wait + ids.length * STAGGER + 2000); // whatever happens, they light
		}, 0);
	}
	function playComic(n: NonNullable<typeof comicNews>) {
		const poof = n.moment === 'poofIn' || n.moment === 'poofOut';
		const on = poof ? $boardPrefs.rzPoof : n.moment === 'applause' ? $boardPrefs.rzApplause : n.moment === 'tickets' ? $boardPrefs.rzTickets : $boardPrefs.rzComic;
		if (!on || Date.now() - n.at > 10000) return;
		if (n.moment === 'tickets') { playTickets(n); return; }
		if (poof) {
			const cover = (comic?.coverAt ?? 110) + 30;
			// (a microtask later: set from inside this reactive pass, the earlier `boardPieces` block wouldn't re-run —
			// still before the browser paints, so the new double never flashes)
			queueMicrotask(() => {
				if (n.came?.length) { poofHide = [...poofHide, ...n.came]; setTimeout(() => (poofHide = poofHide.filter((id) => !n.came!.includes(id))), cover); }
				if (n.gone?.length) { const g = n.gone as unknown as Piece[]; poofLinger = [...poofLinger, ...g]; setTimeout(() => (poofLinger = poofLinger.filter((q) => !g.includes(q))), cover); }
			});
			setTimeout(() => { for (const h of n.hexes ?? [n.hex]) { const p = board?.hexClient(h); if (p) comic?.play(n.moment as 'poofIn' | 'poofOut', p.x, p.y, p.r * 2); } }, 0);
			return;
		}
		// a tick later, so this turn's shuffle (its own reactive block) has started and set rzShufUntil
		setTimeout(() => {
			const dur = n.moment === 'applause' ? (applause?.SIGN_MS ?? 2000) : COMIC_TIMING[n.moment as Exclude<typeof n.moment, 'applause' | 'tickets'>].ms;
			const wait = rzSlot(dur, n.moment === 'attacked' ? rzShufUntil : 0);
			if (wait < 0) return;
			setTimeout(() => {
				const p = board?.hexClient(n.hex);
				if (!p) return;
				if (n.moment === 'applause') applause?.play(p.x, p.y, p.r * 2);
				else comic?.play(n.moment as Exclude<typeof n.moment, 'applause' | 'tickets'>, p.x, p.y, p.r * 2);
			}, wait);
		}, 0);
	}
	// forced discards: the demand on you, and the one you made
	$: forcedMe = $ms.forced?.[clientId] ?? null;
	// the notice says its piece for 5 s, fades (`akout`), then leaves the page — its burst and glow kept animating
	// while invisible otherwise (the choice stays on the action button)
	$: noticeKey = incoming ? `a${incoming.by}${incoming.at}` : forcedMe ? `f${forcedMe.by}${forcedMe.at}` : '';
	let noticeGone = '';
	let noticeT: ReturnType<typeof setTimeout> | null = null;
	let noticeFor = '';
	$: if (noticeKey !== noticeFor) { noticeFor = noticeKey; if (noticeT) clearTimeout(noticeT); const k = noticeKey; noticeT = k ? setTimeout(() => (noticeGone = k), 5800) : null; }
	$: noticeOn = !!noticeKey && noticeGone !== noticeKey;
	let forceMenu = false; // the Forced discard pill opens its two options
	$: if (!selPieceId) forceMenu = false;
	function forceSel(die: boolean) {
		if (!selPiece || !selHero) return;
		const id = selHero;
		forceMenu = false;
		const go = () => session.cardAction({ kind: 'force', pid: clientId, target: id, die });
		if (useRing) { const sum = heroDefeatSummary($ms, clientId, id); askRing(selPiece.id, die ? 'Discard or die' : 'Discard', `${heroOf(id)}${die ? ` · +${sum.coins}` : ''}`, die ? 'bad' : 'go', go); return; }
		board?.release(); selPieceId = null; go();
	}
	// while an attack is on: the minion modifiers on the defence, as shields over the board (everyone sees them)
	$: defBadges = Object.keys(attacks).flatMap((t) => {
		const r = minionDefense($ms, t);
		if (!$ms.pieces?.[t]) return [];
		const body = attacks[t]?.body && $ms.pieces?.[attacks[t].body!] ? attacks[t].body! : t;
		// Razzle: each other one of her in Crowd Control's radius shows its +2 — grey (only if she plays the silver)
		// until the silver is discarded as this defence, then lit and counted in the total
		const crowd = crowdField($ms, t, body);
		// a double whose Crowd Control ticket is still in the air stays grey (and out of the total) until it lands
		const lit = (id: string) => crowd.played && !ticketWait.includes(id);
		// the shield's sum (option A, 2026-11-03): minions + powers + Defence items, then the defence card once it's down
		const crowdN = 2 * crowd.ids.filter(lit).length;
		const f = attackFigures($ms.cards?.[attacks[t].by], $ms.cards?.[t], [{ label: 'Minions', value: r.total }, { label: 'Crowd Control', value: crowdN }], attacks[t].discarded ? attacks[t].card : null, spellOfAtk(attacks[t].by, turnCtx));
		const d = f.def, sg = (n: number) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : '±0');
		const tone = (d.total != null ? (f.atk ? (d.total >= f.atk.total ? 'up' : 'down') : 'even') : d.bonus > 0 ? 'up' : d.bonus < 0 ? 'down' : 'even') as 'up' | 'down' | 'even';
		return [
			...r.mods.map((m) => ({ id: m.id, text: m.d > 0 ? '+1' : '−1', tone: (m.d > 0 ? 'up' : 'down') as 'up' | 'down' | 'even' | 'ghost' })),
			...crowd.ids.map((id) => ({ id, text: '+2', tone: (lit(id) ? 'up' : 'ghost') as 'up' | 'ghost' })),
			{ id: body, text: d.total != null ? String(d.total) : sg(d.bonus), tone, total: true, pip: d.pip,
				calc: { title: 'Defence', tone: 'def' as const, lines: d.lines, total: d.total != null ? String(d.total) : sg(d.bonus),
					note: d.total != null ? (f.atk ? (d.total >= f.atk.total ? `Holds against ${f.atk.total}` : `Breaks against ${f.atk.total}`) : '') : 'The defence card is still to come' } }
		];
	});
	// Gydion's cards attack through the spell they cast: its value replaces the card's
	const spellOfAtk = (by: string, ctx: TurnCtx | null) => ($ms.cards?.[by]?.hero !== 'gydion' ? null : ctx ? attackSpell($ms, by, ctx) ?? false : false);
	// the attacker's raised sword: the attack value with Attack items added in (hover / tap = the sum)
	$: swords = Object.entries(attacks).flatMap(([t, a]) => {
		const f = attackFigures($ms.cards?.[a.by], $ms.cards?.[t], [], null, spellOfAtk(a.by, turnCtx));
		return f.atk && $ms.pieces?.[a.by] ? [{ id: a.by, total: f.atk.total, pip: f.atk.pip, calc: { title: 'Attack', tone: 'atk' as const, lines: f.atk.lines, total: String(f.atk.total) } }] : [];
	});
	$: myDefMods = incoming ? minionDefense($ms, clientId).total : 0;
	const heroIdOf = (pid: string) => $ms.pieces?.[pid]?.hero ?? $ms.cards?.[pid]?.hero ?? '';
	const TEAM_HEX: Record<string, string> = { orange: '#ef7d22', blue: '#2f7fe6' };
	$: outgoing = Object.entries(attacks).filter(([, a]) => a.by === clientId);
	$: hostWatch = iAmHost ? Object.entries(attacks).filter(([t, a]) => a.by !== clientId && t !== clientId && !$players.some((p) => p.id === t)) : [];
	const answer = (target: string, result: 'defend' | 'defended' | 'defeated' | 'cancel') => session.cardAction({ kind: 'attackResolve', pid: clientId, target, result });
	const heroOf = (pid: string) => heroById($ms.pieces?.[pid]?.hero ?? $ms.cards?.[pid]?.hero ?? '')?.name ?? 'A hero';
	const whoOf = (pid: string) => `${heroOf(pid)} (${playerName(pid)})`;
	const throneHexesOf = (t: Team) => freeSpawns({ ...$ms, pieces: {} }, t);
	const playerName = (id: string) => $players.find((p) => p.id === id)?.name ?? 'A player';

	// Remove menu: the reasons the cards give for taking a token out of play (tokens.ts)
	let removing = false;
	let pickHeroFor: RemovalOption | null = null; // a mine going off: which enemy hero set it off
	// Gydion's Disintegrate (cast this card): a token of anyone's may go too
	$: gyDisint = !!turnCtx && $ms.cards?.[clientId]?.hero === 'gydion' && gyCastNow($ms, clientId, turnCtx) === 'disintegrate';
	$: canRemoveSel = !!selPiece && (canRemove(selPiece, clientId, iAmHost) || (gyDisint && selPiece.kind === 'token'));
	$: removeOpts = actPiece ? removalOptions(actPiece) : [];
	$: enemyHeroes = actPiece ? Object.values($ms.pieces ?? {}).filter((p) => p.kind === 'hero' && !isDouble(p) && p.team !== actPiece?.team) : [];
	function openRemove() {
		actId = selPiece?.id ?? null; board?.release(); pickHeroFor = null;
		// a minion just needs a quick yes; tokens get the menu of reasons (one plain reason → just the yes)
		const p = actId ? $ms.pieces[actId] : null;
		if (!p) return;
		if (useRing) {
			const opts = removalOptions(p);
			if (p.kind === 'minion') { const id = p.id; askRing(id, 'Remove', `${cap(p.role ?? '')} minion`, 'bad', () => session.cardAction({ kind: 'removeMinion', pid: clientId, piece: id })); return; }
			if (opts.length === 1 && !opts[0].needsHero) { const o = opts[0], id = p.id; askRing(id, 'Remove', labelOf(p), 'bad', () => { const pc = $ms.pieces[id]; if (pc) session.act(removalLog(pc, o.id), { pieces: applyRemoval($ms.pieces, id, o.id) }); }); return; }
		}
		if (p.kind === 'minion') confirmKind = 'remove'; else removing = true;
	}
	function doRemoveMinion() {
		if (actPiece) session.cardAction({ kind: 'removeMinion', pid: clientId, piece: actPiece.id });
		closeConfirm();
	}
	function doRemove(opt: RemovalOption, heroPieceId?: string) {
		const selPiece = actPiece;
		if (!selPiece) return;
		if (opt.needsHero && !heroPieceId) { pickHeroFor = opt; return; }
		if (selPiece.kind === 'minion') session.cardAction({ kind: 'removeMinion', pid: clientId, piece: selPiece.id });
		else {
			const heroName = heroPieceId ? heroById($ms.pieces[heroPieceId]?.hero ?? '')?.name : undefined;
			session.act(removalLog(selPiece, opt.id, heroName), { pieces: applyRemoval($ms.pieces, selPiece.id, opt.id) });
		}
		removing = false; pickHeroFor = null; actId = null; selPieceId = null;
		board?.release();
	}
	// Min's mines: flip to reveal Blast / Dud (or back face down)
	function flipMine() {
		if (!selPiece) return;
		const up = !!selPiece.faceDown;
		session.act(up ? `flipped a mine — ${selPiece.token === 'token_blast' ? 'Blast!' : 'Dud'}` : 'turned a mine face down', { pieces: { ...$ms.pieces, [selPiece.id]: { ...selPiece, faceDown: !up } } });
		// the action is done: put the mine down, so the next click can't carry it somewhere else
		board?.release(); selPieceId = null;
	}
	// only Min (the mine's owner) and the host may flip a mine
	$: canFlip = !!selPiece?.token && MINES.has(selPiece.token) && (selPiece.owner === clientId || iAmHost);
	// desktop: the toolbar floats just above the selected piece (not across the board at the top)
	let tipPos: { x: number; y: number; cy?: number; r?: number } | null = null;
	let tipRaf = 0;
	function trackTip() {
		if (typeof window === 'undefined') return;
		cancelAnimationFrame(tipRaf);
		if (!tipId || (mobile && !land)) { tipPos = null; return; }
		const loop = () => {
			const p = tipId ? board?.clientPos(tipId) : null;
			// only touch the toolbar when the piece actually moved (not 60 re-renders a second)
			const x = p ? Math.round(p.x) : null, y = p ? Math.round(p.y - p.r - 8) : null;
			if (x == null || y == null) { if (tipPos) tipPos = null; }
			else if (!tipPos || tipPos.x !== x || tipPos.y !== y) tipPos = { x, y, cy: Math.round(p!.y), r: p!.r };
			if (tipId) tipRaf = requestAnimationFrame(loop);
		};
		loop();
	}
	$: tipId = actId && confirmKind ? actId : selPieceId;
	$: tipId, mobile, hud2, land, trackTip();
	onDestroy(() => { if (typeof window !== 'undefined') cancelAnimationFrame(tipRaf); });
	// hero / minion names read in their team colour (a lighter tint so they stay legible)
	const teamText = (p: { kind?: string; role?: string; team: string } | null | undefined) =>
		p && (p.kind === 'hero' || p.role) ? (p.team === 'blue' ? '#6aa8ff' : p.team === 'orange' ? '#ff9a4a' : undefined) : undefined;
	const labelOf = (p: typeof selPiece) => !p ? '' : p.kind === 'hero' ? `${heroById(p.hero ?? '')?.name ?? 'Hero'} (${playerName(heroPidOf(p) ?? p.id)})`
		: p.role ? `${p.role} minion`
		: p.token === 'companion' ? (p.label ?? 'companion')
		: p.token && MINES.has(p.token) ? (p.faceDown ? 'mine (face down)' : tokenName(p.token))
		: p.token ? tokenName(p.token) : 'token';
	$: selLabel = labelOf(selPiece);
	// the ONLY way the round / turn moves: the real card-flow advance (host-routed:
	// locks played cards into their slots, refreshes hands after turn 4). No manual
	// stepping back or forth — that was for testing and desyncs a real game.
	function advanceTurn() { session.cardAction({ kind: 'advance', pid: clientId }); }
	let tieFlip = false;
	function flipTie() {
		if (!iAmHost) return;
		const next: Team = $ms.tieBreaker === 'orange' ? 'blue' : 'orange';
		session.act(`Tie-breaker → ${teamName(next)}`, { tieBreaker: next });
	}

	const connLabel = (s: ConnStatus) =>
		s === 'connected' ? 'Connected' : s === 'reconnecting' ? 'Reconnecting…' : s === 'closed' ? 'Disconnected' : 'Connecting…';

	let confirmLeave = false;
	// once the game is over there is nothing to come back to: Leave just leaves
	function askLeave() { if ($ms.wonBy) onLeave(); else confirmLeave = true; }
	// the host ends the game for everyone (the room closes; everyone drops to the menu)
	function endGame() { if (!iAmHost) return; session.update({ closed: true }); onLeave(); }

	// ── phone layout (≤760px wide): top bar + ☰ menu instead of the left HUD ──
	// the game area = .gamewrap (the window minus a sideways iPhone's notch insets); the window's size until it's measured
	let winW = 1440, winH = 900, wrapW = 0, wrapH = 0;
	$: gvw = wrapW || winW;
	$: gvh = wrapH || winH;
	// a SHORT, wide window = a phone turned sideways: the phone layout in its landscape form (`land`) instead of the
	// desktop HUD shrunk to fit 900 design px into ~390
	$: land = gvw > gvh && gvh <= 520;
	$: mobile = gvw <= 760 || land;
	// desktop/tablet: one UI scale for HUD, panels, dash and overlays (layout.ts)
	$: lay = uiLayout(gvw, gvh);
	let menuOpen = false, lwOpen = false;
	// the waves/life sheet follows a downward drag and closes past a threshold
	let sheetY: number | null = null, sheetDy = 0, sheetDragged = false;
	const sheetDown = (e: PointerEvent) => { sheetY = e.clientY; sheetDy = 0; sheetDragged = false; };
	const sheetMove = (e: PointerEvent) => {
		if (sheetY == null) return;
		sheetDy = Math.max(0, e.clientY - sheetY);
		if (sheetDy > 8 && !sheetDragged) { sheetDragged = true; (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId); }
	};
	const sheetUp = () => {
		if (sheetY == null) return;
		if (sheetDy > 70) lwOpen = false;
		sheetY = null; sheetDy = 0;
	};
	// a drag shouldn't also flip the token it started on
	const sheetClick = (e: MouseEvent) => { if (sheetDragged) { e.stopPropagation(); e.preventDefault(); sheetDragged = false; } };
	$: myCoins = $ms.cards?.[clientId]?.coins ?? null;
	// top-bar ULT: locked until level 8, then opens your ultimate
	$: myCs = $ms.cards?.[clientId];
	$: myUltIdx = myCs ? ultimateIndex(myCs.hero) : -1;
	// level 7 with all three Tier III and the coins: the top-bar button unlocks it
	$: ultReady = !!myCs && myUltIdx >= 0 && allowedMoves(myCs, myUltIdx).includes('hand');
	function coins(d: number) { if (watcher) return; session.cardAction({ kind: 'coins', pid: clientId, delta: d }); }
	const FX_SHORT: Record<string, string> = { 'This turn': 'Turn', 'Next turn': 'Next', 'This round': 'Round' };
	// "Active abilities" (☰ menu on phones, left HUD on desktop): one fixed row per hero (so the log never shifts),
	// five card-colour pips — the colour of a card with a live effect lights up
	const FX_COLORS: Array<[string, string]> = [['GOLD', '#e8b64a'], ['SILVER', '#c6d0db'], ['RED', '#e0524a'], ['BLUE', '#3f7fe0'], ['GREEN', '#41ae59']];
	const DUR_RANK: Record<string, number> = { turn: 0, next: 1, round: 2 };
	$: abilityRows = $players
		.filter((p) => p.seat >= 0 && p.seat < $ms.seats && $ms.cards?.[p.id])
		.sort((a, b) => a.seat - b.seat)
		.map((p) => {
			const hero = $ms.cards![p.id].hero;
			const fx = activeFx.filter((e) => e.pid === p.id);
			const lit = new Set(fx.map((e) => heroCards(e.hero)[e.idx]?.color));
			const longest = fx.slice().sort((a, b) => DUR_RANK[b.dur] - DUR_RANK[a.dur])[0];
			// all of this player's live cards, longest-lasting first — the zoom view pages through them
			const all = fx.slice().sort((a, b) => DUR_RANK[b.dur] - DUR_RANK[a.dur]).map((e) => ({ hid: e.hero, idx: e.idx, pid: e.pid }));
			return { id: p.id, hero, name: heroById(hero)?.name ?? '', team: teamForSeat(p.seat, $ms.seats), lit, fx: longest, all };
		});

	// ── saved views: 3 slots of rotation + zoom + pan, kept in this browser ─────
	// (they carry over to new games, so a player's preferred angle is one tap away)
	type SavedView = { spin: number; scale: number; panX: number; panY: number };
	const VIEWS_KEY = 'goa2-views-v1';
	let views: (SavedView | null)[] = [null, null, null];
	try { const v = JSON.parse(localStorage.getItem(VIEWS_KEY) ?? 'null'); if (Array.isArray(v)) views = [0, 1, 2].map((i) => v[i] ?? null); } catch {}
	function saveView(i: number) {
		if (!board) return;
		views = views.map((v, k) => (k === i ? board.getView() : v));
		try { localStorage.setItem(VIEWS_KEY, JSON.stringify(views)); } catch {}
	}
	function goView(i: number) { const v = views[i]; if (v && board) board.setView(v); }
	const viewLabel = (v: SavedView) => `${Math.round(v.spin)}° · ${v.scale.toFixed(1)}×`;
	$: log = $ms.log ?? [];
	const hhmm = (t: number) => new Date(t).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

	// keep the activity log pinned to the most recent entry
	let logEl: HTMLDivElement | undefined;
	let lastLogLen = -1, lastOpen = false;
	afterUpdate(() => {
		if (logEl && (log.length !== lastLogLen || logOpen !== lastOpen)) {
			logEl.scrollTop = logEl.scrollHeight;
			lastLogLen = log.length; lastOpen = logOpen;
		}
	});
</script>

<!-- battle zone + host push override (desktop HUD and the phone waves sheet) -->
<!-- the wave token (the same drawing as the top bars'): half Atlantean copper, half Titan ice, the wave across it -->
{#snippet waveTok()}
	<svg viewBox="0 0 24 24" aria-hidden="true">
		<defs><linearGradient id="gv-wt-split" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f08a34" /><stop offset="0.5" stop-color="#d0681a" /><stop offset="0.5" stop-color="#2a74d6" /><stop offset="1" stop-color="#1a4f9e" /></linearGradient></defs>
		<circle cx="12" cy="12" r="11" fill="url(#gv-wt-split)" stroke="#0a1a2c" stroke-width="1.2" />
		<circle cx="12" cy="12" r="9.6" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="0.8" />
		<path d="M4.6 15.2c2.2 0 3.2-1.6 4.4-3.8 1.2-2.3 2.8-4.2 5.6-4.2 2.4 0 4.2 1.5 4.2 3.6 0 1.6-1.1 2.7-2.6 2.7-1.1 0-1.9-.7-1.9-1.6" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" />
		<path d="M4.6 18.4c1.4 0 2-.9 3.3-.9s1.9.9 3.3.9 2-.9 3.3-.9 1.9.9 3.3.9" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" />
	</svg>
{/snippet}
{#snippet laneCtl()}
	<div class="lane">
		<span class="bz" title="Battle zone — the minion battle is fought here; a push moves it one zone towards the loser's throne">⚔ {placeName(battleZone($ms))}</span>
		<span class="zc" title="Minions in the battle zone — Atlanteans {zoneCount.orange}, Titans {zoneCount.blue}"><b class="o">{zoneCount.orange}</b>:<b class="b">{zoneCount.blue}</b></span>
		{#if iAmHost && !$ms.wonBy}
			<span class="pushes">
				{#each ['orange', 'blue'] as t}
					<button class="pushb {t}" class:arm={pushArm === t} on:click={() => manualPush(t as Team)} title="Host override: the {teamName(t)} push the lane">{pushArm === t ? 'Confirm?' : `${teamAdj(t)} push`}</button>
				{/each}
			</span>
		{/if}
	</div>
{/snippet}

<svelte:window on:keydown={(e) => { if (e.key !== 'Escape') return; if (wheelOpen) { wheelOpen = false; heroFx = null; } else if (lobbyOpen) lobbyOpen = false; else if (confirmLeave) confirmLeave = false; else if (ringAsk) ringDone(); else { pendingSpawn = null; pendingToken = null; pendingDouble = null; pingArmed = false; if (clearing) cancelClear(); } }} bind:innerWidth={winW} bind:innerHeight={winH} />

<div class="gamewrap" bind:clientWidth={wrapW} bind:clientHeight={wrapH} class:sea={boardLook === 'island' && !boardTheme} class:paper={boardTheme === 'ink'} class:dsea={boardTheme === 'doodle'} class:mob={mobile} class:p2={phone2} class:land class:notchl={notch === 'l'} class:notchr={notch === 'r'} class:lshut={lShut} class:rshut={rShut} class:h2={hud2} class:bbon={!!battle && !bbMin} class:dashfull={!mobile && !hud2 && lay.underHud} style={mobile ? '' : layoutVars(lay) + (hud2 ? `; --dh:${88 * lay.s}px` : '')}>
	{#if bare}<!-- a replay: no prompts -->
	{:else if $ms.wonBy}
		<button class="placehint won" on:click={() => (victoryClosed = false)} title="Show the victory screen again">🏆 {teamName($ms.wonBy.team)} win — {$ms.wonBy.reason}</button>
	{:else if clearing}
		<!-- Clear action: choose which of the tokens next to your hero leave the board -->
		<div class="placehint clr">
			<span>{clearCands.length ? 'Clear — tap the glowing tokens next to you' : 'Clear — no tokens next to you'}</span>
			{#if clearCands.length > 1}<button class="spcancel" on:click={clearAll}>All</button>{/if}
			<button class="spcancel red" on:click={doClear} disabled={!clearPick.length}>Remove {clearPick.length}</button>
			<button class="spcancel" on:click={cancelClear}>Cancel</button>
		</div>
	{:else if battle && !pendingToken && !pendingRespawn && !(mobile && pendingSpawn)}
		<!-- the battle's removal step: who removes how many of THEIR OWN minions, impossible to miss -->
		{#if bbMin}
			<!-- folded: a small pill, tap to open the panel again -->
			<button class="bbpill" style="--lc:{battle.loser === 'blue' ? '#2f7fe6' : '#ef7d22'}; --lt:{battle.loser === 'blue' ? '#8cc0ff' : '#ffb27a'}" on:click={() => (bbMin = false)} title="Show the minion battle">⚔ <b>{teamName(battle.loser)}</b> remove <b>{battle.remove}</b> ▾</button>
		{:else}
		<div class="battlebox" style="--lc:{battle.loser === 'blue' ? '#2f7fe6' : '#ef7d22'}; --lt:{battle.loser === 'blue' ? '#8cc0ff' : '#ffb27a'}">
			<button class="bbx" on:click={() => (bbMin = true)} title="Fold away — tap your glowing minions on the board" aria-label="Fold away">▴</button>
			<div class="bbhead">⚔ Minion battle · <b class="to">Atlanteans {battle.orange}</b> : <b class="tb">{battle.blue} Titans</b></div>
			<div class="bbmain">
				<span>The <b class="lt">{teamName(battle.loser)}</b> remove <b class="n">{battle.remove}</b> of their own minion{battle.remove === 1 ? '' : 's'}</span>
				<span class="bbpips">{#each Array(battle.remove) as _, k (k)}<i></i>{/each}</span>
			</div>
			{#if iChooseBattle}
				<div class="bbsub">{myTeam === battle.loser ? 'Tap your glowing minions to remove them' : `Tap the glowing ${battle.loser} minions to remove them`} — the heavy goes last
					<button class="bbauto" on:click={battleAutoAll} title="Melee first, heavies last">Let the game choose</button></div>
			{:else}
				<div class="bbsub">Waiting for the {teamName(battle.loser)} to remove {battle.remove === 1 ? 'a minion' : `${battle.remove} minions`}…</div>
			{/if}
		</div>
		{/if}
	{:else if (outgoing.length || hostWatch.length) && !pendingToken && !pendingRespawn}
		<div class="placehint atk">
			{#each outgoing as [t, a] (t)}
				<span>⚔ {a.defending ? `${whoOf(t)} is defending…` : `Waiting for ${whoOf(t)} to answer…`}</span>
				<button class="spcancel" on:click={() => answer(t, 'cancel')}>Call off</button>
			{/each}
			{#each hostWatch as [t, a] (t)}
				<span>⚔ {heroOf(a.by)} attacks {whoOf(t)} (away)</span>
				<button class="spcancel" on:click={() => answer(t, 'defended')}>Defended</button>
				<button class="spcancel red" on:click={() => answer(t, 'defeated')}>Defeated</button>
			{/each}
		</div>
	{:else if myDefeat && !iCanRespawn && !pendingRespawn && !pendingToken}
		<div class="placehint defeat"><span>Defeated — play a card on your next turn to respawn</span></div>
	{/if}
	{#if incoming && noticeOn}
		<!-- under attack: an emblem in the middle of the screen — the attacker's face, a blood-red seal with crossed
		     blades, yours; a slow red starburst turns behind (transform / opacity only). The choice is on the action button. -->
		<div class="atkask" role="alertdialog" aria-label="You are being attacked" style="--ec:{TEAM_HEX[myTeam === 'blue' ? 'orange' : 'blue']}; --mc:{TEAM_HEX[myTeam ?? 'blue'] ?? '#2f7fe6'}">
			<div class="akwrap">
				<span class="akburst" aria-hidden="true"></span>
				<span class="akglow" aria-hidden="true"></span>
				<div class="akrow">
					<span class="akface foe" style={portraitCss(heroIdOf(incoming.by))}></span>
					<span class="akseal"><img src={atkIcon} alt="" /></span>
					<span class="akface me" style={portraitCss(heroIdOf(clientId))}></span>
				</div>
				<div class="aktitle"><i></i>Under attack<i></i></div>
				<div class="akwho"><b>{heroOf(incoming.by)}</b><em>{playerName(incoming.by)}</em></div>
				<div class="akhint">{incoming.discarded ? 'Defended or defeated?' : temporalIn ? 'Defend with Initiative' : 'Discard to defend'}{#if myDefMods} · <span class:up={myDefMods > 0} class="akmods">Minions {myDefMods > 0 ? `+${myDefMods}` : `−${-myDefMods}`}</span>{/if}{#if myCrowd != null} · <span class="akmods up" title="Crowd Control: +2 for each other one of you in its radius — only you see this">Crowd Control +{myCrowd}</span>{/if}</div>
			</div>
		</div>
	{/if}
	{#if forcedMe && !incoming && noticeOn}
		<!-- a card makes you discard: the forcer's face, a discard seal, yours — the choice is on the action button -->
		<div class="atkask fd" class:die={forcedMe.die} role="alertdialog" aria-label="You must discard" style="--ec:{TEAM_HEX[myTeam === 'blue' ? 'orange' : 'blue']}; --mc:{TEAM_HEX[myTeam ?? 'blue'] ?? '#2f7fe6'}">
			<div class="akwrap">
				<span class="akglow" aria-hidden="true"></span>
				<div class="akrow">
					<span class="akface foe" style={portraitCss(heroIdOf(forcedMe.by))}></span>
					<span class="akseal"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M9 7V4.5h6V7M6 7l1 13h10l1-13M10 11v6M14 11v6" /></svg></span>
					<span class="akface me" style={portraitCss(heroIdOf(clientId))}></span>
				</div>
				<div class="aktitle"><i></i>{forcedMe.die ? 'Discard or die' : 'Forced discard'}<i></i></div>
				<div class="akwho"><b>{heroOf(forcedMe.by)}</b><em>{playerName(forcedMe.by)}</em></div>
				<div class="akhint">{forcedMe.die ? 'Discard a card — or be defeated' : forcedMe.color ? `Discard a ${forcedMe.color[0] + forcedMe.color.slice(1).toLowerCase()} card, if able` : forcedMe.only === 'basic' ? 'Discard a basic card, if able' : forcedMe.only === 'nonbasic' ? 'Discard a non-basic card, if able' : 'Discard a card'}</div>
			</div>
		</div>
	{/if}
	{#if myStray && !pendingToken && !pendingRespawn && !pendingSpawn}
		<div class="placehint stray"><span>{#if inZone($ms, $ms.pieces[myStray[0]].hex)}Its spawn point is blocked: tap a glowing space for the {teamAdj($ms.pieces[myStray[0]].team)} {$ms.pieces[myStray[0]].role ?? ''} minion{:else}Tap a glowing space: put the {teamAdj($ms.pieces[myStray[0]].team)} {$ms.pieces[myStray[0]].role ?? ''} minion back into the battle zone{/if}</span></div>
	{:else if strayWait && !pendingToken && !pendingRespawn}
		<div class="placehint stray"><span>Waiting for the {teamName($ms.pieces[strayWait[0]].team)} to {inZone($ms, $ms.pieces[strayWait[0]].hex) ? 'place their minion' : 'put their minion back into the battle zone'}</span></div>
	{/if}
	{#if pendingToken || pendingRespawn || pendingDouble != null || (mobile && pendingSpawn)}
		<div class="placehint">
			{#if pendingDouble != null}
				<span>Tap a space for your double</span>
			{:else if pendingRespawn}
				<span>Tap a glowing spawn point in your base</span>
			{:else if pendingToken}
				<span>Tap a hex to place {pendingToken.token === 'companion' ? pendingToken.label : tokenName(pendingToken.token)}{MINES.has(pendingToken.token) ? ' (face down)' : ''}</span>
			{:else if pendingSpawn}
				<span>Tap a hex to place the {pendingSpawn.team} {pendingSpawn.role}</span>
			{/if}
			<button class="spcancel" on:click={cancelPlace}>Cancel</button>
		</div>
	{/if}
	{#if ffVote}<ForfeitAsk asker={ffAsker} members={ffMembers} voted={ffVote.votes.includes(clientId)} {mobile} onVote={forfeitVote} />{/if}
	{#if $ms.wonBy && !victoryClosed && !victoryHold}
		<VictorySplash team={$ms.wonBy.team} reason={$ms.wonBy.reason} myTeam={mySeat >= 0 && mySeat < $ms.seats ? myTeam : null} {mobile} onClose={() => (victoryClosed = true)} round={$ms.round} stats={gameStats} />
	{/if}
	{#if !bare}<ControlWheel open={wheelOpen} ring={wheelRing} hub={wheelHub} {mobile} {views} {viewLabel} onGo={goView} onSave={saveView} onClose={() => { wheelOpen = false; heroFx = null; }} />{/if}
	{#if lifeOut && lifeDismissed !== lifeOut && !bare}<!-- a replay shows the board, not the big screens -->
			{@const win = lifeOut === 'orange' ? 'blue' : 'orange'}
			<!-- a team's Life ran out: the last token breaks, and the host decides whether the game ends here -->
			<div class="lifeout is-{lifeOut}" role="dialog" aria-modal="true" aria-label="The last Life token">
				<span class="lo-vig"></span>
				<div class="lo-core">
					<span class="lo-glow"></span>
					<span class="lo-ring"></span>
					<img class="lo-tok" src={lifeArt(lifeOut, 'back')} alt="" />
				</div>
				<div class="lo-title"><i></i><b>The last Life falls</b><i></i></div>
				<p class="lo-sub">The <em class="t-{lifeOut}">{teamName(lifeOut)}</em> have no Life Tokens left</p>
				<p class="lo-win">Victory to the <em class="t-{win}">{teamName(win)}</em>?</p>
				{#if iAmHost}
					<div class="lo-btns">
						<button class="lo-no" on:click={() => (lifeDismissed = lifeOut ?? '')}>Not yet</button>
						<button class="lo-yes t-{win}" on:click={endOnLife}>End the game</button>
					</div>
				{:else}
					<div class="lo-btns"><span class="lo-wait">The host decides…</span><button class="lo-no" on:click={() => (lifeDismissed = lifeOut ?? '')}>Hide</button></div>
				{/if}
			</div>
		{/if}
	<NebkherSplash bind:this={nkSplash} phone={mobile} />
	<EmmittSplash bind:this={emSplash} phone={mobile} />
	<SnorriSplash bind:this={snSplash} phone={mobile} />
	<IgnatiaSplash bind:this={igSplash} phone={mobile} />
	<EquilibriumSwirl bind:this={eqSwirl} />
	<ChaosFlip bind:this={chaosFlip} phone={mobile} art={tieArt} />
	<TakaSwapToast bind:this={tkToast} phone={mobile} />
	<TokenWave bind:this={tkWave} />
	<ReadyForWar bind:this={tkWar} phone={mobile} />
	<SpellToast bind:this={spellToast} phone={mobile} />
	<EssenceWisps bind:this={essence} />
	<ComicBurst bind:this={comic} />
	<ApplauseSign bind:this={applause} />
	<CrowdTicket bind:this={tickets} />
	<LaughBurst bind:this={nkBurst} x={nkX} y={nkY} size={nkR} ult={nkUlt} />
	<BattleSplash news={battleNews} {mobile} myTeam={viewTeam} onDone={() => (battleDoneId = battleNews?.id ?? null)} />
	<!-- a push (mid-turn, or from the battle) waits for the battle splash to finish -->
	{#if !bare}<PushSplash news={battleSplashing ? null : $ms.pushNews ?? null} {mobile} myTeam={viewTeam} />{/if}
	<DefeatSplash news={$ms.lastDefeat ?? null} pieces={$ms.pieces} cards={$ms.cards ?? {}} defeated={$ms.defeated ?? {}} names={(id) => playerName(id)} {lifeArt} {mobile} myTeam={viewTeam} />
	<div class="ocean"></div>
	<!-- on a phone the board sits between the top bar + player strip and the dash -->
	<div class="boardarea" class:mob={mobile && !bare} class:p2={phone2} class:land>
	<BoardCanvas bind:this={board} map={$ms.map ?? {}} inset={boardInset} look={boardLook} theme={boardTheme} {glowZone} activeZone={$ms.wonBy ? null : battleZone($ms)} effects={!deckCovered} sea={$boardPrefs.sea} rims={$boardPrefs.rims} rotation={orientation} interactive={true} touchDrag={!!$ms.touchDrag} {placing} {placeGhost} holdColor={myHoldColor} onCancelPlace={cancelPlace} {areas} marks={boardMarks} badges={defBadges} {swords} zoomLock={mobile && $boardPrefs.zoomLock} wisps={$boardPrefs.wisps} pieces={boardPieces} onMovePiece={move} onSelect={onSelectPiece} onHex={onBoardHex} {thrones} pings={boardPings} onPing={doPing} {pingArmed} over={boardOver} />
	</div>

	{#if !bare}
	<CardLayer {noCurtain} bind:this={cardLayer} bind:lShut bind:rShut bind:turnCtx bind:crackPreview bind:gyRaise areaW={gvw} areaH={gvh} {mobile} {hud2} {phone2} {land} ringAsk={ringAsk ?? swapAsk ?? autoAsk} onResults={() => (victoryClosed = false)} compact={$boardPrefs.compact} cTop={$boardPrefs.cTop} cOrder={$boardPrefs.cOrder} cLog={$boardPrefs.cLog} bind:topW {session} {ms} {players} {clientId} onAdvanceTurn={advanceTurn} bind:covered={deckCovered} bind:phoneStatus onRespawn={placeMyHero} onEnter={placeMyHero} onArmToken={armToken} onArmDouble={armDouble} placingDouble={pendingDouble} holdingToken={!!pendingToken} {pingArmed} onPing={pingButton} bind:previewId />
	{/if}

	{#if !bare}
	<!-- selected minion/token: offer delete (heroes aren't deletable) -->
	{#if hud2 || land}
		<!-- (the 2.0 HUD rings the piece with pills: see the .h2top layer; a phone on its side: .lpills below) -->
	{:else if confirmKind && actPiece}
		<div class="pietool confirm" class:anchored={!!tipPos} style={tipPos ? `left:${tipPos.x / lay.s}px; top:${tipPos.y / lay.s}px` : ''}>
			{#if (confirmKind === 'attack' || confirmKind === 'defeat') && attackSum}
				<span class="pietxt nc">{confirmKind === 'attack' ? 'Attack' : 'Defeat'} <b style:color={teamText(actPiece)}>{whoOf(actPiece.id)}</b>?</span>
				<span class="rw" title="You get {attackSum.coins}{attackSum.assists.length ? `, each teammate ${attackSum.assist} assist` : ''}">
					<span class="gc sm"></span><b>{attackSum.coins}</b>{#if attackSum.assists.length}<i>/</i><span class="gc sm"></span><b>{attackSum.assist}</b>{/if}
				</span>
				<span class="rw" title="The {teamName(attackSum.team)} lose {attackSum.lives} Life"><img class="lt" src={lifeArt((attackSum.team ?? 'orange') as Team, 'back')} alt="" /><b>{attackSum.lives}</b></span>
				{#if confirmKind === 'attack'}<button class="piedefeat" on:click={doAttack}>⚔ Attack</button>
				{:else}<button class="piedefeat" on:click={doDefeatHero}>☠ Defeat</button>{/if}
			{:else if confirmKind === 'selfremove'}
				<span class="pietxt nc">Take your hero off the board? <small class="pienote">Back with your next card</small></span>
				<button class="piedel" on:click={doSelfRemove}>Remove</button>
			{:else}
				<span class="pietxt nc">Remove <b style:color={teamText(actPiece)}>{cap(actPiece.role ?? '')} Minion</b></span>
				<button class="piedel" on:click={doRemoveMinion}>Remove</button>
			{/if}
			<button class="piex" on:click={closeConfirm} aria-label="Cancel">✕</button>
		</div>
	{:else if selPiece && !carryingSel && !(phone2 && swapFrom)}
		<div class="pietool" class:anchored={!!tipPos} style={tipPos ? `left:${tipPos.x / lay.s}px; top:${tipPos.y / lay.s}px` : ''}>
			<span class="pietxt" style:color={teamText(selPiece)}>{selLabel}</span>
			{#if swapFrom}<span class="pietxt nc">Tap the piece to swap with</span><button class="piex" on:click={() => (swapFrom = null)} aria-label="Cancel">✕</button>
			{:else}
			{#if selMovable}<button class="pieflip" on:click={moveSel} title="Pick it up — tap a hex to put it down">Move</button>{/if}
			{#if selSwappable}<button class="pieflip" on:click={startSwap} title="Swap places with another piece">Swap</button>{/if}
			{#if canRewindSel}<button class="pieflip" on:click={rewindSel}>Rewind</button>{/if}
			{#if canWarpSel}<button class="pieflip" on:click={warpSel}>Warp</button>{/if}
			{#if canHurrySel}<button class="pieflip" on:click={hurrySel}>Hurry up</button>{/if}
			{#if canFlip}
				<button class="pieflip" on:click={flipMine}>{selPiece.faceDown ? 'Flip — reveal' : 'Flip face down'}</button>
			{/if}
			{#if selImmune}<span class="pieimm" title="Heavy minions can't be moved, defeated or removed while another minion of their team is in the battle zone{iAmHost ? ' — as host you can still override for card exceptions' : ''}">Immune</span>{/if}
			{#if canDefeatSel && selPiece.kind === 'hero'}
				<button class="piedefeat" on:click={() => attackSel('attack')} disabled={!!attacks[selHero ?? ''] || selBarred}>{attacks[selHero ?? ''] ? 'Under attack…' : selBarred ? 'Immune' : '⚔ Attack'}</button>
				{#if canBehindSel}<button class="pieflip" on:click={behindSel} disabled={!behindHeroes.length}>{behindCard} · {behindHeroes.length}</button>{/if}
				<button class="piedel" on:click={() => attackSel('defeat')} title="Not an attack: defeat them outright — same rewards">☠ Defeat</button>
				<button class="pieflip" on:click={() => forceSel(false)} disabled={!!$ms.forced?.[selHero ?? '']} title="A card makes them discard">Discard</button>
				<button class="piedel" on:click={() => forceSel(true)} disabled={!!$ms.forced?.[selHero ?? '']} title="They discard a card — or are defeated (you take the rewards)">Discard or die</button>
			{:else if canDefeatSel && (!selImmune || iAmHost)}
				<button class="piedefeat" on:click={defeatSel}>Defeat <span class="gc sm"></span>{minionCoins(selPiece.role)}</button>
			{/if}
			{#if ownHeroSel}
				{#if ownAttack && selPiece.id === clientId}<button class="piedefeat" on:click={startClear} disabled={!clearCount} title="Clear instead of attacking: choose which tokens next to you leave the board">Clear{clearCount ? ` (${clearCount})` : ''}</button>{/if}
				{#if myBodies <= 1}<button class="piedel" on:click={selfRemoveAsk} title="A card effect takes your hero off the board — no rewards; back with your next card">Remove</button>{/if}
				<button class="piedel" on:click={selfDefeatAsk} title="You were defeated (not by an Attack): choose who gets the reward">☠ Defeat</button>
			{/if}
			{#if !ownHeroSel && iAmHost && isDouble(selPiece)}<button class="piedel" on:click={bodyRemoveAsk} title="Take this double off the board">Remove</button>{/if}
			{#if canMainSel}<button class="pieflip" on:click={makeMain} disabled={!!attacks[selHero ?? ''] || !!$ms.forced?.[selHero ?? '']} title="Make this one your main piece">Make main</button>{/if}
			{#if canBattleSel}<button class="piedefeat" on:click={battleTakeSel}>Remove for the battle</button>{/if}
			{#if canRemoveSel && selPiece.kind !== 'hero' && (!selImmune || iAmHost)}<button class="piedel" on:click={openRemove}>Remove</button>{/if}
			{/if}
		</div>
	{/if}

	{#if land && tipPos && tipPos.cy != null && tipPos.r != null && pills.length}
		<!-- a phone on its side: the same four sides of pills round the picked piece as the desktop (real px, no zoom) -->
		<div class="lpills">
			<div class="h2pills" style="left:{tipPos.x}px; top:{tipPos.cy}px; --r:{tipPos.r + 6}px; --half:{fan.half}px">
				{#each SIDES as [f, at] (f)}
					{#if fan[f].length}
						<div class="pside {at}">
							{#each fan[f] as pl, k (pl.label + k)}
								{#if pl.kind === 'imm'}<span class="pp imm" title={pl.title}>Immune</span>
								{:else}<button class="pp {pl.kind ?? ''}" disabled={pl.off} on:click={() => pl.run?.()} title={pl.title}>{pl.label}{#if pl.coin != null}<i class="gc"></i>{pl.coin}{/if}</button>{/if}
							{/each}
						</div>
					{/if}
				{/each}
				{#if selLabel}<span class="pname" class:low={fan.off.length > 0} style:color={teamText(selPiece)}>{selLabel}</span>{/if}
			</div>
		</div>
	{/if}

	{#if hud2}
		<!-- ───────── the 2.0 HUD's top layer (design px, zoomed as one): ☰ · the top bar · the control wheel · the pills ───────── -->
		<div class="h2top" class:ctop={$boardPrefs.cTop}>
			<button class="h2corner menu" on:click={() => (lobbyOpen = true)} title="Game lobby — the room, the players, your HUD, leave" aria-label="Game lobby">
				<svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16" /></svg>
				{#if $status !== 'connected'}<i class="cdot {$status}"></i>{/if}{#if iAmHost && seatRequests.length}<b class="h2badge">{seatRequests.length}</b>{/if}
			</button>
			<div class="h2bar" class:ctop={$boardPrefs.cTop}>
				<HudTop W={designW} compact={$boardPrefs.cTop} cw={topW} round={$ms.round} turn={$ms.turn} lifeTok={$ms.lifeTok ?? { orange: [], blue: [] }} waveTok={$ms.waveTok ?? []} tieBreaker={$ms.tieBreaker} {flips} {tieFlip}
					left={viewTeam === 'orange' ? 'blue' : 'orange'} zone={$ms.lane ?? 1} zones={LANE.length} counts={zoneCount} starts={waveStarts} won={beamWon} fx={$boardPrefs.beam}
					{lifeArt} {tieArt} onLife={toggleLife} onWave={toggleWave} onTie={flipTie} />
			</div>
			<button class="h2corner ctl" on:click={() => (wheelOpen = true)} title="Control centre — view, effects, spawn, push" aria-label="Control centre">
				<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" /><path d="M12 6.5l1.6 4 4 1.5-4 1.5-1.6 4-1.6-4-4-1.5 4-1.5z" /></svg>
			</button>
			<!-- the selected piece: its actions as pills round the token, clockwise from 12 o'clock; a confirm is one bar above it -->
			{#if tipPos && tipPos.cy != null && tipPos.r != null}
				{#if confirmKind && actPiece}
					<div class="h2conf" style="left:{tipPos.x / lay.s}px; top:{(tipPos.cy - tipPos.r) / lay.s - 8}px">
						{#if (confirmKind === 'attack' || confirmKind === 'defeat') && attackSum}
							<span class="cn">{confirmKind === 'attack' ? 'Attack' : 'Defeat'} <b style:color={teamText(actPiece)}>{heroOf(actPiece.id)}</b></span>
							<span class="gain" title="You get {attackSum.coins}"><i class="gc"></i>{attackSum.coins}</span>
							{#if attackSum.assists.length}<span class="gain" title="Each teammate: {attackSum.assist}"><i class="gc"></i>{attackSum.assist} <em>assist</em></span>{/if}
							<span class="gain loss" title="The {teamName(attackSum.team)} lose {attackSum.lives} Life"><img src={lifeArt((attackSum.team ?? 'orange') as Team, 'back')} alt="" />{attackSum.lives}</span>
							{#if confirmKind === 'attack'}<button class="pp go" on:click={doAttack}>Attack</button>{:else}<button class="pp bad" on:click={doDefeatHero}>Defeat</button>{/if}
						{:else if confirmKind === 'selfremove'}
							<span class="cn">Take your hero off the board?</span>
							<button class="pp bad" on:click={doSelfRemove}>Remove</button>
						{:else}
							<span class="cn">Remove <b style:color={teamText(actPiece)}>{cap(actPiece.role ?? '')} minion</b></span>
							<button class="pp bad" on:click={doRemoveMinion}>Remove</button>
						{/if}
						<button class="pp x" on:click={closeConfirm} aria-label="Cancel">✕</button>
					</div>
				{:else if pills.length}
					<div class="h2pills" style="left:{tipPos.x / lay.s}px; top:{tipPos.cy / lay.s}px; --r:{tipPos.r / lay.s + 6}px; --half:{fan.half}px">
						{#each SIDES as [f, at] (f)}
							{#if fan[f].length}
								<div class="pside {at}">
									{#each fan[f] as pl, k (pl.label + k)}
										{#if pl.kind === 'imm'}<span class="pp imm" title={pl.title}>Immune</span>
										{:else}<button class="pp {pl.kind ?? ''}" disabled={pl.off} on:click={() => pl.run?.()} title={pl.title}>{pl.label}{#if pl.coin != null}<i class="gc"></i>{pl.coin}{/if}</button>{/if}
									{/each}
								</div>
							{/if}
						{/each}
						{#if touchOnly && selLabel}<span class="pname" class:low={fan.off.length > 0} style:color={teamText(selPiece)}>{selLabel}</span>{/if}
					</div>
				{/if}
			{/if}
		</div>
		<AttackSplash attacks={$ms.attacks ?? {}} heroOf={(pid) => { const h = $ms.pieces?.[pid]?.hero ?? $ms.cards?.[pid]?.hero ?? $ms.defeated?.[pid]?.piece.hero ?? ''; return h ? { id: h, name: heroById(h)?.name ?? 'A hero' } : null; }}
			nameOf={playerName} teamOf={(pid) => teamOf($ms, pid) as Team | null} myTeam={viewTeam} />
		{#if lobbyOpen}
			<GameLobby {room} conn={connLabel($status)} connClass={$status} seats={seatRows} watchers={spectators} requests={seatRequests} host={iAmHost} {clientId} {mySeat} myRequest={myRequestSeat}
				colorOf={(id) => colorHex($players.find((p) => p.id === id)?.color ?? '')}
				onKick={kickSeat} onSit={requestSeat} onResolve={resolveSeat} onGive={giveSeat} hostId={$ms.host} onHost={passHost} {purses} onCoins={hostCoins} onDeck={mobile ? null : openDeckFor} onRunes={openRunesFor} onGold={openGoldFor} onBook={openBookFor} touchDrag={!!$ms.touchDrag} onTouchDrag={setTouchDrag} onLeave={() => { lobbyOpen = false; askLeave(); }} forfeit={ffLobby} {ffAway} onForfeitFor={forfeitFor} onForfeit={() => { lobbyOpen = false; forfeitVote(true); }} onEnd={endGame} onClose={() => (lobbyOpen = false)} />
		{/if}
	{/if}

	{/if}
	{#if pickKiller}
		<div class="modal-scrim" on:click={() => (pickKiller = false)} on:keydown={() => {}} role="presentation">
			<div class="modal" on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				<h3>Who defeated you?</h3>
				<p>They get the reward, their teammates the assist coins, and you respawn as usual.</p>
				<div class="ropts">
					{#each killers as k (k)}
						{@const sum = heroDefeatSummary($ms, k, clientId)}
						<button class="ropt" on:click={() => selfDefeat(k)}><b style:color={teamText({ kind: 'hero', team: teamOf($ms, k) ?? '' })}>{whoOf(k)}</b><small>+{sum.coins} coins{sum.assists.length ? ` · teammates +${sum.assist}` : ''} · the {teamName(sum.team)} lose {sum.lives} Life</small></button>
					{/each}
					{#if !killers.length}<p class="rnone">No enemy heroes in the game.</p>{/if}
				</div>
				<div class="mrow"><button class="mcancel" on:click={() => (pickKiller = false)}>Cancel</button></div>
			</div>
		</div>
	{/if}

	{#if removing && actPiece}
		<div class="modal-scrim" on:click={() => (removing = false)} on:keydown={() => {}} role="presentation">
			<div class="modal" on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				{#if pickHeroFor}
					<h3>Who moved through it?</h3>
					<p>The mine is revealed and removed. A Blast makes that hero discard a card, if able.</p>
					<div class="ropts">
						{#each enemyHeroes as h (h.id)}
							<button class="ropt" on:click={() => pickHeroFor && doRemove(pickHeroFor, h.id)}>{heroById(h.hero ?? '')?.name ?? 'Hero'}</button>
						{/each}
						{#if !enemyHeroes.length}<p class="rnone">No enemy heroes on the board.</p>{/if}
					</div>
					<div class="mrow"><button class="mcancel" on:click={() => (pickHeroFor = null)}>Back</button></div>
				{:else}
					<h3>Remove the {actLabel}?</h3>
					<div class="ropts">
						{#each removeOpts as o (o.id)}
							<button class="ropt" class:plain={o.id === 'remove'} on:click={() => doRemove(o)}><b>{o.label}</b>{#if o.hint}<small>{o.hint}</small>{/if}</button>
						{/each}
					</div>
					<div class="mrow"><button class="mcancel" on:click={() => (removing = false)}>Cancel</button></div>
				{/if}
			</div>
		</div>
	{/if}

	{#if confirmLeave}
		<div class="modal-scrim" on:click={() => (confirmLeave = false)} on:keydown={() => {}} role="presentation">
			<div class="modal" on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				<h3>Leave the game?</h3>
				<p>You'll drop back to the menu. You can rejoin with the room code while the game is live.</p>
				<div class="mrow">
					<button class="mcancel" on:click={() => (confirmLeave = false)}>Stay</button>
					<button class="mleave" on:click={onLeave}>Leave</button>
				</div>
			</div>
		</div>
	{/if}


	{#if manageOpen}
		<div class="modal-scrim" on:click={() => (manageOpen = false)} on:keydown={(e) => e.key === 'Escape' && (manageOpen = false)} role="presentation">
			<div class="managepanel" on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				<div class="mphead"><h3>Game Lobby</h3><button class="ix" on:click={() => (manageOpen = false)}>✕</button></div>

				{#if iAmHost && seatRequests.length}
					<div class="mpsec">
						<div class="mplbl">Seat requests</div>
						{#each seatRequests as r (r.id)}
							<div class="mprow req">
								<span class="mpname">{r.name}<em>wants seat {r.seat + 1}</em></span>
								<span class="mpacts">
									<button class="act primary sm" on:click={() => resolveSeat(r.id, true)}>Approve</button>
									<button class="act ghost sm" on:click={() => resolveSeat(r.id, false)}>Deny</button>
								</span>
							</div>
						{/each}
					</div>
				{/if}

				<div class="mpsec">
					<div class="mplbl">Seats</div>
					{#each seatRows as s (s.seat)}
						<div class="mprow" style="--tint:{s.team === 'orange' ? '#ef7d22' : '#2f7fe6'}">
							<span class="mpseatno">{s.seat + 1}</span>
							<span class="mpname">
								{s.name || 'Open'}{#if s.id === clientId}<em>you</em>{:else if !s.present}<em class="away">away</em>{/if}
								<span class="mphero">{s.hero ? heroById(s.hero)?.name ?? '' : '—'}</span>
							</span>
							<span class="mpacts">
								{#if iAmHost && s.id && s.hero && !mobile}
									<button class="act sm" on:click={() => { manageOpen = false; openDeckFor(s.id); }} title="Edit their deck — level up / down, free">Deck</button>
								{/if}
								{#if iAmHost && s.present && s.id !== clientId}
									<button class="act sm" on:click={() => hostTap(s.id)} title="Make {s.name} the host">{hostArm === s.id ? 'Sure?' : 'Make host'}</button>
									<button class="act danger sm" on:click={() => kickSeat(s.id)}>Kick</button>
								{/if}
								{#if iAmHost && !s.present && spectators.some((sp) => sp.id !== clientId)}
									<select class="act sm" value="" on:change={(e) => { giveSeat(e.currentTarget.value, s.seat); e.currentTarget.value = ''; }}>
										<option value="" disabled>Give to…</option>
										{#each spectators.filter((sp) => sp.id !== clientId) as sp (sp.id)}<option value={sp.id}>{sp.name}</option>{/each}
									</select>
								{/if}
								{#if mySeat < 0 && !s.present}
									{#if myRequestSeat === s.seat}
										<span class="reqpending">Requested…</span>
									{:else}
										<button class="act sm" on:click={() => requestSeat(s.seat)} disabled={myRequestSeat >= 0}>Take seat</button>
									{/if}
								{/if}
							</span>
						</div>
					{/each}
				</div>

				<div class="mpsec">
					<div class="mplbl">Spectators <span class="ct">{spectators.length}</span></div>
					{#if spectators.length}
						<div class="mpspecs">
							{#each spectators as sp (sp.id)}
								<span class="mpspec">{sp.name}{sp.id === clientId ? ' (you)' : ''}{#if iAmHost && sp.id !== clientId}<button class="specx" title="Remove" on:click={() => kickSeat(sp.id)}>✕</button>{/if}</span>
							{/each}
						</div>
					{:else}<span class="empty-note">None</span>{/if}
				</div>

				{#if mySeat < 0}<p class="mphint">You're spectating. Request an open/away seat above — the host approves takeovers.</p>{/if}
			</div>
		</div>
	{/if}

	{#if !bare}
	{#if phone2}
		<PhoneTop round={$ms.round} turn={$ms.turn} tieBreaker={$ms.tieBreaker} {tieArt} {tieFlip} waves={$ms.waves} life={$ms.life} {lifeSplit}
			left={viewTeam === 'orange' ? 'blue' : 'orange'} coins={myCoins} conn={$status} badge={iAmHost ? seatRequests.length : 0}
			zone={$ms.lane ?? 1} zones={LANE.length} counts={zoneCount} starts={waveStarts} won={beamWon} fx={$boardPrefs.beam} status={phoneStatus}
			onMenu={() => (lobbyOpen = true)} onWheel={() => (wheelOpen = true)} onTie={flipTie} onSheet={() => (lwOpen = true)} onOrder={() => cardLayer?.showOrder()} onPick={(k) => cardLayer?.pickOrder(k)} onDot={(pid) => cardLayer?.armNudge(pid)} me={clientId} onCoins={coins} />
		{#if lobbyOpen}
			<GameLobby phone {room} conn={connLabel($status)} connClass={$status} seats={seatRows} watchers={spectators} requests={seatRequests} host={iAmHost} {clientId} {mySeat} myRequest={myRequestSeat}
				colorOf={(id) => colorHex($players.find((p) => p.id === id)?.color ?? '')} {log} canUndo={$canUndo} onUndo={() => session.undo()}
				onKick={kickSeat} onSit={requestSeat} onResolve={resolveSeat} onGive={giveSeat} hostId={$ms.host} onHost={passHost} {purses} onCoins={hostCoins} onDeck={mobile ? null : openDeckFor} onRunes={openRunesFor} onGold={openGoldFor} onBook={openBookFor} touchDrag={!!$ms.touchDrag} onTouchDrag={setTouchDrag} onLeave={() => { lobbyOpen = false; askLeave(); }} forfeit={ffLobby} {ffAway} onForfeitFor={forfeitFor} onForfeit={() => { lobbyOpen = false; forfeitVote(true); }} onEnd={endGame} onClose={() => (lobbyOpen = false)} />
		{/if}
	{/if}
	{#if mobile}
		<!-- ───────── phone top bar: ☰ · round/turn · tie-breaker · waves · life · gold ───────── -->
		{#if !phone2}
		<div class="mtop">
			<button class="mib" on:click={() => (menuOpen = true)} aria-label="Menu">☰</button>
			<span class="mpill rt"><b>R{$ms.round}</b>·<b>T{$ms.turn}</b></span>
			<button class="mib tie" on:click={flipTie} title="Tie-breaker: {teamName($ms.tieBreaker)} — tap to flip"><img src={tieArt($ms.tieBreaker)} class:flip={tieFlip} alt="" /></button>
			<button class="mpill" on:click={() => (lwOpen = true)} aria-label="Waves"><img class="wv" src={waveIcon} alt="" /><b class="n2">{$ms.waves}</b></button>
			<button class="mpill life" on:click={() => (lwOpen = true)} aria-label="Life"><b class="n2 lo">{$ms.life.orange}</b><img src={lifeSplit} alt="" /><b class="n2 lb">{$ms.life.blue}</b></button>
			<!-- your ultimate fills the gap between life and gold: always previewable; purple pulse once unlocked -->
			{#if myCs && myUltIdx >= 0}
				<button class="mib ult" class:on={myCs.ultimate} class:ready={ultReady} on:click={() => { if (!myCs) return; if (ultReady) cardLayer?.askUnlockUlt(); else cardLayer?.showCard(myCs.hero, myUltIdx); }}
					title={myCs.ultimate ? 'Your ultimate' : ultReady ? 'Unlock your ultimate' : 'Ultimate — unlocks at level 8'} aria-label="Ultimate">{#if ultReady}<span class="ulk rdy">★</span>{:else if !myCs.ultimate}<span class="ulk">🔒</span>{/if}<span class="ul-long">Ultimate</span><span class="ul-short">ULT</span></button>
			{:else}
				<span class="msp"></span>
			{/if}
			{#if myCoins != null}
				<span class="goldctl">
					<button class="gb" on:click={() => coins(-1)} aria-label="Remove coin">−</button>
					<span class="mpill gold"><span class="gc"></span><b class="n2">{myCoins}</b></span>
					<button class="gb" on:click={() => coins(1)} aria-label="Add coin">+</button>
				</span>
			{/if}
		</div>
		{/if}

		<!-- ☰ menu: spawn, effects, activity, view, lobby / leave -->
		{#if menuOpen}
			<div class="mscrim" on:click={() => (menuOpen = false)} on:keydown={() => {}} role="presentation"></div>
			<div class="mdrawer">
				<div class="mdh">
					<div class="mdname">{$ms.map?.name ?? 'Board'}</div>
					<small>{room} · <span class="conn {$status}"><span class="cdot"></span>{connLabel($status)}</span></small>
				</div>
				<div class="msec">
					<div class="mlbl">Spawn</div>
					{#each ['orange', 'blue'] as t}
						<div class="spr"><span class="tm {t}">{t === 'orange' ? 'A' : 'T'}</span>
							{#each MINION_ROLES as r}<button class="mn" on:click={() => { armSpawn(t as Team, r); menuOpen = false; }} title="{teamAdj(t)} {r}">{r[0].toUpperCase()}</button>{/each}
						</div>
					{/each}
				</div>
				<div class="msec mviews">
					<button class="ctlbtn mctl" on:click={() => { menuOpen = false; wheelOpen = true; }}>
						<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="3" /><path d="M12 1.5v4M12 18.5v4M1.5 12h4M18.5 12h4" /></svg>
						Controls · view &amp; effects
					</button>
				</div>
				<div class="msec">
					<div class="mlbl">Active abilities</div>
					{#each abilityRows as r (r.id)}
						<button class="mab" class:live={!!r.fx} style="--tint:{r.team === 'orange' ? '#ef7d22' : '#2f7fe6'}" disabled={!r.fx}
							on:click={() => { if (r.fx) { menuOpen = false; cardLayer?.showCard(r.fx.hero, r.fx.idx, r.fx.pid, r.all); } }}>
							<span class="abn">{r.name}</span>
							<span class="abp">{#each FX_COLORS as [c, hex]}<i class:on={r.lit.has(c)} style="--pc:{hex}"></i>{/each}</span>
							<span class="abt">{r.fx ? FX_SHORT[effectLabel(r.fx, $ms.round, $ms.turn)] : '–'}</span>
						</button>
					{/each}
				</div>

				<div class="msec mlog">
					<div class="mlbl">Activity</div>
					<div class="mlogb">
						{#each log.slice(-8) as e (e.id)}<p><b>{e.by}</b> {e.text}</p>{:else}<p>No moves yet.</p>{/each}
					</div>
				</div>
				<div class="mrow2">
					<button class="mbtn lob" on:click={() => { menuOpen = false; manageOpen = true; }}>👥 Lobby{#if iAmHost && seatRequests.length}<span class="reqbadge">{seatRequests.length}</span>{/if}</button>
					<button class="mbtn leave" on:click={() => { menuOpen = false; askLeave(); }}>⎋ Leave</button>
				</div>
			</div>
		{/if}

		<!-- waves & life: tap a token to flip it -->
		{#if lwOpen}
			<div class="mscrim" on:click={() => (lwOpen = false)} on:keydown={() => {}} role="presentation"></div>
			<div class="msheet" class:drag={sheetY != null} style:transform={sheetDy ? `translateY(${sheetDy}px)` : null}
				on:pointerdown={sheetDown} on:pointermove={sheetMove} on:pointerup={sheetUp} on:pointercancel={sheetUp} on:click|capture={sheetClick} role="presentation">
				<span class="grab"></span>
				<div class="lsec"><div class="lh"><span>Waves</span><b>{$ms.waves} / {($ms.waveTok ?? []).length}</b></div>
					<div class="lg w">{#each $ms.waveTok ?? [] as full, i}<button class="wtok svgt" class:dep={!full} class:flip={flips[`w${i}`]} on:click={() => toggleWave(i)} aria-label="Wave token">{@render waveTok()}</button>{/each}</div>
					{@render laneCtl()}</div>
				{#each ['orange', 'blue'] as t}
					<div class="lsec"><div class="lh {t}"><span>{teamAdj(t)} Life</span><b>{$ms.life[t as Team]} / {lifeMax}</b></div>
						<div class="lg">{#each $ms.lifeTok?.[t as Team] ?? [] as full, i}<button class="ltok" class:dep={!full} class:flip={flips[`l${t}${i}`]} style="background-image:url({lifeArt(t as Team, full ? 'front' : 'back')})" on:click={() => toggleLife(t as Team, i)} aria-label="Life token"></button>{/each}</div></div>
				{/each}
			</div>
		{/if}
	{:else if !hud2}
	<!-- game HUD: right-side panel -->
	<div class="hud">
		<div class="mapline">
			<button class="exitbtn" on:click={askLeave} title="Leave game" aria-label="Leave game">⎋</button>
			<div class="mapname" title={$ms.map?.name ?? 'Board'}>{$ms.map?.name ?? 'Board'}</div>
		</div>
		<!-- room code + connection, right under the map name -->
		<div class="roomline">
			<span class="rc">Room <b>{room}</b></span>
			<span class="conn {$status}"><span class="cdot"></span>{connLabel($status)}</span>
		</div>
		<button class="managebtn" class:alert={iAmHost && seatRequests.length} on:click={() => (manageOpen = true)} title="Game Lobby — players, seats and requests">
			👥 Game Lobby{#if iAmHost && seatRequests.length}<span class="reqbadge">{seatRequests.length}</span>{/if}
		</button>

		<div class="hsec rt">
			<!-- read-only: rounds/turns only advance through play (host's Next turn) -->
			<div class="rline"><span class="rv">Round {$ms.round}</span></div>
			<div class="rline"><span class="rv">Turn {$ms.turn}</span></div>
		</div>

		<div class="hsec">
			<div class="slabel"><span>Waves</span><span class="cnt">{$ms.waves}</span></div>
			<div class="wtoks">
				{#each $ms.waveTok ?? [] as full, i}
					<button class="wtok" class:dep={!full} class:flip={flips[`w${i}`]}
						style="background-image:url({waveIcon})" on:click={() => toggleWave(i)}
						title="Wave token — click to spend / restore"></button>
				{/each}
			</div>
			{@render laneCtl()}
		</div>

		<!-- team Life: one token per starting Life; each toggles full ↔ spent -->
		<div class="hsec life orange">
			<div class="slabel"><span class="tn">Atlanteans</span><span class="tc">{$ms.life.orange}<small>/{lifeMax}</small></span></div>
			<div class="tokens">
				{#each $ms.lifeTok?.orange ?? [] as full, i}
					<button class="ltok" class:dep={!full} class:flip={flips[`lorange${i}`]}
						style="background-image:url({lifeArt('orange', full ? 'front' : 'back')})"
						on:click={() => toggleLife('orange', i)} title="Atlantean Life token — click to spend / restore"></button>
				{/each}
			</div>
		</div>
		<div class="hsec life blue">
			<div class="slabel"><span class="tn">Titans</span><span class="tc">{$ms.life.blue}<small>/{lifeMax}</small></span></div>
			<div class="tokens">
				{#each $ms.lifeTok?.blue ?? [] as full, i}
					<button class="ltok" class:dep={!full} class:flip={flips[`lblue${i}`]}
						style="background-image:url({lifeArt('blue', full ? 'front' : 'back')})"
						on:click={() => toggleLife('blue', i)} title="Titan Life token — click to spend / restore"></button>
				{/each}
			</div>
		</div>

		<!-- temporary manual minion spawns (auto-waves WIP) -->
		<div class="hsec">
			<div class="slabel"><span>Spawn minion</span></div>
			<div class="spawnrow">
				<button class="spbtn orange" class:on={spawnTeam === 'orange'} on:click={() => (spawnTeam = spawnTeam === 'orange' ? null : 'orange')}>Atlanteans ▾</button>
				<button class="spbtn blue" class:on={spawnTeam === 'blue'} on:click={() => (spawnTeam = spawnTeam === 'blue' ? null : 'blue')}>Titans ▾</button>
			</div>
			{#if spawnTeam}
				<div class="spmenu {spawnTeam}">
					{#each MINION_ROLES as role}
						<button class="sprole" on:click={() => armSpawn(spawnTeam, role)} title="Then click a hex to place">{role}</button>
					{/each}
				</div>
			{/if}
			{#if pendingSpawn}
				<div class="spawnhint {pendingSpawn.team}">
					<span>Tap a hex to place the {pendingSpawn.team} {pendingSpawn.role}</span>
					<button class="spcancel" on:click={() => (pendingSpawn = null)}>Cancel</button>
				</div>
			{/if}
		</div>

		<button class="tiebtn {$ms.tieBreaker}" on:click={flipTie} title="Flip the tie-breaker — the {teamName($ms.tieBreaker)} break ties">
			<span class="coin"><img src={tieArt($ms.tieBreaker)} class:flip={tieFlip} alt="" /></span>
			<span class="tietxt">Ties → {teamName($ms.tieBreaker)}</span>
		</button>

		<!-- active abilities: one fixed row per hero (so nothing below shifts), card-colour pips light up; tap a live row to read the card -->
		<div class="hsec fxlist">
			<div class="fxhd">Active abilities</div>
			{#each abilityRows as r (r.id)}
				<button class="mab" class:live={!!r.fx} style="--tint:{r.team === 'orange' ? '#ef7d22' : '#2f7fe6'}" disabled={!r.fx}
					on:click={() => { if (r.fx) cardLayer?.showCard(r.fx.hero, r.fx.idx, r.fx.pid, r.all); }} title={r.fx ? `Read ${r.fx.name}` : ''}>
					<span class="abn">{r.name}</span>
					<span class="abp">{#each FX_COLORS as [c, hex]}<i class:on={r.lit.has(c)} style="--pc:{hex}"></i>{/each}</span>
					<span class="abt">{r.fx ? FX_SHORT[effectLabel(r.fx, $ms.round, $ms.turn)] : '–'}</span>
				</button>
			{/each}
		</div>

		<!-- activity log fills the space between the tie-breaker and the controls; retractable -->
		<div class="logpanel" class:collapsed={!logOpen}>
			<div class="loghdr">
				<button class="loghead" on:click={() => (logOpen = !logOpen)} title={logOpen ? 'Hide activity' : 'Show activity'}>
					<span>Activity</span><span class="chev">{logOpen ? '▾' : '▸'}</span>
				</button>
				{#if iAmHost}
					<button class="undobtn" on:click={() => session.undo()} disabled={!$canUndo}
						title={$canUndo ? `Undo: ${log[log.length - 1]?.text ?? ''}` : 'Nothing to undo this turn'}>↶ Undo</button>
				{/if}
			</div>
			{#if logOpen}
				<div class="logbody" bind:this={logEl}>
					{#each log.slice(-40) as e (e.id)}
						<div class="logline" title={hhmm(e.at)}><b>{e.by}</b> {e.text}</div>
					{:else}
						<div class="logempty">No moves yet.</div>
					{/each}
				</div>
			{/if}
		</div>

		<!-- the control centre: view and board, behind one button -->
		<div class="viewctl">
			<button class="ctlbtn" on:click={() => (wheelOpen = true)} title="Control centre — recenter, turn, zoom, saved views and your effects">
				<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="3" /><path d="M12 1.5v4M12 18.5v4M1.5 12h4M18.5 12h4" /></svg>
				Controls
			</button>
		</div>
	</div>
	{/if}
	{/if}
</div>

<style>
	/* clip (not just hidden): a tucked hand extends past the bottom edge, and
	   overflow:hidden would still let focus/scrollIntoView scroll the whole view */
	.gamewrap.dsea { background: #6f9ab3; } /* the doodle retheme's flat sea */
	.gamewrap.paper { background: #cdb68f; } /* a retheme on paper (ink & wash) */
	.gamewrap.sea { background: #0b4f80; } /* island look: deep water behind everything (the phone bars sit outside the board) */
	.managepanel .act:disabled { cursor: default; opacity: .75; }
	.managepanel .act:disabled:not(.primary) { opacity: .4; }
	.gamewrap { position: fixed; inset: 0 env(safe-area-inset-right, 0px) 0 env(safe-area-inset-left, 0px); color: #f1f5f9; overflow: hidden; overflow: clip; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
	/* ocean backdrop — deep water with layered swells + moving caustics so the hex island reads as floating on sea */
	.ocean { position: absolute; inset: 0;
		background:
			radial-gradient(60% 45% at 78% 12%, rgba(52, 128, 160, 0.35), transparent 60%),
			radial-gradient(70% 60% at 20% 88%, rgba(20, 70, 110, 0.4), transparent 62%),
			radial-gradient(140% 120% at 50% -15%, #1a4a63 0%, #0c3247 38%, #071f30 70%, #04121d 100%);
	}

	.viewctl { display: flex; gap: 5px; margin-top: auto; padding-top: 4px; }
	.ctlbtn { flex: 1; display: inline-flex; align-items: center; justify-content: center; gap: 8px; height: 2.4rem; border-radius: 9px; cursor: pointer; font: inherit; font-size: 0.95rem; letter-spacing: 0.06em;
		color: #1c1408; background: linear-gradient(180deg, #f3dca0 0%, #d8b36a 55%, #b98e42 100%); border: 1px solid #fff1c8; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4); }
	.ctlbtn:hover { filter: brightness(1.06); }
	.ctlbtn svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; }
	.ctlbtn.mctl { width: 100%; height: 40px; }
	/* exit sits left of the map name */
	.mapline { display: flex; align-items: center; gap: 6px; }
	.hud .mapline .mapname { flex: 1; min-width: 0; font-size: 0.95rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.exitbtn { flex: none; width: 1.6rem; height: 1.6rem; }
	.exitbtn { border-radius: 7px; cursor: pointer; font-size: 0.9rem; line-height: 1; padding: 0; color: #fca5a5; background: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.4); }
	.exitbtn:hover { background: rgba(80, 20, 24, 0.7); }

	.modal-scrim { position: fixed; inset: 0; z-index: 20; display: grid; place-items: center; background: rgba(3, 8, 14, 0.6); }
	.modal { width: min(360px, 90vw); background: rgba(12, 18, 32, 0.92); border: 1px solid rgba(255, 255, 255, 0.14); border-radius: 16px; padding: 20px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6); }
	.modal h3 { font-family: 'Modesto Poster', serif; font-size: 1.4rem; margin: 0 0 6px; }
	.piedefeat:disabled { opacity: .55; cursor: default; }
	.piedefeat { display: inline-flex; align-items: center; gap: 4px; border: 1px solid rgba(240, 200, 120, 0.6); background: linear-gradient(180deg, #e2a64a, #b8781f); color: #1a1206; border-radius: 999px; padding: 4px 12px; font-weight: 700; cursor: pointer; font-size: 0.76rem; }
	.piedefeat:hover { filter: brightness(1.1); }
	.zc { margin-left: 6px; font-size: 0.8rem; letter-spacing: 0.04em; color: #94a3b8; white-space: nowrap; }
	.zc b { font-weight: 700; padding: 0 2px; } .zc .o { color: #ffb27a; } .zc .b { color: #8cc0ff; }
	.placehint.stray { border-color: rgba(255, 243, 168, 0.75); color: #fff6c8; }
	.placehint.defeat { border-color: rgba(239, 68, 68, 0.6); color: #ffc9c2; }
	.lane { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 6px; margin-top: 6px; font-size: 0.72rem; color: #d7c79c; }
	.lane .bz { white-space: nowrap; }
	.pushes { display: flex; gap: 4px; }
	.pushb { font: inherit; font-size: 0.64rem; padding: 2px 7px; border-radius: 999px; cursor: pointer; background: transparent; color: #e5e7eb; border: 1px solid rgba(255, 255, 255, 0.2); white-space: nowrap; }
	.pushb.orange { border-color: rgba(239, 125, 34, 0.6); } .pushb.blue { border-color: rgba(47, 127, 230, 0.6); }
	.pushb.arm { background: rgba(220, 60, 60, 0.35); border-color: rgba(239, 68, 68, 0.8); color: #fff; }
	.pietool.confirm { gap: 8px; }
	.pienote { display: block; font-size: .68rem; font-weight: 600; color: #94a3b8; text-transform: none; }
	.pietxt.nc { text-transform: none; } .pietxt.nc b { font-weight: inherit; }
	.rw { display: inline-flex; align-items: center; gap: 3px; font-size: 0.82rem; color: #f6ead2; white-space: nowrap; }
	.rw b { font-weight: normal; } .rw i { font-style: normal; color: #8592a6; margin: 0 2px; }
	.rw .lt { width: 18px; height: 18px; object-fit: contain; }
	.gc.sm { width: 14px; height: 14px; vertical-align: -2px; margin-right: 2px; }
	.piex { border: none; background: transparent; color: #9aa4b2; cursor: pointer; font-size: 0.85rem; padding: 2px 4px; }
	.piex:hover { color: #fff; }
	.placehint.atk { border-color: rgba(239, 68, 68, 0.6); flex-wrap: wrap; justify-content: center; }
	.spcancel.red { border-color: rgba(239, 68, 68, 0.7); color: #ffb4b4; }
	.spcancel:disabled { opacity: .45; cursor: default; }
	.placehint.clr { border-color: rgba(255, 90, 77, 0.6); }
	/* under attack: a centred emblem (see the markup) */
	.akmods { color: #ffb4a8; } .akmods.up { color: #9ff0b8; }
	/* the forced-discard notice: the same emblem, smaller and amber (red for "or die"), no burst */
	.atkask.fd .akwrap { transform: scale(.82); }
	.atkask.fd .akseal { background: radial-gradient(circle at 50% 35%, #e0902f, #6a3a06 75%); }
	.atkask.fd.die .akseal { background: radial-gradient(circle at 50% 35%, #d23a26, #6a0d06 75%); }
	.atkask.fd .akseal svg { width: 30px; height: 30px; fill: none; stroke: #fff3d6; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
	.atkask.fd .aktitle { color: #ffd9a8; }
	.atkask { position: absolute; inset: 0; z-index: 12; display: grid; place-items: center; pointer-events: none; animation: akout .7s ease 5s forwards; }
	/* the notice says its piece, then gets out of the way (the choice stays on the action button) */
	@keyframes akout { to { opacity: 0; } } /* opacity only: with visibility in it the whole fade ran on the main thread (it leaves the page at 5.8 s anyway) */
	.akwrap { position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 18px 34px 16px; color: #ffe9e2; animation: akin .4s cubic-bezier(.2, 1.3, .3, 1) both; }
	.gamewrap:not(.mob) .akwrap { zoom: var(--uis, 1); }
	.akburst { position: absolute; left: 50%; top: 52px; width: 300px; height: 300px; margin: -150px 0 0 -150px; border-radius: 50%; opacity: 0.5;
		background: repeating-conic-gradient(from 0deg, rgba(255, 70, 40, 0.5) 0 4deg, transparent 4deg 15deg);
		-webkit-mask-image: radial-gradient(closest-side, #000 30%, transparent 100%); mask-image: radial-gradient(closest-side, #000 30%, transparent 100%); animation: akspin 24s linear infinite; }
	.akglow { position: absolute; left: 50%; top: 52px; width: 240px; height: 240px; margin: -120px 0 0 -120px; border-radius: 50%; background: radial-gradient(closest-side, rgba(200, 30, 20, 0.6), transparent); animation: akbreathe 1.4s ease-in-out infinite; }
	.akrow { position: relative; display: flex; align-items: center; }
	.akface { width: 74px; height: 74px; border-radius: 50%; background-repeat: no-repeat; background-color: #0b101a; }
	.akface.foe { box-shadow: 0 0 0 3px var(--ec), 0 0 0 5px #1a0503, 0 0 22px 6px rgba(255, 50, 30, 0.6); animation: akfoe .45s cubic-bezier(.2, 1.2, .3, 1) both; }
	.akface.me { box-shadow: 0 0 0 3px var(--mc), 0 0 0 5px #1a0503; filter: saturate(0.85) brightness(0.9); animation: akme .45s cubic-bezier(.2, 1.2, .3, 1) both; }
	.akseal { position: relative; z-index: 1; width: 60px; height: 60px; margin: 0 -12px; border-radius: 50%; display: grid; place-items: center;
		background: radial-gradient(circle at 50% 35%, #d23a26, #6a0d06 75%); box-shadow: 0 0 0 3px #d8b36a, 0 0 0 5px #2a0605, 0 6px 16px rgba(0, 0, 0, 0.7); animation: akslam .5s cubic-bezier(.2, 1.6, .3, 1) .12s both; }
	.akseal img { width: 40px; height: 40px; object-fit: contain; filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.6)); }
	.aktitle { display: flex; align-items: center; gap: 10px; margin-top: 10px; font-size: 22px; line-height: 1; letter-spacing: 0.22em; text-transform: uppercase; white-space: nowrap;
		color: #ffcf8a; text-shadow: 0 0 14px rgba(255, 60, 30, 0.9), 0 2px 0 #3a0703; }
	.aktitle i { width: 40px; height: 2px; background: linear-gradient(90deg, transparent, #d8b36a); }
	.aktitle i:last-child { transform: scaleX(-1); }
	.akwho { display: inline-flex; align-items: baseline; gap: 8px; white-space: nowrap; text-shadow: 0 2px 8px #000; }
	.akwho b { font-weight: normal; font-size: 18px; color: #fff; }
	.akwho em { font-style: normal; font-size: 12px; color: #ffc2b4; }
	.akhint { padding: 3px 12px; border-radius: 999px; font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; white-space: nowrap; color: #ffe0b0; background: rgba(40, 6, 4, 0.85); border: 1px solid rgba(255, 120, 90, 0.6); }
	@keyframes akin { from { opacity: 0; transform: scale(1.3); } to { opacity: 1; transform: none; } }
	@keyframes akfoe { from { transform: translateX(-60px); opacity: 0; } }
	@keyframes akme { from { transform: translateX(60px); opacity: 0; } }
	@keyframes akslam { from { transform: scale(2.2); opacity: 0; } }
	@keyframes akspin { to { transform: rotate(360deg); } }
	@keyframes akbreathe { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }
	@media (prefers-reduced-motion: reduce) { .akglow, .akburst { animation: none; } }
	.pieimm { font-size: 0.76rem; color: #2a2f38; padding: 4px 13px; border-radius: 999px; white-space: nowrap; letter-spacing: .04em; text-shadow: 0 1px 0 rgba(255,255,255,.6);
		background: linear-gradient(180deg, #ffffff, #d4d9df 48%, #a3acb7); border: 2px solid #d9a845; box-shadow: 0 0 0 1px #6b4a10, 0 2px 6px rgba(0,0,0,.45), inset 0 1px 0 #fff; }
	/* minion battle removal: a bigger panel at the top, in the losing team's colour */
	.battlebox { position: absolute; top: 12px; left: 50%; transform: translateX(-50%); z-index: 9; min-width: 380px; max-width: 92vw; box-sizing: border-box;
		display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 10px 18px 12px; border-radius: 14px; text-align: center; color: #f6ead2;
		background: linear-gradient(180deg, color-mix(in srgb, var(--lc) 30%, rgba(11, 16, 26, .95)), rgba(11, 16, 26, .95)); border: 2px solid var(--lc);
		box-shadow: 0 0 26px color-mix(in srgb, var(--lc) 45%, transparent), 0 10px 28px rgba(0, 0, 0, .55); animation: bbIn .35s cubic-bezier(.3, 1.4, .5, 1) backwards, bbGlow 2s ease-in-out .4s infinite; }
	@keyframes bbIn { from { opacity: 0; transform: translateX(-50%) translateY(-14px) scale(.9); } to { opacity: 1; transform: translateX(-50%); } }
	@keyframes bbGlow { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.battlebox b { font-weight: normal; } .battlebox .to { color: #ffb27a; } .battlebox .tb { color: #8cc0ff; }
	.bbhead { font-size: .72rem; letter-spacing: .2em; text-transform: uppercase; color: #d9c79a; }
	.bbmain { display: flex; align-items: center; gap: 10px; font-size: 1.3rem; }
	.bbmain .lt { color: var(--lt); } .bbmain .n { color: #fff; font-size: 1.15em; }
	.bbpips { display: flex; gap: 4px; }
	.bbpips i { width: 12px; height: 12px; border-radius: 50%; background: var(--lt); box-shadow: 0 0 8px var(--lc); }
	.bbsub { font-size: .78rem; color: #cbd5e1; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; justify-content: center; }
	/* taps go through the panel to the board (only its buttons take them) */
	.battlebox { pointer-events: none; } .battlebox :is(button) { pointer-events: auto; }
	.bbx { position: absolute; top: 4px; right: 6px; width: 26px; height: 26px; border-radius: 50%; font: inherit; font-size: .8rem; line-height: 1; cursor: pointer; color: #f6ead2; background: rgba(11, 16, 26, .6); border: 1px solid var(--lt); }
	.bbpill { position: absolute; top: 12px; left: 50%; transform: translateX(-50%); z-index: 9; font: inherit; font-size: .82rem; padding: 5px 14px; border-radius: 999px; cursor: pointer; white-space: nowrap; color: #f6ead2;
		background: linear-gradient(180deg, color-mix(in srgb, var(--lc) 35%, rgba(11, 16, 26, .95)), rgba(11, 16, 26, .95)); border: 2px solid var(--lc); }
	.bbpill b { font-weight: normal; color: var(--lt); }
	.gamewrap.h2 .bbpill { top: calc(176px * var(--uis, 1)); z-index: 10; }
	.gamewrap.mob .bbpill { top: 118px; }
	.gamewrap.land .bbpill { top: 62px; left: calc(var(--lw) + (100% - var(--lw) - var(--rw)) / 2); }
	/* phones: a compact panel, and the piece toolbar (For the battle) below it and above it */
	.gamewrap.mob .battlebox { gap: 2px; padding: 6px 34px 8px 10px; }
	.gamewrap.mob .battlebox .bbhead { font-size: .6rem; letter-spacing: .12em; }
	.gamewrap.mob .battlebox .bbsub { font-size: .7rem; gap: 6px; }
	.gamewrap.mob.bbon .pietool { top: 226px; z-index: 11; }
	.gamewrap.land.bbon .pietool { top: 150px; }
	.bbauto { font: inherit; font-size: .74rem; padding: 3px 12px; border-radius: 999px; cursor: pointer; color: #fff; background: color-mix(in srgb, var(--lc) 55%, transparent); border: 1px solid var(--lt); }
	.placehint.lifeout { top: auto; bottom: 120px; border-color: rgba(240, 200, 120, .8); }
	button.placehint.won { font: inherit; cursor: pointer; }
	.placehint.won { padding: 8px 20px; font-size: 1rem; border-color: rgba(240, 200, 120, 0.9); color: #ffe7a8; box-shadow: 0 0 30px rgba(240, 200, 120, .35), 0 8px 24px rgba(0,0,0,.5); }
	.spcancel.go { background: linear-gradient(180deg, #e2a64a, #b8781f); color: #1a1206; border-color: #fbe7b0; }
	/* Remove menu: one button per reason, the plain Remove last */
	.ropts { display: flex; flex-direction: column; gap: 6px; margin: 4px 0 14px; }
	.ropt { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; padding: 9px 12px; border-radius: 10px; cursor: pointer; text-align: left; font: inherit;
		color: #f6ead2; background: rgba(199, 154, 78, 0.16); border: 1px solid rgba(199, 154, 78, 0.5); }
	.ropt:hover { background: rgba(199, 154, 78, 0.3); }
	.ropt b { font-weight: normal; font-size: 0.95rem; }
	.ropt small { font-size: 0.7rem; color: #cbb488; }
	.ropt.plain { color: #ffb4b4; background: rgba(220, 60, 60, 0.16); border-color: rgba(239, 68, 68, 0.45); }
	.ropt.plain:hover { background: rgba(220, 60, 60, 0.3); }
	.rnone { font-size: 0.8rem; color: #93a3b8; }
	.modal p { margin: 0 0 16px; color: #cbd5e1; font-size: 0.9rem; line-height: 1.45; }
	.mrow { display: flex; gap: 10px; justify-content: flex-end; }
	.mcancel, .mleave { border-radius: 10px; padding: 0.5rem 1.1rem; cursor: pointer; font-weight: 700; border: 1px solid transparent; }
	.mcancel { background: rgba(255, 255, 255, 0.08); border-color: rgba(255, 255, 255, 0.16); color: #e5e7eb; }
	.mcancel:hover { background: rgba(255, 255, 255, 0.16); }
	.mleave { background: #dc2626; color: #fff; }
	.mleave:hover { background: #ef4444; }

	/* room / connection cluster, tucked in the top-left corner */
	/* in-game manage menu */
	.managebtn { width: 100%; display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 6px 10px; border-radius: 9px; cursor: pointer;
		background: rgba(199, 154, 78, 0.12); border: 1px solid rgba(199, 154, 78, 0.4); color: #e8dcc0; font-weight: 700; font-size: 0.76rem; }
	.managebtn:hover { background: rgba(199, 154, 78, 0.24); }
	.managebtn.alert { border-color: rgba(239, 125, 34, 0.8); box-shadow: 0 0 12px rgba(239, 125, 34, 0.4); }
	.reqbadge { min-width: 1.05rem; height: 1.05rem; padding: 0 4px; border-radius: 999px; background: #ef7d22; color: #1a0f06; font-size: 0.62rem; font-weight: 900; display: grid; place-items: center; }
	.managepanel { width: min(460px, 94vw); max-height: 88vh; overflow-y: auto; color: #e5e7eb; background: rgba(11, 16, 26, 0.96); border: 1px solid rgba(199, 154, 78, 0.5); border-radius: 16px; padding: 16px 18px; box-shadow: 0 24px 70px rgba(0, 0, 0, 0.7); }
	.mphead { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
	.mphead h3 { font-family: 'Modesto Poster', serif; font-size: 1.3rem; margin: 0; }
	.mphead .ix { background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.16); color: #cbd5e1; border-radius: 7px; width: 1.8rem; height: 1.8rem; cursor: pointer; }
	.mpsec { margin-top: 12px; }
	.mplbl { font-size: 0.62rem; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 800; color: #b8a06a; margin-bottom: 6px; display: flex; gap: 6px; align-items: center; }
	.mplbl .ct { color: #f1f5f9; background: rgba(255, 255, 255, 0.08); border-radius: 5px; padding: 0 6px; }
	.mprow { display: flex; align-items: center; gap: 10px; padding: 7px 9px; border-radius: 10px; background: rgba(12, 18, 32, 0.5); border: 1px solid rgba(255, 255, 255, 0.08); border-left: 3px solid var(--tint, rgba(255,255,255,.12)); margin-bottom: 5px; }
	.mprow.req { border-left-color: #ef7d22; background: rgba(239, 125, 34, 0.1); }
	.mpseatno { width: 1.4rem; height: 1.4rem; flex: none; display: grid; place-items: center; border-radius: 6px; background: rgba(255, 255, 255, 0.08); font-weight: 800; font-size: 0.78rem; color: #cbd5e1; }
	.mpname { flex: 1; min-width: 0; display: flex; flex-direction: column; line-height: 1.15; font-family: 'Modesto Poster', serif; font-size: 0.98rem; color: #f6ead2; }
	.mpname em { font-style: normal; font-size: 0.58rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; color: #8b9bb0; }
	.mpname em.away { color: #f0a35a; }
	.mphero { font-size: 0.66rem; color: #93a3b8; }
	.mpacts { display: flex; gap: 6px; flex: none; }
	.mpspecs { display: flex; flex-wrap: wrap; gap: 6px; }
	.mpspec { display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border-radius: 999px; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12); font-size: 0.78rem; }
	.specx { background: none; border: none; color: #fca5a5; cursor: pointer; padding: 0; font-size: 0.78rem; }
	.reqpending { font-size: 0.72rem; font-weight: 700; color: #f0c98a; }
	.mphint { font-size: 0.72rem; color: #93a3b8; margin: 12px 0 0; }
	.empty-note { color: #64748b; font-size: 0.8rem; }
	.managepanel .act { border: 1px solid rgba(255, 255, 255, 0.2); background: rgba(255, 255, 255, 0.08); color: #e5e7eb; border-radius: 8px; padding: 5px 12px; font-weight: 700; cursor: pointer; font-size: 0.8rem; }
	.managepanel .act.sm { padding: 4px 10px; font-size: 0.76rem; }
	.managepanel .act.primary { background: #ef7d22; color: #1a0f06; border-color: transparent; }
	.managepanel .act.danger { background: rgba(220, 60, 60, 0.25); border-color: rgba(220, 60, 60, 0.5); color: #ffb4b4; }
	.managepanel .act.ghost { background: transparent; }

	.roomline { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: -2px 2px 0; }
	.rc { color: #94a3b8; font-size: 0.72rem; letter-spacing: 0.04em; }
	.rc b { color: #e2e8f0; font-family: 'Modesto Poster', serif; font-weight: normal; letter-spacing: 0.1em; font-size: 0.86rem; }
	.conn { display: inline-flex; align-items: center; gap: 5px; font-size: 0.7rem; font-weight: 600; color: #94a3b8; }
	.conn .cdot { width: 0.5rem; height: 0.5rem; border-radius: 50%; background: #64748b; }
	.conn.connected { color: #6ee7b7; } .conn.connected .cdot { background: #22c55e; box-shadow: 0 0 7px rgba(34, 197, 94, 0.7); }
	.conn.connecting .cdot, .conn.reconnecting .cdot { background: #fbbf24; }
	.conn.reconnecting, .conn.connecting { color: #fcd34d; }
	.conn.closed { color: #fca5a5; } .conn.closed .cdot { background: #ef4444; }

	/* left-side HUD panel — tightened */
	.hud { position: absolute; top: 12px; left: 12px; bottom: 12px; z-index: 6; width: 204px; display: flex; flex-direction: column; gap: 6px;
		overflow-y: auto; background: rgba(9, 13, 22, 0.74); border: 1px solid rgba(199, 154, 78, 0.4);
		border-radius: 12px; padding: 9px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5), inset 0 0 26px rgba(199, 154, 78, 0.06); }
	/* zoomed as a whole; its insets are design px, so the real-px dash is divided back */
	.gamewrap:not(.mob) .hud { zoom: var(--uis, 1); }
	.gamewrap.dashfull .hud { bottom: calc(22px + var(--dh, 70px) / var(--uis, 1)); }
	.gamewrap:not(.mob) :is(.modal, .managepanel, .pietool, .placehint, .battlebox) { zoom: var(--uis, 1); }
	.hud .mapname { font-family: 'Modesto Poster', serif; font-size: 1.02rem; letter-spacing: 0.03em; color: #f6ead2; text-align: center; }

	.fxlist { gap: 3px; }
	.fxhd { font-size: 0.56rem; letter-spacing: 0.1em; text-transform: uppercase; color: #b8a06a; margin-bottom: 1px; }
		.fxlist .mab { margin-top: 0; }
	.mab.live:hover { background: rgba(255, 255, 255, 0.12); }
	.hsec { display: flex; flex-direction: column; gap: 4px; padding: 6px 8px; border-radius: 9px;
		background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.08); }
	.hsec.rt { gap: 4px; }
	.rline { display: flex; align-items: center; justify-content: center; gap: 4px; }
	.rline .rv { font-weight: 700; font-size: 0.82rem; font-variant-numeric: tabular-nums; white-space: nowrap; }
	.hsec.life.orange { border-left: 3px solid #ef7d22; } .hsec.life.blue { border-left: 3px solid #2f7fe6; }

	.slabel { display: flex; align-items: baseline; justify-content: space-between; gap: 6px;
		font-size: 0.68rem; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700; color: #93a3b8; }
	.slabel .cnt { color: #f1f5f9; font-size: 0.85rem; font-variant-numeric: tabular-nums; }
	.slabel .tn { font-family: 'Modesto Poster', serif; font-size: 0.9rem; letter-spacing: 0.02em; text-transform: none; }
	.orange .tn { color: #ef9a5a; } .blue .tn { color: #6ea8f0; }
	.slabel .tc { font-weight: 800; font-variant-numeric: tabular-nums; font-size: 0.9rem; color: #f1f5f9; }
	.slabel .tc small { color: #94a3b8; font-weight: 600; font-size: 0.7rem; }

	.tokens { display: flex; gap: 2px; flex-wrap: wrap; } /* 5 life tokens per row via 30px token + panel width */
	.ltok { width: 30px; height: 29px; padding: 0; border: none; background: transparent no-repeat center / contain; cursor: pointer;
		perspective: 80px; filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.55)); transition: transform 0.1s, filter 0.15s, opacity 0.15s; }
	.ltok:hover { transform: translateY(-2px) scale(1.1); }
	.ltok.dep { opacity: 0.85; filter: grayscale(0.35) brightness(0.72) drop-shadow(0 1px 3px rgba(0, 0, 0, 0.4)); }
	.ltok.dep:hover { opacity: 1; filter: grayscale(0.15) brightness(0.9); }
	.ltok.flip { animation: coinflip 0.45s ease-in-out; }

	.wtoks { display: flex; gap: 2px; flex-wrap: wrap; } /* 7 wave tokens per row via 20px token + panel width */
	.wtok { width: 20px; height: 20px; padding: 0; border: none; border-radius: 50%; cursor: pointer;
		background: rgba(0, 0, 0, 0.35) no-repeat center / 88%; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.15);
		filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.5)); transition: transform 0.1s, filter 0.15s, opacity 0.15s; }
	.wtok:hover { transform: translateY(-2px) scale(1.12); }
	.wtok.dep { opacity: 0.55; filter: grayscale(0.9) brightness(0.5); }
	.wtok.dep:hover { opacity: 0.8; filter: grayscale(0.5) brightness(0.7); }
	.wtok.flip { animation: coinflip 0.45s ease-in-out; }

	.tiebtn { display: flex; align-items: center; justify-content: center; gap: 6px; width: 100%; border: 1px solid rgba(255, 255, 255, 0.16);
		background: rgba(255, 255, 255, 0.05); border-radius: 9px; padding: 4px 8px; color: #e5e7eb; cursor: pointer; font-size: 0.76rem; font-weight: 600; }
	.tiebtn .tietxt { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.tiebtn .coin { width: 1.5rem; height: 1.5rem; perspective: 60px; flex: none; }
	.tiebtn .coin img { width: 100%; height: 100%; display: block; }
	.tiebtn .coin img.flip { animation: coinflip 0.45s ease-in-out; }
	@keyframes coinflip { 0% { transform: rotateY(0); } 100% { transform: rotateY(360deg); } }
	.tiebtn.orange { box-shadow: inset 0 0 14px rgba(239, 125, 34, 0.3); border-color: rgba(239, 125, 34, 0.4); }
	.tiebtn.blue { box-shadow: inset 0 0 14px rgba(47, 127, 230, 0.3); border-color: rgba(47, 127, 230, 0.4); }

	/* minion spawn controls */
	.spawnrow { display: flex; gap: 5px; }
	.spbtn { flex: 1; min-width: 0; white-space: nowrap; border-radius: 8px; padding: 4px 4px; font-size: 0.7rem; font-weight: 700; cursor: pointer; color: #f1f5f9; border: 1px solid transparent; }
	.spbtn.orange { background: rgba(239, 125, 34, 0.18); border-color: rgba(239, 125, 34, 0.5); }
	.spbtn.orange.on, .spbtn.orange:hover { background: rgba(239, 125, 34, 0.34); }
	.spbtn.blue { background: rgba(47, 127, 230, 0.18); border-color: rgba(47, 127, 230, 0.5); }
	.spbtn.blue.on, .spbtn.blue:hover { background: rgba(47, 127, 230, 0.34); }
	.spmenu { display: flex; gap: 4px; margin-top: 5px; }
	.sprole { flex: 1; text-transform: capitalize; border-radius: 7px; padding: 4px 2px; font-size: 0.68rem; font-weight: 700; cursor: pointer;
		color: #e5e7eb; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.18); }
	.sprole:hover { background: rgba(255, 255, 255, 0.18); }
	.spmenu.orange .sprole:hover { background: rgba(239, 125, 34, 0.3); }
	.spmenu.blue .sprole:hover { background: rgba(47, 127, 230, 0.3); }
	.spawnhint { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 5px; padding: 5px 8px; border-radius: 8px;
		font-size: 0.68rem; font-weight: 700; color: #f1f5f9; text-transform: capitalize; animation: hintpulse 1.4s ease-in-out infinite; }
	.spawnhint.orange { background: rgba(239, 125, 34, 0.22); border: 1px solid rgba(239, 125, 34, 0.55); }
	.spawnhint.blue { background: rgba(47, 127, 230, 0.22); border: 1px solid rgba(47, 127, 230, 0.55); }
	.spcancel { flex: none; border-radius: 6px; padding: 2px 7px; font-size: 0.66rem; font-weight: 700; cursor: pointer; text-transform: none;
		color: #e5e7eb; background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.22); }
	.spcancel:hover { background: rgba(255, 255, 255, 0.2); }
	@keyframes hintpulse { 0%, 100% { opacity: 0.85; } 50% { opacity: 1; } }

	/* floating delete toolbar for a selected minion/token */
	.pietool { position: absolute; top: 14px; left: 50%; transform: translateX(-50%); z-index: 8; display: flex; align-items: center; gap: 10px;
		padding: 6px 8px 6px 12px; border-radius: 999px; background: rgba(9, 13, 22, 0.9);
		border: 1px solid rgba(255, 255, 255, 0.18); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.5); }
	/* desktop: floats right above the selected piece */
	.pietool.anchored { position: fixed; transform: translate(-50%, -100%); padding: 4px 6px 4px 10px; gap: 7px; }
	.pietool.anchored::after { content: ''; position: absolute; left: 50%; bottom: -6px; width: 10px; height: 10px; transform: translateX(-50%) rotate(45deg);
		background: rgba(9, 13, 22, 0.9); border-right: 1px solid rgba(255, 255, 255, 0.18); border-bottom: 1px solid rgba(255, 255, 255, 0.18); }
	.pieflip { border: 1px solid rgba(240, 200, 120, 0.55); background: rgba(199, 154, 78, 0.24); color: #f6e3b4; border-radius: 999px; padding: 4px 12px; font-weight: 700; cursor: pointer; font-size: 0.76rem; }
	.pieflip:hover { background: rgba(199, 154, 78, 0.4); }
	.placehint { position: absolute; top: 14px; left: 50%; transform: translateX(-50%); z-index: 9; display: flex; align-items: center; gap: 10px; padding: 6px 8px 6px 14px; border-radius: 999px;
		background: rgba(11, 16, 26, 0.9); border: 1px solid rgba(240, 200, 120, 0.5); color: #f0dcae; font-size: 0.8rem; box-shadow: 0 8px 24px rgba(0,0,0,.5); }
	.pietxt { font-size: 0.78rem; font-weight: 700; color: #e5e7eb; text-transform: capitalize; }
	.piedel { border: 1px solid rgba(239, 68, 68, 0.5); background: rgba(220, 60, 60, 0.28); color: #ffb4b4; border-radius: 999px; padding: 4px 12px; font-weight: 700; cursor: pointer; font-size: 0.76rem; }
	.piedel:hover { background: rgba(220, 60, 60, 0.45); }

	/* activity log lives inside the HUD, filling the gap above the controls; retractable */
	.logpanel { flex: 1; min-height: 56px; display: flex; flex-direction: column; overflow: hidden;
		border-radius: 9px; background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.08); }
	.logpanel.collapsed { flex: none; min-height: 0; }
	.loghdr { display: flex; align-items: stretch; }
	.loghead { display: flex; align-items: center; justify-content: space-between; flex: 1; border: none; cursor: pointer;
		padding: 5px 8px; background: rgba(255, 255, 255, 0.04); color: #93a3b8; font-weight: 700; font-size: 0.66rem; letter-spacing: 0.1em; text-transform: uppercase; }
	.loghead:hover { background: rgba(255, 255, 255, 0.08); }
	.undobtn { flex: none; border: none; border-left: 1px solid rgba(255, 255, 255, 0.08); cursor: pointer; padding: 5px 9px;
		background: rgba(199, 154, 78, 0.16); color: #f0dcae; font-weight: 800; font-size: 0.66rem; letter-spacing: 0.04em; }
	.undobtn:hover:not(:disabled) { background: rgba(199, 154, 78, 0.3); }
	.undobtn:disabled { opacity: 0.35; cursor: not-allowed; color: #93a3b8; background: rgba(255, 255, 255, 0.03); }
	.loghead .chev { letter-spacing: 0; }
	.logbody { flex: 1; overflow-y: auto; padding: 5px 8px; display: flex; flex-direction: column; gap: 3px; }
	.logline { font-size: 0.72rem; color: #cbd5e1; line-height: 1.3; }
	.logline b { color: #f1f5f9; }
	.logempty { font-size: 0.72rem; color: #64748b; }

	/* ═══════════ phone layout (≤760px wide) ═══════════ */
	/* ── the last Life token: a dramatic pause before the host ends the game ── */
	.lifeout { position: fixed; inset: 0; z-index: 72; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: clamp(8px, 1.6vh, 16px); color: #f5f1e8; text-align: center;
		background: radial-gradient(60% 55% at 50% 45%, rgba(60, 6, 4, 0.82), rgba(4, 2, 6, 0.94) 70%); animation: loin .5s ease-out both; }
	@keyframes loin { from { opacity: 0; } }
	.lo-vig { position: absolute; inset: 0; pointer-events: none; box-shadow: inset 0 0 160px 40px rgba(150, 10, 0, 0.55); animation: lobeat 1.6s ease-in-out infinite; }
	@keyframes lobeat { 0%, 100% { opacity: .55; } 12% { opacity: 1; } 24% { opacity: .6; } 36% { opacity: .9; } }
	.lo-core { position: relative; width: clamp(130px, 24vh, 230px); aspect-ratio: 1; display: grid; place-items: center; }
	.lo-glow { position: absolute; inset: -30%; border-radius: 50%; background: radial-gradient(closest-side, rgba(255, 70, 40, 0.55), transparent); animation: lobeat 1.6s ease-in-out infinite; }
	.lo-ring { position: absolute; inset: -6%; border-radius: 50%; border: 2px solid rgba(255, 120, 90, 0.6); animation: loring 1.6s ease-out infinite; }
	@keyframes loring { from { transform: scale(.85); opacity: .9; } to { transform: scale(1.35); opacity: 0; } }
	.lo-tok { position: relative; width: 100%; height: 100%; object-fit: contain; filter: drop-shadow(0 10px 24px rgba(0, 0, 0, 0.8)); animation: loshake 2.4s ease-in-out .3s infinite; }
	@keyframes loshake { 0%, 70%, 100% { transform: rotate(0) scale(1); } 74% { transform: rotate(-4deg) scale(1.04); } 78% { transform: rotate(3deg) scale(1.02); } 82% { transform: rotate(-2deg); } 86% { transform: rotate(1deg); } }
	.lo-title { display: flex; align-items: center; gap: 16px; font-size: clamp(26px, 5.4vh, 54px); line-height: 1; letter-spacing: .12em; text-transform: uppercase; color: #ffd6c8; text-shadow: 0 0 18px rgba(255, 60, 30, 0.75), 0 3px 8px #000; animation: lotitle .8s cubic-bezier(.2, .9, .3, 1) .2s both; }
	.lo-title b { font-weight: 400; }
	.lo-title i { width: clamp(30px, 9vw, 120px); height: 2px; background: linear-gradient(90deg, transparent, #ff8a66); }
	.lo-title i:last-child { transform: scaleX(-1); }
	@keyframes lotitle { from { opacity: 0; transform: translateY(14px) scale(1.12); letter-spacing: .4em; } }
	.lo-sub { margin: 0; font-size: clamp(15px, 2.4vh, 22px); color: #e9d9d2; animation: lofade .6s ease-out .55s both; }
	.lo-win { margin: 0; font-size: clamp(13px, 2vh, 18px); letter-spacing: .08em; text-transform: uppercase; color: #bfa9a0; animation: lofade .6s ease-out .75s both; }
	@keyframes lofade { from { opacity: 0; transform: translateY(8px); } }
	.lifeout em { font-style: normal; } .lifeout .t-orange { color: #ffae6e; } .lifeout .t-blue { color: #8cc0ff; }
	.lo-btns { position: relative; display: flex; align-items: center; gap: 12px; margin-top: clamp(4px, 1vh, 10px); animation: lofade .6s ease-out .95s both; }
	.lo-btns button { height: 44px; padding: 0 22px; border-radius: 999px; font: inherit; font-size: 16px; letter-spacing: .06em; text-transform: uppercase; cursor: pointer; }
	.lo-no { color: #d8c8c0; background: rgba(20, 8, 8, 0.8); border: 1px solid rgba(255, 255, 255, 0.25); }
	.lo-yes { color: #fff; border: 1px solid rgba(255, 255, 255, 0.4); box-shadow: 0 0 24px rgba(255, 200, 120, 0.35); }
	.lo-yes.t-blue { color: #fff; background: linear-gradient(180deg, #4f97f2, #1d4f9a); } .lo-yes.t-orange { color: #fff; background: linear-gradient(180deg, #f39a4f, #a5490f); }
	.lo-wait { font-size: 14px; color: #bfa9a0; letter-spacing: .06em; }
	@media (prefers-reduced-motion: reduce) { .lifeout *, .lifeout { animation: none !important; } }
	/* ── the 2.0 HUD's top layer: design px, zoomed as one; only its children take clicks ── */
	.h2top { position: absolute; inset: 0; z-index: 9; zoom: var(--uis, 1); pointer-events: none; --brass: #d8b36a; --brass-hi: #f4dfa8; --line: rgba(216, 179, 106, 0.4); }
	.h2bar { position: absolute; top: 24px; left: 50%; transform: translateX(-50%); }
	.h2bar.ctop { top: 8px; }
	.h2top.ctop .h2corner { top: 8px; width: 50px; height: 50px; }
	.h2corner { position: absolute; top: 26px; width: 52px; height: 52px; border-radius: 14px; display: grid; place-items: center; padding: 0; cursor: pointer; pointer-events: auto; color: var(--brass-hi);
		background: linear-gradient(180deg, rgba(16, 44, 72, 0.97), rgba(6, 21, 38, 0.97)); border: 1px solid var(--line); box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45); box-sizing: border-box; }
	.h2corner svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
	.h2corner.menu { left: 20px; } .h2corner.ctl { right: 20px; }
	.h2corner .cdot { position: absolute; right: 7px; top: 7px; width: 8px; height: 8px; border-radius: 50%; background: #f59e0b; }
	.h2corner .cdot.connected { background: #22c55e; } .h2corner .cdot.closed { background: #ef4444; }
	.h2badge { position: absolute; left: -6px; top: -6px; min-width: 18px; height: 18px; border-radius: 9px; display: grid; place-items: center; font-weight: 400; font-size: 11px; color: #fff; background: #dc2626; }
	.h2pills { position: absolute; z-index: 10; width: 0; height: 0; }
	/* four sides: the columns hug the token's left / right, centred on it; the rows sit above / below both the token
	   and the taller column (--half), so no two pills can meet */
	.pside { position: absolute; display: flex; gap: 6px; }
	.pside.left, .pside.right { flex-direction: column; top: 0; transform: translateY(-50%); }
	.pside.right { left: var(--r); align-items: flex-start; }
	.pside.left { right: var(--r); align-items: flex-end; }
	.pside.top, .pside.bottom { left: 0; flex-direction: row; }
	.pside.top { bottom: max(var(--r), var(--half)); transform: translateX(-50%); }
	.pside.bottom { top: max(var(--r), var(--half)); transform: translateX(-50%); }
	.pp { display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 13px; border-radius: 999px; font: inherit; font-size: 14px; line-height: 1; white-space: nowrap; cursor: pointer; pointer-events: auto;
		color: #f5f1e8; background: rgba(8, 22, 38, 0.95); border: 1px solid var(--line); box-shadow: 0 6px 14px rgba(0, 0, 0, 0.55); }
	.pp:hover:not(:disabled) { background: rgba(26, 52, 80, 0.97); }
	.pp:disabled { opacity: 0.5; cursor: default; }
	.pp.go { color: #1b1204; border-color: #8a6a2c; background: linear-gradient(180deg, var(--brass-hi), var(--brass)); }
	.pp.bad { color: #ffc9c2; border-color: rgba(229, 72, 77, 0.7); background: rgba(70, 16, 18, 0.95); }
	/* Move = teal · Defeat = red · Remove = violet */
	.pp.move { color: #c8fbf2; border-color: rgba(64, 214, 190, 0.75); background: rgba(10, 58, 56, 0.96); }
	.pp.force { color: #ffe2b8; border-color: rgba(240, 160, 70, 0.75); background: rgba(70, 36, 8, 0.96); }
	.pp.swap { color: #e3f0ff; border-color: rgba(140, 180, 255, 0.75); background: rgba(16, 36, 72, 0.96); }
	.pp.time { color: #ffd8f4; border-color: rgba(224, 64, 192, 0.8); background: rgba(58, 12, 50, 0.96); }
	.pp.rem { color: #e6d6ff; border-color: rgba(166, 120, 236, 0.75); background: rgba(44, 24, 78, 0.96); }
	.pp.x { width: 32px; padding: 0; justify-content: center; color: #bccbd9; }
	.pp.imm { cursor: default; color: #2a2f38; letter-spacing: .04em; text-shadow: 0 1px 0 rgba(255,255,255,.6); background: linear-gradient(180deg, #ffffff, #d4d9df 48%, #a3acb7); border: 2px solid #d9a845; box-shadow: 0 0 0 1px #6b4a10, 0 2px 6px rgba(0,0,0,.45), inset 0 1px 0 #fff; }
	.h2top .gc { display: inline-block; width: 16px; height: 16px; background: var(--coin-img) center / contain no-repeat; }
	.pname.low { top: calc(max(var(--r), var(--half)) + 40px); }
	.pname { position: absolute; left: 0; top: calc(var(--r) + 46px); transform: translateX(-50%); padding: 3px 10px; border-radius: 999px; font-size: 12px; white-space: nowrap; background: rgba(6, 21, 38, 0.92); text-transform: capitalize; }
	.h2conf { position: absolute; z-index: 10; transform: translate(-50%, -100%); display: flex; align-items: center; gap: 8px; padding: 5px 5px 5px 12px; border-radius: 999px; white-space: nowrap; pointer-events: auto;
		background: rgba(8, 22, 38, 0.97); border: 1px solid var(--line); box-shadow: 0 8px 18px rgba(0, 0, 0, 0.6); font-size: 14px; color: #f5f1e8; }
	.h2conf .cn b { font-weight: 400; }
	.h2conf .gain { display: inline-flex; align-items: center; gap: 3px; color: #ffe7a1; } .h2conf .gain em { font-style: normal; font-size: 10px; color: #8a9fb3; }
	.h2conf .gain.loss { color: #ffb4a8; } .h2conf .gain img { width: 18px; height: 18px; }
	/* the prompts sit under the 2.0 top bar and its order row */
	.gamewrap.h2 .placehint, .gamewrap.h2 .battlebox { top: calc(176px * var(--uis, 1)); z-index: 10; }
	.boardarea { position: absolute; inset: 0; }
	.boardarea.mob { top: 116px; bottom: calc(106px + env(safe-area-inset-bottom, 0px)); }
	.boardarea.mob.p2 { top: 124px; bottom: calc(100px + env(safe-area-inset-bottom, 0px)); }
	/* a phone on its side: Others (left column) | the board | You (right column); see CardLayer's `.land` */
	/* full width (the side columns pad themselves past the notch); a column shelved = 0 wide */
	.gamewrap.land { left: 0; right: 0; --sl: env(safe-area-inset-left, 0px); --sr: env(safe-area-inset-right, 0px); --cl: calc(env(safe-area-inset-left, 0px) * 0.3); --cr: calc(env(safe-area-inset-right, 0px) * 0.3); --lwo: calc(clamp(150px, 21vw, 184px) + var(--sl)); --rwo: calc(clamp(178px, 24vw, 220px) + var(--sr)); --lw: var(--lwo); --rw: var(--rwo); }
	.gamewrap.land.notchl { --sr: var(--cr); } .gamewrap.land.notchr { --sl: var(--cl); }
	.gamewrap.land.lshut { --lw: 0px; } .gamewrap.land.rshut { --rw: 0px; }
	.lpills { position: absolute; inset: 0; pointer-events: none; z-index: 9; overflow: hidden; --line: rgba(201, 162, 90, 0.45); --brass: #c9a25a; --brass-hi: #ecd08e; }
	.lpills .pp { height: 30px; padding: 0 11px; font-size: 13px; }
	.lpills .pp.x { width: 30px; }
	.lpills .gc { display: inline-block; width: 15px; height: 15px; background: var(--coin-img) center / contain no-repeat; }
	.lpills .pname { top: calc(var(--r) + 42px); }
	.boardarea.mob.p2.land { top: 54px; bottom: 0; left: var(--lw); right: var(--rw); }
	.gamewrap.land .pietool, .gamewrap.land .placehint, .gamewrap.land .battlebox { top: 62px; left: calc(var(--lw) + (100% - var(--lw) - var(--rw)) / 2); max-width: calc(100% - var(--lw) - var(--rw) - 12px); width: auto; }
	.gamewrap.land .placehint.lifeout { top: auto; bottom: 12px; }
	/* phones: the attack emblem a size smaller */
	.gamewrap.mob .akface { width: 56px; height: 56px; }
	.gamewrap.mob .akseal { width: 48px; height: 48px; }
	.gamewrap.mob .aktitle { font-size: 18px; }
	.gamewrap.mob .pietool, .gamewrap.mob .placehint { top: 124px; max-width: 94vw; }
	.gamewrap.mob .pietool { top: 172px; }
	.gamewrap.mob .battlebox { top: 118px; min-width: 0; width: 94vw; padding: 6px 34px 8px 10px; } .gamewrap.mob .bbmain { font-size: 1rem; }
	/* phone toolbar: everything stays inside the pill — the label gives way first */
	.gamewrap.mob .pietool { gap: 6px; padding: 5px 6px 5px 10px; box-sizing: border-box; }
	.gamewrap.mob .pietxt { min-width: 0; flex: 1 1 auto; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-size: 0.72rem; }
	.gamewrap.mob .pieflip, .gamewrap.mob .piedel, .gamewrap.mob .piedefeat { flex: none; white-space: nowrap; padding: 4px 9px; font-size: 0.7rem; }
	.mtop { position: absolute; top: 0; left: 0; right: 0; height: 44px; z-index: 14; display: flex; align-items: center; gap: 2px; padding: 0 4px;
		background: rgba(9, 13, 22, 0.96); border-bottom: 1px solid rgba(199, 154, 78, 0.35); }
	.mib { flex: none; width: 29px; height: 30px; padding: 0; border-radius: 9px; display: grid; place-items: center; cursor: pointer; font-size: 17px; color: #f0dcae;
		background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.16); }
	.mib.tie img { width: 22px; height: 22px; }
	.mib.tie img.flip { animation: coinflip 0.45s ease; }
	.mpill { flex: none; height: 30px; display: flex; align-items: center; gap: 2px; padding: 0 4px; border-radius: 9px; cursor: pointer; font-size: 13px; color: #e5e7eb;
		background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.12); white-space: nowrap; }
	.mpill b { font-weight: normal; color: #fff; }
	/* fixed-width counters: one or two digits, nothing moves */
	.mpill .n2 { display: inline-block; min-width: 1.25em; text-align: center; font-variant-numeric: tabular-nums; }
	.mpill.rt { cursor: default; gap: 2px; }
	.mpill .wv { width: 18px; height: 18px; object-fit: contain; }
	.mpill.life img { width: 19px; height: 18px; }
	.mpill.life .lo { color: #ffb27a; } .mpill.life .lb { color: #8cc0ff; }
	.msp { flex: 1; }
	.goldctl { flex: none; display: flex; align-items: center; gap: 2px; }
	.gb { width: 19px; height: 30px; padding: 0; border-radius: 7px; cursor: pointer; font-size: 15px; line-height: 1; color: #f0dcae; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.16); }
	.mab { display: grid; grid-template-columns: 1fr auto 42px; align-items: center; gap: 6px; width: 100%; margin-top: 3px; padding: 3px 6px; border-radius: 6px; cursor: default;
		font-size: 11px; color: #9aa8bc; text-align: left; background: rgba(255, 255, 255, 0.03); border: none; border-left: 3px solid var(--tint); }
	.mab.live { cursor: zoom-in; color: #e5e7eb; background: rgba(255, 255, 255, 0.06); }
	.mab:disabled { opacity: 1; }
	.abn { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.abp { display: flex; gap: 3px; }
	.abp i { width: 7px; height: 7px; border-radius: 50%; background: var(--pc); opacity: 0.18; }
	.abp i.on { opacity: 1; box-shadow: 0 0 6px var(--pc); }
	.abt { text-align: right; font-size: 10px; color: #e8c173; }
	.mib.ult { flex: 1 1 0; min-width: 27px; width: auto; container-type: inline-size; font-size: 11px; letter-spacing: 0.06em; color: #8f7fae; background: rgba(120, 60, 190, 0.1); border-color: rgba(165, 110, 230, 0.25); overflow: visible; }
	.mib.ult { position: relative; }
	.mib.ult .ul-short { display: none; font-size: 8.5px; }
	@container (max-width: 58px) { .mib.ult .ul-long { display: none; } .mib.ult .ul-short { display: inline; } }
	.mib.ult .ulk { position: absolute; top: -5px; right: -4px; font-size: 8px; filter: grayscale(1); }
	/* ready to unlock: gold edge, pulsing — tap opens the unlock confirmation */
	.mib.ult.ready { color: #f6e3b4; background: rgba(120, 60, 190, 0.28); border-color: #f0c060; animation: ultrdy 1.3s ease-in-out infinite; }
	@keyframes ultrdy { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.mib.ult .ulk.rdy { filter: none; color: #f0c060; font-size: 10px; }
	/* unlocked: purple with the same breathing glow as the desktop dash */
	.mib.ult.on { color: #fff; background: linear-gradient(160deg, #9a5ce6, #5b2aa0); border-color: rgba(210, 175, 255, 0.85); text-shadow: 0 0 6px rgba(255, 255, 255, 0.6);
		animation: ultbtn 2.4s ease-in-out infinite; }
	@keyframes ultbtn { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.mpill.gold { background: rgba(199, 154, 78, 0.14); border-color: rgba(199, 154, 78, 0.45); padding-left: 3px; }
	.gc { width: 19px; height: 19px; display: inline-grid; place-items: center; background: var(--coin-img) center / contain no-repeat; border: 0; }
	.mscrim { position: fixed; inset: 0; z-index: 30; background: rgba(2, 5, 10, 0.55); }
	.mdrawer { position: fixed; top: 0; bottom: 0; left: 0; z-index: 31; width: min(232px, 78vw); padding: 12px 10px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px;
		background: rgba(10, 15, 25, 0.98); border-right: 1px solid rgba(199, 154, 78, 0.45); box-shadow: 20px 0 50px rgba(0, 0, 0, 0.6); color: #e5e7eb; }
	.mdname { font-size: 15px; color: #f6ead2; }
	.mdh small { font-size: 10px; color: #93a3b8; display: flex; align-items: center; gap: 4px; }
	.msec { padding: 7px 8px; border-radius: 10px; background: rgba(12, 18, 32, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); }
	.mlbl { font-size: 9px; letter-spacing: 0.1em; text-transform: uppercase; color: #b8a06a; margin-bottom: 5px; }
	.spr { display: flex; gap: 4px; margin-top: 4px; }
	.tm { width: 28px; height: 28px; border-radius: 7px; display: grid; place-items: center; font-size: 13px; }
	.tm.orange { background: rgba(239, 125, 34, 0.3); border: 1px solid rgba(239, 125, 34, 0.7); }
	.tm.blue { background: rgba(47, 127, 230, 0.3); border: 1px solid rgba(47, 127, 230, 0.7); }
	.mn { flex: 1; height: 28px; border-radius: 7px; cursor: pointer; font-size: 12px; color: #e5e7eb; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.16); }
	.mlogb p { font-size: 10.5px; line-height: 1.3; color: #d1d5db; margin-top: 2px; }
	.mlogb b { font-weight: normal; color: #fff; }
	.mrow2 { display: flex; gap: 6px; margin-top: auto; }
	.mbtn { position: relative; flex: 1; height: 32px; border-radius: 9px; cursor: pointer; font-size: 12px; color: #e5e7eb; background: rgba(255, 255, 255, 0.05); }
	.mbtn.lob { border: 1px solid rgba(199, 154, 78, 0.5); }
	.mbtn.leave { color: #fca5a5; background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.4); }
	.msheet { position: fixed; left: 0; right: 0; bottom: 0; z-index: 31; max-height: 80vh; overflow-y: auto; padding: 18px 14px calc(20px + env(safe-area-inset-bottom, 0px)); border-radius: 18px 18px 0 0;
		background: rgba(10, 15, 25, 0.98); border-top: 1px solid rgba(199, 154, 78, 0.5); box-shadow: 0 -20px 50px rgba(0, 0, 0, 0.6);
		touch-action: none; transition: transform 0.22s ease; }
	.msheet.drag { transition: none; }
	.msheet .grab { position: absolute; top: 7px; left: 50%; transform: translateX(-50%); width: 42px; height: 4px; border-radius: 3px; background: rgba(255, 255, 255, 0.45); }
	.lsec { margin-top: 12px; }
	.lh { display: flex; justify-content: space-between; font-size: 12px; letter-spacing: 0.06em; text-transform: uppercase; color: #b8a06a; margin-bottom: 6px; }
	.lh b { font-weight: normal; color: #fff; font-variant-numeric: tabular-nums; }
	.lh.orange span { color: #ef9a52; } .lh.blue span { color: #6ea8f0; }
	.lg { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; justify-items: center; }
	.lg.w { grid-template-columns: repeat(7, 1fr); }
	.msheet .ltok { width: 44px; height: 42px; }
	.msheet .wtok { width: 34px; height: 34px; }
	/* a phone on its side: a centred sheet, every token of a kind on one line */
	.gamewrap.land .msheet { left: 0; right: 0; margin: 0 auto; width: min(640px, 100%); max-height: calc(100dvh - 10px); padding-top: 14px; }
	.gamewrap.land .lsec { margin-top: 6px; }
	.gamewrap.land .lg { grid-template-columns: repeat(10, 1fr); gap: 4px; }
	.gamewrap.land .msheet .ltok { width: 36px; height: 35px; }
	/* the piece toolbar wraps inside the board column instead of running off it */
	.gamewrap.land .pietool { flex-wrap: wrap; justify-content: center; row-gap: 6px; border-radius: 18px; }
	.wtok.svgt { background: none; box-shadow: none; display: grid; place-items: center; }
	.wtok.svgt svg { width: 100%; height: 100%; display: block; }
</style>

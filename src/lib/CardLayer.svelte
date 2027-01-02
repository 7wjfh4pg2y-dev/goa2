<script lang="ts">
	// In-game card surface (manual digital tabletop).
	//
	// Reveal is DERIVED, not stored: when every seated player has committed, all
	// cards are considered revealed and flip face-up simultaneously on every client
	// — nothing to desync. Committing/advancing route through the host (single
	// writer for the card map). Advancing locks the turn's cards into their slots.
	import { COMP_ART, COMP_HALF, MARKER_ART, TOKEN_ART } from '$lib/board/compArt';
	import { teamName } from '$lib/teams';
	import type { Readable } from 'svelte/store';
	import type { MatchSession, MatchState, Player } from '$lib/match';
	import { teamForSeat, colorHex, battlePatch, levelPatch, canRespawn, turnPlan, claimable, actingIdx, actorOf, turnOrder, cardsUp, teamOf, turnKey as keyOfTurn, cardInitiative } from '$lib/match';
	import { hasPower, equilibrium, canFlip, flipUsed, runesOf, secondRune, canInscribe, canSecond, RUNES, takaSwapKind, mateOffer, canReverse, nextTurnKey, reversedTurn, warpOffer, warpSlots, capsuleOffer, RE_REVERSE, RE_TEMPORAL, nkPower, laughed, laughTargets, doubtTargets, nkSwapsLeft, nkSlots, nkCardAt, prevCard, doubtNow, crackNow, pieceDist, rzPower, rzRemoves, rzTwin, rzSpawnsLeft, rzLeft, bodiesOf, crowdBonus, crowdOn, canCommit2, wantsSecond, timelinePick, type NkColor, type NkEnemy, type Rune, type TurnCtx } from '$lib/heropower';
	import EmmittClock from '$lib/hud2/EmmittClock.svelte';
	import TakaGold from '$lib/hud2/TakaGold.svelte';
	import IgnatiaCoin from '$lib/hud2/IgnatiaCoin.svelte';
	import NebkherEye from '$lib/hud2/NebkherEye.svelte';
	import RazzleTop from '$lib/hud2/RazzleTop.svelte';
	import GydionBook from '$lib/hud2/GydionBook.svelte';
	import SpellbookWindow from '$lib/hud2/SpellbookWindow.svelte';
	import { outside } from '$lib/hud2/outside';
	import SpellMark from '$lib/hud2/SpellMark.svelte';
	import SpellPreview from '$lib/hud2/SpellPreview.svelte';
	import EtherChip from '$lib/hud2/EtherChip.svelte';
	import DoubtChip from '$lib/hud2/DoubtChip.svelte';
	import { castsByTurn, etherSpells, gyOf, gyMode, castOptions, castNow, bookSpells, cardSpells, canWish, canStrike, canDrink, forceTargets, raiseSpots, spellNums, FORCE_SPELLS } from '$lib/gydion';
	import { spellOf, schoolOf, schoolIcon } from '$lib/cards/spells';
	import SnorriRunes from '$lib/hud2/SnorriRunes.svelte';
	import RunePanel from '$lib/hud2/RunePanel.svelte';
	import RuneMark from '$lib/hud2/RuneMark.svelte';
	import type { RuneSlots } from '$lib/hud2/runes';
	import { battleResult, battleText, laneNotes } from '$lib/battle';
	import Card from '$lib/cards/Card.svelte';
	import CardBack from '$lib/cards/CardBack.svelte';
	import DeckView from '$lib/DeckView.svelte';
	import PhoneDeck from '$lib/hud2/PhoneDeck.svelte';
	import { radiusPrivate, privRadius } from '$lib/privateRadius';
	import { uiLayout, layoutVars } from '$lib/layout';
	import CardBanner from '$lib/CardBanner.svelte';
	import TurnSlot from '$lib/cards/TurnSlot.svelte';
	import PlayerIcon from '$lib/PlayerIcon.svelte';
	import { playedDefence } from '$lib/autocards';
	import { heroCards, heroName, heroTitle, heroStat } from '$lib/cards/deck';
	import { heroAvatar, heroLogo, heroSplash } from '$lib/heroes';
	import { detectDuration, endOf, effectLabel, DUR_LABEL, type Effect, type EffectDur } from '$lib/effects';
	import { HERO_KIT, COMPANIONS, MINES, statusFrom, toggleStatusMarker, tokenName, tokensLeft, type ArmToken } from '$lib/tokens';
	import { PASS, openSlot, isHidden, statDeltas, levelOf, levelCost, ultimateIndex, mustLevel, canPick, canAfford, swapSource, twinOf, allowedMoves, type PlayerCardState, type StatKey, type CardZone } from '$lib/cards/cardstate';
	import LevelConfirm from '$lib/LevelConfirm.svelte';
	import TurnSplash from '$lib/TurnSplash.svelte';
	import RevealCurtain, { type RevealEntry } from '$lib/RevealCurtain.svelte';
	import DockHand from '$lib/DockHand.svelte';
	import LevelSplash from '$lib/LevelSplash.svelte';
	import HudBoard from '$lib/hud2/HudBoard.svelte';
	import HudOrder, { type OrderEntry } from '$lib/hud2/HudOrder.svelte';
	import PhoneDash from '$lib/hud2/PhoneDash.svelte';
	import StatBubbles from '$lib/hud2/StatBubbles.svelte';
	import PhoneBoard from '$lib/hud2/PhoneBoard.svelte';
	import HudDash, { type Order } from '$lib/hud2/HudDash.svelte';
	import Chronicle, { type FxGroup } from '$lib/hud2/Chronicle.svelte';
	import Nameplate from '$lib/hud2/Nameplate.svelte';
	import { portraitCss } from '$lib/heroes';
	import YourTurn, { TURN_CUE_DEFAULT } from '$lib/YourTurn.svelte';
	import TimeSplash from '$lib/hud2/TimeSplash.svelte';
	import HostNotes from '$lib/hud2/HostNotes.svelte';
	import { segOf } from '$lib/recorder';
	import { boardPrefs } from '$lib/boardPrefs';
	import { shelf as shelfDrag } from '$lib/hud2/shelf';
	import { handSort } from '$lib/hud2/handSort';
	import { arrangeHand, moveCard } from '$lib/handOrder';

	export let session: MatchSession;
	export let ms: Readable<MatchState>;
	export let players: Readable<Player[]>;
	export let clientId: string;
	export let onAdvanceTurn: () => void = () => {};
	/** the deck (or a level-up choice) covers the board: GameView rests the board's moving effects under it */
	export let covered = false;
	export let previewId: string | null = null; // set by the board to open a player's overlay
	export let onArmToken: (t: ArmToken) => void = () => {}; // pick a token off the shelf → place it on a hex
	export let holdingToken = false; // a shelf token is in hand, waiting for its hex
	export let onArmDouble: (face: number | null) => void = () => {}; // Razzle: a face off her shelf → place the double on a space
	export let placingDouble: number | null = null; // …the face waiting for its space
	export let onRespawn: () => void = () => {}; // defeated hero: pick a spawn point to come back on
	export let onEnter: () => void = () => {}; // game start: pick a spawn point for your hero
	export let pingArmed = false; // the next board tap pings
	export let onPing: () => void = () => {}; // arm a ping (pressed again: ping your own hero)
	/** no reveal curtain (the replay: the moment is marked on the board and the card shown instead) */
	export let noCurtain = false;
	export let mobile = false; // phone layout (set by GameView at ≤760px wide): strip + compact dash
	/** the 2.0 phone (segment 9): the restyled player strip with level pips, PhoneDash, PhoneBoard; arm-then-confirm like hud2 */
	export let phone2 = false;
	/** a phone on its side: the strip becomes the left column, the dash the right column, the hand rises from the board's foot */
	export let land = false;
	// sideways: each column can be shelved (dragged off the screen, a grip tab stays to pull it back); remembered per
	// player (boardPrefs shelfL / shelfR). With nobody else at the table the left column stays shut. GameView binds these
	// to free the board's room (--lw / --rw).
	export let lShut = false;
	export let rShut = false;
	$: lHas = phone2 && h2enemies.length + h2allies.length > 0;
	$: lShut = land && (!lHas || !$boardPrefs.shelfL);
	$: rShut = land && !$boardPrefs.shelfR;
	let lDrag: number | null = null, rDrag: number | null = null;
	const setL = (open: boolean) => boardPrefs.set({ shelfL: open });
	const setR = (open: boolean) => boardPrefs.set({ shelfR: open });
	const slide = (side: 'left' | 'right', shut: boolean, d: number | null) => {
		if (d == null) return '';
		const k = side === 'left' ? -1 : 1;
		return `transform: translateX(${shut ? `calc(${k * 100}% - ${k * d}px)` : `${k * d}px`}); transition: none`;
	};
	export let hud2 = false; // the 2.0 HUD (desktop / tablet): side boards, the Chronicle, the order row, the new dash
	/** a board action waiting for its yes (GameView): the action ring confirms it, with Cancel beside it */
	export let ringAsk: Order | null = null;
	/** game over: reopen the victory card / battle report */
	export let onResults: () => void = () => {};
	export let compact = false; // 2.0: the player boards as nameplates (in the top row when the top bar is compact too)
	export let cTop = false; // 2.0: the narrow top bar
	export let cOrder = false; // 2.0: the one-line initiative / planning bar
	export let cLog = false; // 2.0: the Chronicle in the bottom-left corner, as tall as the dash
	export let topW = 640; // (out) the compact top bar's width, so the nameplates fit either side of it

	const ORANGE = '#ef7d22';
	const BLUE = '#2f7fe6';
	const STAT_DEFS: { key: StatKey; icon: string; baseIdx: number | null; label: string }[] = [
		{ key: 'atk', icon: 'item_attack', baseIdx: 0, label: 'Attack' },
		{ key: 'def', icon: 'item_defense', baseIdx: 1, label: 'Defense' },
		{ key: 'init', icon: 'item_initiative', baseIdx: 2, label: 'Initiative' },
		{ key: 'move', icon: 'item_movement', baseIdx: 3, label: 'Mobility' },
		{ key: 'range', icon: 'item_range', baseIdx: null, label: 'Range' },
		{ key: 'radius', icon: 'item_area', baseIdx: null, label: 'Radius' }
	];
	const ui = import.meta.glob('./cards/images/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	const icon = (n: string) => MARKER_ART[n] ?? ui[`./cards/images/${n}.png`];
	// the tie-breaker coin as a small webp (the 330 px png is ~190 KB; the HUD shows it at a few dozen px)
	const hudArt = import.meta.glob('./images/hud/tiebreaker_*.webp', { eager: true, import: 'default' }) as Record<string, string>;
	const coinArt = (t: string) => hudArt[`./images/hud/tiebreaker_${t}.webp`];
	const GLOW: Record<string, string> = { GOLD: '#e8b64a', SILVER: '#c6d0db', RED: '#e0524a', GREEN: '#41ae59', BLUE: '#3f7fe0', PURPLE: '#a56ee6' };
	// the detailed stat art (phone layout) — keyed like STAT_DEFS
	const statArt = import.meta.glob('./images/stats/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	const STAT_FILE: Record<string, string> = { atk: 'attack', def: 'defense', init: 'initiative', move: 'movement', range: 'range', radius: 'area' };
	const statImg = (k: string) => statArt[`./images/stats/${STAT_FILE[k]}.png`];
	const canUndoS = session.canUndo;
	const cardGlow = (hero: string, idx: number) => GLOW[heroCards(hero)[idx]?.color] ?? '#efb46a';

	$: seated = ($players ?? []).filter((p) => p.seat >= 0 && p.seat < $ms.seats).sort((a, b) => a.seat - b.seat);
	$: cards = $ms.cards ?? {};
	// level-up picks stay private until the round locks them in: everyone else's board is
	// shown as it was when the level-up step opened (yours is always live). Display only —
	// the game logic (who still has to level, readiness…) always reads `cards`.
	$: viewCards = $ms.levelPhase && $ms.levelBase
		? Object.fromEntries(Object.entries(cards).map(([pid, c]) => [pid, pid === clientId ? c : $ms.levelBase?.[pid] ?? c]))
		: cards;
	$: others = seated.filter((p) => p.id !== clientId);
	$: dense = others.length > 6;
	$: teamTint = (p: Player) => (teamForSeat(p.seat, $ms.seats) === 'orange' ? ORANGE : BLUE);
	$: firstBlueId = others.find((p) => teamForSeat(p.seat, $ms.seats) === 'blue')?.id ?? '';
	// team hue as CSS vars: --tc hex, --tcr base rgb, --tcl light rgb (for highlights)
	const TEAM_VARS: Record<'orange' | 'blue', string> = {
		orange: '--tc:#ef7d22; --tcr:239 125 34; --tcl:255 196 140;',
		blue: '--tc:#2f7fe6; --tcr:47 127 230; --tcl:165 205 255;'
	};
	const teamVars = (t: string | null | undefined) => TEAM_VARS[t === 'blue' ? 'blue' : 'orange'];
	$: pTeam = (p: Player) => (teamForSeat(p.seat, $ms.seats) === 'blue' ? 'blue' : 'orange');
	// trash-can glyph for discard piles (drawn faint, like the turn numerals)
	// this turn's CARD initiative (card + upgrades) uses a stopwatch, so it reads apart
	// from the initiative STAT, which keeps the game's own initiative icon
	const CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.6 1.8"/><path d="M10 2.8h4"/><path d="M12 2.8V6"/><path d="M18.4 6.6l1.3-1.3"/></svg>';
	const TRASH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16"/><path d="M9 7V4.5h6V7"/><path d="M6 7l1 13h10l1-13"/><path d="M10 11v6M14 11v6"/></svg>';

	// ── HUD status markers (Tigerclaw poison, Bain bounty) ─────────────────────
	// DERIVED from the board: a poison / bounty marker attached to a hero = that
	// player has the status. Moving the marker off, deleting it or the round ending
	// clears it. There is ONE of each marker.
	$: statusMap = statusFrom($ms.pieces ?? {});
	const EMPTY_STATUS = { poison: 0, bounty: 0 };
	// toggled from a player board: attach the marker to that hero (or take it off)
	function toggleStatus(pid: string, key: 'poison' | 'bounty') {
		const on = !statusMap[pid]?.[key];
		// the marker belongs to whoever plays Tigerclaw (poison) / Bain (bounty), if anyone
		const ownerHero = key === 'poison' ? 'tigerclaw' : 'bain';
		const owner = Object.keys(cards).find((id) => cards[id].hero === ownerHero) ?? clientId;
		const ownerP = seated.find((p) => p.id === owner);
		const team = (ownerP ? teamForSeat(ownerP.seat, $ms.seats) : null) ?? 'neutral';
		const who = seated.find((p) => p.id === pid)?.name ?? 'A player';
		session.act(on ? `${who} is marked with ${key}` : `${who}'s ${key} marker removed`, { pieces: toggleStatusMarker($ms.pieces ?? {}, key, pid, owner, team) });
	}

	$: iAmHost = $ms.host === clientId;
	$: turnIdx = $ms.turn - 1;
	// the temp action slot, most urgent first: respawn · enter the board · defend
	$: iCanRespawn = revealed && !!$ms.defeated?.[clientId] && canRespawn($ms, clientId); // only when your card acts
	$: iMustEnter = !!$ms.toSpawn?.[clientId];
	$: spawnWaiting = seated.filter((p) => $ms.toSpawn?.[p.id]);
	$: myAttack = $ms.attacks?.[clientId] ?? null;
	// forced discards: the one on you, and the one you made (you wait; × calls it off)
	$: myForced = $ms.forced?.[clientId] ?? null;
	$: myForcing = Object.entries($ms.forced ?? {}).find(([, f]) => f.by === clientId) ?? null;
	const forceAnswer = (target: string, result: 'defeated' | 'none' | 'cancel') => session.cardAction({ kind: 'forceResolve', pid: clientId, target, result });
	const answerAttack = (result: 'defended' | 'defeated') => session.cardAction({ kind: 'attackResolve', pid: clientId, target: clientId, result });
	$: seatedWithCards = seated.filter((p) => cards[p.id]);
	// the game area (GameView's .gamewrap: the window minus a sideways iPhone's notch insets); the window until measured
	export let areaW = 0, areaH = 0;
	let winW = 1440, winH = 800;
	$: vhPx = areaH || winH;
	// DERIVED reveal: everyone ready ⇒ all cards face-up (same for every client).
	// A player is ready when they've committed, or when they simply have no cards
	// left to play (there is no "pass" in GoA2 — you play a card unless you can't).
	const isReady = (cs: PlayerCardState) => cs.pending != null || cs.hand.length === 0;
	// no cards left to play this turn ⇒ automatically skipped (the one reveal exception)
	const isSkipped = (cs: PlayerCardState) => cs.pending == null && cs.hand.length === 0;
	// Emmitt with his ultimate isn't in until his second card is down too (or he said 'just one') — the host arms the reveal
	// the same way (match.ts); once the reveal is armed nothing here takes it back
	$: readyCount = seatedWithCards.filter((p) => isReady(cards[p.id]) && !($ms.revealAt == null && wantsSecond($ms, p.id, { key: keyOfTurn($ms), revealed: false } as TurnCtx))).length;
	// everyone in ⇒ the reveal is armed, but cards only flip face-up after a synced
	// 3-2-1 countdown (host sets $ms.revealAt). Anyone can uncommit during it.
	$: allCommitted = seatedWithCards.length > 0 && readyCount === seatedWithCards.length;
	$: revealAt = $ms.revealAt ?? null;
	$: countdownActive = allCommitted && revealAt != null && countNow < revealAt;
	// four beats over the countdown: 3 · 2 · 1 · Reveal!
	$: countdownLabel = !countdownActive ? '' : (() => {
		const left = revealAt! - countNow;
		return left > 3300 ? '3' : left > 2100 ? '2' : left > 900 ? '1' : 'Reveal!';
	})();
	// (once up they stay up for the turn, even if someone comes back without a card in play — match.ts cardsUp)
	$: revealed = seatedWithCards.length > 0 && cardsUp($ms, countNow);
	// tick a local clock only while the countdown is live, to drive 3→2→1 and the flip
	// the countdown runs on the HOST's clock (revealAt is host time): a device whose clock is off
	// used to sit on "3" for seconds, or skip it
	let countNow = session?.hostNow?.() ?? Date.now();
	let countTick: ReturnType<typeof setInterval> | null = null;
	$: manageCountTick(revealAt != null && countNow < revealAt);
	function manageCountTick(live: boolean) {
		if (live && !countTick) { countNow = session?.hostNow?.() ?? Date.now(); countTick = setInterval(() => (countNow = session?.hostNow?.() ?? Date.now()), 100); }
		else if (!live && countTick) { clearInterval(countTick); countTick = null; }
	}
	// end-of-round flow: turn 4 → Minion Battle (battle.ts) → removals → host's Level Up → Next round
	$: isFinalTurn = $ms.turn >= 4;
	// active turns (match.ts): after the reveal the cards act one at a time; the acting player ends their turn,
	// the host can skip someone away; after the last card the turn moves on (turn 4: the host's minion battle)
	$: plan = revealed ? turnPlan($ms) : { order: [], flips: [], choice: [] };
	$: actOrder = plan.order;
	// the coin flips after each card it settled (a tie across teams): drawn between that card and the next
	$: flipAfter = new Set(plan.flips.map((k) => plan.order[k]));
	// tied teammates choose who goes first: one of them claims the card acting now
	$: canClaim = revealed && claimable($ms).includes(clientId);
	const claimTie = () => session.cardAction({ kind: 'claim', pid: clientId });
	// ── a 4★ hero's own dash button (heropower.ts): private to you, what it changes is public ──
	$: myPower = mine && hasPower(mine.hero) ? mine.hero : null;
	$: pctx = { key: keyOfTurn($ms), round: $ms.round, turnIdx: $ms.turn - 1, order: turnOrder($ms), at: actingIdx($ms), tieBreaker: $ms.tieBreaker, revealed,
		teams: Object.fromEntries(Object.keys($ms.cards ?? {}).map((pid) => [pid, teamOf($ms, pid)])) } as TurnCtx;
	// Equilibrium = her silver's effect switched on (Activate effect, confirmed); it ends with the effect
	$: igSplit = myPower === 'ignatia' && equilibrium($ms, clientId);
	$: igReady = myPower === 'ignatia' && canFlip($ms, clientId, pctx);
	$: igUsed = myPower === 'ignatia' && flipUsed($ms, clientId, pctx);
	// Snorri: his runes (public — every board shows them under his slots), Inscribe while his silver acts, Rune Mastery
	let snOpen = false;
	$: snRunes = myPower === 'snorri' ? runesOf($ms, clientId) : null;
	$: snSecond = myPower === 'snorri' ? secondRune($ms, clientId, pctx) : null;
	$: snEdit = myPower === 'snorri' && canInscribe($ms, clientId, pctx);
	$: snCan2 = myPower === 'snorri' && canSecond($ms, clientId, pctx);
	/** the runes as a board shows them (null = not Snorri / nothing inscribed yet) */
	function runeSlots(st: MatchState, ctx: TurnCtx, vc: Record<string, PlayerCardState>): Record<string, RuneSlots | null> {
		return Object.fromEntries(Object.keys(vc).map((pid) => [pid, vc[pid]?.hero === 'snorri' ? { at: runesOf(st, pid) ?? [], second: secondRune(st, pid, ctx) } : null]));
	}
	$: runeMap = runeSlots($ms, pctx, viewCards);
	// Gydion: the spell each of his turns cast this round, for everyone's view of his boards (a sigil; tap = read it)
	$: spellMap = Object.fromEntries(Object.entries(cards).filter(([, c]) => c.hero === 'gydion').map(([pid]) => [pid, castsByTurn($ms, pid, $ms.round)])) as Record<string, (string[] | null)[]>;
	let spellView: string[] | null = null, spellWho = '', spellPips = false;
	const openSpell = (pid: string) => (ids: string[]) => { spellWho = pidName(pid); spellPips = false; spellView = ids; };
	// Gydion's ether (every spell out of his book) — public, on his player boards
	$: etherMap = Object.fromEntries(Object.entries(cards).filter(([, c]) => c.hero === 'gydion').map(([pid]) => [pid, etherSpells($ms, pid)])) as Record<string, string[]>;
	// NebKher's named colour (Imbue Doubt / Time to Reconsider / An Illusion of Choice) — public, on his boards
	$: doubtMap = Object.fromEntries(Object.entries(cards).filter(([, c]) => c.hero === 'nebkher').map(([pid]) => [pid, doubtNow($ms, pid, pctx)])) as Record<string, NkColor | null>;
	const openEther = (pid: string) => (ids: string[]) => { if (!ids.length) return; spellWho = `${pidName(pid)} · The ether`; spellPips = true; spellView = [...ids]; };
	$: runeNow = Object.fromEntries(Object.entries(runeMap).map(([pid, r]) => [pid, r?.at[turnIdx] ?? null])) as Record<string, Rune | null>;
	// (out to GameView: Emmitt's Rewind / Warp pills read the turn)
	export let turnCtx: TurnCtx | null = null;
	$: turnCtx = pctx;
	// Emmitt: his gold acts → Reverse time on the ring (× = not this time); his clock: green while time is about to turn
	// (his gold acting, or reversed for next turn), magenta while it runs backwards (the reversed turn, or a turn he bent)
	$: emAtKey = `${pctx.key}:${pctx.at}`;
	let emDeclined = '';
	$: emAsk = myPower === 'emmitt' && canReverse($ms, clientId, pctx) && emDeclined !== emAtKey;
	$: emPow = myPower === 'emmitt' ? $ms.power?.[clientId] : undefined;
	$: emNext = nextTurnKey(pctx);
	// …and while his card is in play this turn (not reversed), the face just runs — time going on as normal
	$: emRuns = !!mine && revealed && mine.pending != null && mine.pending >= 0;
	$: emMode = (battlePhase ? 'idle' : emPow?.rev === pctx.key || emPow?.shen === pctx.key ? 'rev' : emAsk || (!!emNext && emPow?.rev === emNext) ? 'green' : emRuns ? 'run' : 'idle') as 'idle' | 'run' | 'green' | 'rev';
	$: turnReversed = reversedTurn($ms, pctx.key);
	// Time Capsule / Future Proof (his card acting): you, Emmitt or his friend, may take back this turn's discards
	$: capBack = mine ? capsuleOffer($ms, clientId, pctx) : [];
	let capDeclined = '';
	$: capAsk = capBack.length > 0 && capDeclined !== emAtKey;
	// Time Warp names you: pick one of your resolved turn slots to swap your card in play for
	$: warpOff = mine ? warpOffer($ms, clientId, pctx) : null;
	let warpPick: number | null = null;
	$: if (!warpOff) warpPick = null;
	// (plain functions, so the ring's reactive block never assigns these itself)
	function declineEm() { emDeclined = emAtKey; }
	function declineCap() { capDeclined = emAtKey; }
	function dropWarpPick() { warpPick = null; }
	function sendWarp(t: number) { session.cardAction({ kind: 'power', pid: clientId, op: 'warpSwap', idx: t }); warpPick = null; }
	// Temporal Punch / Slam / Judgment coming at you: defend with Initiative
	$: temporal = !!myAttack && RE_TEMPORAL.test(heroCards(cards[myAttack.by]?.hero ?? '')[cards[myAttack.by]?.pending ?? -1]?.description ?? '');
	// a power loaded onto the action ring, which confirms it (× drops it)
	// Takahide: a gold swap open now (his gold or Bushido acting); his teammates: a swap offered by his red card
	$: tkKind = myPower === 'takahide' ? takaSwapKind($ms, clientId, pctx) : null;
	$: mateOff = mine ? mateOffer($ms, clientId, pctx) : null;
	let powerArm: { op: 'ignatiaFlip' | 'snorriInscribe' | 'takaSwap' | 'mateSwap' | 'nkLaugh' | 'nkGrip' | 'nkCrack' | 'nkName'; label: string; sub?: string; order?: Rune[]; target?: string; idx?: number; src?: 'hand' | 'discard'; dir?: number; color?: NkColor } | null = null;
	// NebKher: the power his card acting opens (Laughter · Mind Grip / Probe · a colour to name · the Crack), the enemy
	// heroes his panel lists, the colour he named (public) and his Crack line
	$: nkKind = myPower === 'nebkher' && !battlePhase ? nkPower($ms, clientId, pctx) : null;
	// ── Emmitt's ultimate (Alternative Timelines): a second card face down, both revealed, then he returns one to his
	// hand before anyone acts. The ring (and his clock) ask for the second card after the first; a hand tap arms it.
	$: em2Wants = myPower === 'emmitt' && !!mine && wantsSecond($ms, clientId, { ...pctx, revealed });
	$: em2Pick = timelinePick($ms);
	let em2Mode = false, em2Arm: number | null = null, em2Ret: 1 | 2 | null = null;
	$: if (!em2Wants && (em2Mode || em2Arm != null)) { em2Mode = false; em2Arm = null; }
	$: if (em2Ret != null && !(em2Pick === clientId && revealed)) em2Ret = null;
	$: tlCards = em2Pick === clientId && mine && mine.pending2 != null && mine.pending != null && mine.pending >= 0 ? [{ w: 1 as 1 | 2, ci: mine.pending }, { w: 2 as 1 | 2, ci: mine.pending2 }] : [];
	function em2Start() { em2Mode = true; em2Arm = null; armed = null; handUp = true; }
	const em2One = () => session.cardAction({ kind: 'power', pid: clientId, op: 'emOne' });
	function em2Commit() { if (em2Arm != null) session.cardAction({ kind: 'power', pid: clientId, op: 'emCommit2', idx: em2Arm }); em2Arm = null; em2Mode = false; }
	function em2Take(idx: number) { if (!em2Mode) return false; em2Arm = idx; return true; }
	const em2Keep = (which: 1 | 2, target?: string) => session.cardAction({ kind: 'power', pid: clientId, op: 'emKeep', which, ...(target ? { target } : {}) });
	// ── Razzle: her doubles (heropower.ts) — what her card acting opens, her faces on the board, what's left to do ──
	$: rzKind = myPower === 'razzle' && !battlePhase ? rzPower($ms, clientId, pctx) : null;
	// her bodies (main first) as {id, face}; what her card allows besides: take bodies off (her reds, after the attack),
	// Twin Strike (her ultimate, after an attack)
	$: rzBodies = myPower === 'razzle' ? bodiesOf($ms, clientId).map((p) => ({ id: p.id, face: p.face ?? 0 })) : [];
	$: rzRem = myPower === 'razzle' && !battlePhase ? rzRemoves($ms, clientId, pctx) : null;
	$: rzTw = myPower === 'razzle' && !battlePhase ? rzTwin($ms, clientId, pctx) : null;
	$: rzN = rzKind === 'spawn' ? rzSpawnsLeft($ms, clientId, pctx) : rzKind === 'retrieve' ? rzLeft($ms, clientId, pctx) : 0;
	// each prompt has its own × (one card may offer several: Into Thin Air's removal, then Twin Strike)
	let rzOpen = false, rzNo: string[] = [];
	const rzSkipped = (what: string, key: string, no: string[]) => no.includes(`${key}:${what}`);
	function rzSkip(what: string) { rzNo = [...rzNo.filter((k) => k.startsWith(fxKey + ':')), `${fxKey}:${what}`]; rzOpen = false; onArmDouble(null); }
	const rzRetrieve = (idx: number) => session.cardAction({ kind: 'power', pid: clientId, op: 'rzRetrieve', idx });
	const rzClear = () => session.cardAction({ kind: 'power', pid: clientId, op: 'rzClear' });
	const rzTwinGo = () => session.cardAction({ kind: 'power', pid: clientId, op: 'rzTwin' });
	// a body taken off from her panel waits on the ring for a yes (her own piece hands its place to a double)
	let rzArm: { label: string; sub: string; run: () => void } | null = null;
	function rzRemoveBody(id: string) {
		rzArm = { label: 'Remove', sub: id === clientId ? 'This one · a double takes over' : 'This one of you', run: () => session.cardAction({ kind: 'power', pid: clientId, op: 'rzRemove', id }) };
		rzOpen = false; armed = null; playedArm = null; orderArm = null; powerArm = null;
	}
	function rzRemoveAll() {
		rzArm = { label: 'Remove all', sub: 'Into Thin Air', run: () => session.cardAction({ kind: 'removeHero', pid: clientId }) };
		rzOpen = false; armed = null; playedArm = null; orderArm = null; powerArm = null;
	}
	$: if (rzArm && !rzRem) rzArm = null;
	// the shelf's face put down unplaced when the chance has gone (the card moved on, all out)
	$: if (placingDouble != null && rzKind !== 'spawn') onArmDouble(null);
	// Crowd Control as a defence: +2 for each other one of her near the body attacked — her own reminder (silver in hand)
	$: rzCrowdOn = myPower === 'razzle' && !!myAttack && crowdOn($ms, clientId);
	$: rzCrowd = rzCrowdOn && myAttack ? crowdBonus($ms, clientId, myAttack.body ?? clientId) : 0;
	// ── Gydion: his spellbook (gydion.ts) — the button, the window, what his card acting asks for, and the follow-up of
	// the spell he cast (Find Familiar's strikes · a forced discard · Vampiric Touch's retrieve · Create Undead's minion) ──
	$: gyMine = myPower === 'gydion';
	$: gyMark = `${pctx.key}:${pctx.at}`;
	$: gyM = gyMine && !battlePhase ? gyMode($ms, clientId, pctx) : null;
	$: gyOpts = gyMine && !battlePhase ? castOptions($ms, clientId, pctx) : [];
	$: gyCastId = gyMine && !battlePhase ? castNow($ms, clientId, pctx) : null;
	$: gySt = gyMine ? gyOf($ms, clientId) : {};
	$: gyBookL = gyMine ? bookSpells($ms, clientId) : [];
	$: gyWishOk = gyMine && !battlePhase && canWish($ms, clientId, pctx);
	$: gyCardSp = gyMine ? cardSpells($ms, clientId, pctx) : [];
	const gyCardOf = (i: number) => { const c = heroCards('gydion')[i]; return c ? { name: c.name, color: c.color.toLowerCase() } : null; };
	$: gyActing = gyMine && revealed && actor === clientId && mine && mine.pending != null && mine.pending >= 0 ? gyCardOf(mine.pending) : null;
	let gyOpen = false, gyPick: string | null = null, gyNo: string[] = [], gyArm: { label: string; sub: string; run: () => void } | null = null;
	$: if (gyPick && !gyOpts.includes(gyPick)) gyPick = null;
	const gySkipped = (what: string, key: string, no: string[]) => no.includes(`${key}:${what}`);
	function gySkip(what: string) { gyNo = [...gyNo.filter((k) => k.startsWith(fxKey + ':')), `${fxKey}:${what}`]; gyOpen = false; }
	const gyReq = (op: string, more: Record<string, unknown> = {}) => session.cardAction({ kind: 'power', pid: clientId, op, ...more } as never);
	// a spell the card can cast, tapped in the book: it loads onto the ring (which confirms it)
	function gyPickSpell(id: string | null) { gyPick = id; if (id) { armed = null; playedArm = null; orderArm = null; powerArm = null; gyArm = null; } }
	function gyCastGo() { const sp = gyPick; gyPick = null; gyOpen = false; if (sp) gyReq('gyCast', { spell: sp }); }
	$: gyStrikeOn = gyMine && !battlePhase && canStrike($ms, clientId, pctx);
	$: gyForceT = gyMine && !battlePhase && !!gyCastId && gyCastId in FORCE_SPELLS ? forceTargets($ms, clientId, pctx) : [];
	$: gyDrinkOn = gyMine && !battlePhase && canDrink($ms, clientId, pctx);
	$: gyRaiseL = gyMine && !battlePhase ? raiseSpots($ms, clientId, pctx) : [];
	// (out to GameView: the spawn points that glow and take a tap while Create Undead waits)
	export let gyRaise: string[] = [];
	$: gyRaise = gyMine && actor === clientId && gyRaiseL.length > 0 && !gySkipped('raise', fxKey, gyNo) ? gyRaiseL : [];
	$: gyFollow = !gyCastId || actor !== clientId ? null
		: gyStrikeOn && !gySkipped('strike', fxKey, gyNo) ? { kind: 'strike' as const, spell: gyCastId }
		: gyForceT.length && !gySkipped('force', fxKey, gyNo) ? { kind: 'force' as const, spell: gyCastId, targets: gyForceT.map((pid) => ({ pid, hero: cards[pid]?.hero ?? '', name: `${heroName(cards[pid]?.hero ?? '')} (${pidName(pid)})` })) }
		: gyDrinkOn && !gySkipped('drink', fxKey, gyNo) && mine ? { kind: 'drink' as const, spell: gyCastId, discard: mine.discard } : null;
	// the window closes by itself once the follow-up it was showing is done
	let gyFollowWas = false;
	$: gyFollowNow = !!gyFollow;
	$: gyFollowEnded(gyFollowNow);
	function gyFollowEnded(now: boolean) { if (gyFollowWas && !now) gyOpen = false; gyFollowWas = now; }
	function gyForceArm(pid: string) { gyArm = { label: 'Discard', sub: heroName(cards[pid]?.hero ?? ''), run: () => gyReq('gyForce', { target: pid }) }; gyOpen = false; }
	function gyStrikeGo(ids: string[]) { gyReq('gyStrike', { spells: ids }); }
	function gyDrinkGo(idx: number) { gyReq('gyDrink', { idx }); }
	$: if (gyArm && !gyForceT.length) gyArm = null;
	// the grimoire on the dash: idle · loaded (his card asks) · open (the window is up) · picked / cast (the spell's colour)
	$: gyBtnMode = (!gyMine ? 'idle' : gyCastId ? (gyOpen ? 'picked' : 'cast') : gyPick ? 'picked' : gyOpen ? 'open' : gyM ? 'loaded' : 'idle') as 'idle' | 'loaded' | 'open' | 'picked' | 'cast';
	$: gySchool = gyCastId ? schoolOf(gyCastId) : gyPick ? schoolOf(gyPick) : gyM === 'cast' ? (gySt.wishOpen === gyMark ? 'wish' : schoolOf(gyCardSp[0] ?? '') || null) : null;
	$: nkLaughed = myPower === 'nebkher' && laughed($ms, clientId, pctx);
	$: nkTargets = nkKind === 'laugh' && mine?.ultimate ? laughTargets($ms, clientId, pctx) : [];
	$: nkDoubt = myPower === 'nebkher' ? doubtNow($ms, clientId, pctx) : null;
	$: nkCrackDir = myPower === 'nebkher' ? (crackNow($ms, pctx)?.pid === clientId ? crackNow($ms, pctx)!.dir : null) : null;
	$: nkReach = nkKind && mine ? nkReachOf(mine, nkKind) : 0;
	$: nkEnemies = nkKind === 'laugh' || nkKind === 'grip' ? nkEnemyList($ms, pctx, nkReach) : [];
	$: nkStolen = nkKind === 'grip' && $ms.power?.[clientId]?.grip?.mark === `${pctx.key}:${pctx.at}` ? $ms.power[clientId].grip!.target : null;
	$: nkLeft = nkKind === 'laugh' ? nkSwapsLeft($ms, clientId, pctx) : 0;
	/** Mind Grip / Probe: the card's range + Range items; Laughter: its radius + Area items */
	function nkReachOf(cs: PlayerCardState, kind: string) { const c = heroCards('nebkher')[cs.pending ?? -1]; const d = statDeltas(cs); return (c?.modifierValue ?? 0) + ((kind === 'grip' ? d.range : d.radius) ?? 0); }
	/** the enemy heroes on the board within reach of his card acting, nearest first */
	function nkEnemyList(st: MatchState, ctx: TurnCtx, reach: number): NkEnemy[] {
		const me = ctx.teams?.[clientId];
		return Object.keys(st.cards ?? {}).filter((p) => ctx.teams?.[p] && ctx.teams[p] !== me).map((p) => {
			const cs = st.cards![p], prev = prevCard(cs, ctx.turnIdx), ok = nkSlots(st, p, ctx);
			return { pid: p, hero: cs.hero, name: heroName(cs.hero), player: pidName(p), dist: pieceDist(st, clientId, p), prev, prevHidden: prev != null && isHidden(cs, prev),
				cards: [0, 1, 2, 3].map((t) => { const i = t > ctx.turnIdx || (t === ctx.turnIdx && !ctx.revealed) ? null : nkCardAt(cs, t, ctx.turnIdx); const idx = i != null && i >= 0 ? i : null; return { t, idx, hidden: idx != null && isHidden(cs, idx), ok: ok.includes(t), now: t === ctx.turnIdx }; }) };
		}).filter((e) => e.dist != null && e.dist <= reach).sort((a, b) => (a.dist ?? 0) - (b.dist ?? 0));
	}
	function nkArmLaugh() { powerArm = { op: 'nkLaugh', label: 'Laugh', sub: nkTargets.length ? `${nkTargets.length} must discard` : 'Diabolically' }; armed = null; playedArm = null; orderArm = null; }
	// a swap on an enemy's board acts at once (like a move; logged)
	const nkSwapNow = (t: string, a: number, b: number) => session.cardAction({ kind: 'power', pid: clientId, op: 'nkSwap', target: t, slots: [a, b] });
	// Mind Grip / Probe: Spell Steal loads onto the ring (STABLE: the panel calls it from a reactive line)
	function nkStealSet(t: string | null) {
		if (!t) { if (powerArm?.op === 'nkGrip') powerArm = null; return; }
		if (powerArm?.op === 'nkGrip' && powerArm.target === t) return;
		const c = cards[t]; powerArm = { op: 'nkGrip', label: 'Spell Steal', sub: heroCards(c?.hero ?? '')[prevCard(c, turnIdx) ?? -1]?.name, target: t }; armed = null; playedArm = null; orderArm = null;
	}
	// the Crack: the line he picks shows only on his board until the ring confirms it
	let nkCrackPick: number | null = null;
	function nkCrackSet(d: number | null) {
		nkCrackPick = d;
		if (d == null) { if (powerArm?.op === 'nkCrack') powerArm = null; return; }
		powerArm = { op: 'nkCrack', label: 'Crack', sub: 'reality', dir: d }; armed = null; playedArm = null; orderArm = null;
	}
	$: if (nkCrackPick != null && powerArm?.op !== 'nkCrack') nkCrackPick = null;
	export let crackPreview: { hex: string; dir: number } | null = null;
	$: crackPreview = nkCrackPick != null && $ms.pieces?.[clientId] ? { hex: $ms.pieces[clientId].hex, dir: nkCrackPick } : null;
	// Imbue Doubt & co: the colour picked loads onto the ring (STABLE: the panel calls it from a reactive line);
	// confirming names it AND switches the card's Next-turn effect on (heropower withCardFx) — no 'Effect?' after
	let nkNamePick: NkColor | null = null, nkOpen = false, nkNoLaugh = '';
	// Imbue Doubt & co: NEXT turn, the moment the cards are revealed, every enemy in his radius gets the forced
	// discard at once (the reveal is a clock, not a request, so a target's screen — or the host's — asks for it)
	let dbSent = '';
	$: dbDue = Object.entries(cards).filter(([, c]) => c.hero === 'nebkher').map(([pid]) => [pid, doubtTargets($ms, pid, pctx)] as const).find(([, ts]) => ts.length && (ts.includes(clientId) || iAmHost));
	$: if (dbDue && dbSent !== `${pctx.key}:${dbDue[0]}`) { dbSent = `${pctx.key}:${dbDue[0]}`; sendDoubt(dbDue[0], dbSent, 0); }
	// sent after this update (on the host the request applies at once, and a store change inside a reactive pass left
	// the ring stale), and AGAIN until it is dealt: a screen whose clock reached the reveal a moment before the host's
	// was refused, and nothing asked again until the next card action — often NebKher's own turn (2026-11-19)
	function sendDoubt(neb: string, tag: string, n: number) {
		setTimeout(() => {
			if (dbSent !== tag || !dbDue || dbDue[0] !== neb) return;
			session.cardAction({ kind: 'power', pid: neb, op: 'nkDoubt' });
			if (n < 12) setTimeout(() => sendDoubt(neb, tag, n + 1), 900);
		});
	}
	const colName = (c: string) => (c ? c[0] + c.slice(1).toLowerCase() : '');
	// a forced discard of one colour (Imbue Doubt): 'if able' — no card of it in hand = No <colour> card
	$: forcedColor = myForced?.color ?? '';
	$: hasForcedColor = !!forcedColor && !!mine && mine.hand.some((i) => heroCards(mine.hero)[i]?.color === forcedColor);
	function nkSkipLaugh() { nkNoLaugh = fxKey; }
	function nkName(c: NkColor | null) {
		nkNamePick = c;
		if (c == null) { if (powerArm?.op === 'nkName') powerArm = null; return; }
		powerArm = { op: 'nkName', label: 'Name', sub: c[0] + c.slice(1).toLowerCase(), color: c }; armed = null; playedArm = null; orderArm = null;
	}
	$: if (nkNamePick != null && powerArm?.op !== 'nkName') nkNamePick = null;
	$: if (powerArm?.op === 'nkName' && nkKind !== 'name') powerArm = null;
	const nkRead = (h: string, i: number) => (examine = { hid: h, idx: i });
	$: if (powerArm?.op === 'nkLaugh' && (nkKind !== 'laugh' || nkLaughed)) powerArm = null;
	$: if (powerArm?.op === 'nkGrip' && (nkKind !== 'grip' || !!nkStolen)) powerArm = null;
	$: if (powerArm?.op === 'nkCrack' && nkKind !== 'crack') powerArm = null;
	$: if (powerArm && powerArm.op === 'takaSwap' && !powerArm.target && !tkKind) powerArm = null;
	$: if (powerArm && powerArm.op === 'mateSwap' && !mateOff) powerArm = null;
	// his gold / Bushido is acting: the ring offers the swap first (× = keep this gold)
	let tkOpen = false, tkNo = '';
	// the gold panel hands over the gold to swap in (a stable function: the panel calls it reactively)
	function tkPick(i: number | null) {
		if (i == null) { if (powerArm?.op === 'takaSwap' && !powerArm.target) powerArm = null; return; }
		if (powerArm?.op === 'takaSwap' && powerArm.idx === i && !powerArm.target) return;
		powerArm = { op: 'takaSwap', label: 'Swap', sub: heroCards('takahide')[i]?.name, idx: i }; armed = null; playedArm = null; orderArm = null;
	}
	// the host swapping a Takahide's gold (Game lobby → Gold)
	let goldFor: string | null = null;
	export function openGoldFor(pid: string) { if ($ms.host !== clientId || cards[pid]?.hero !== 'takahide') return; goldFor = pid; }
	function tkPickHost(i: number | null) {
		const t = goldFor;
		if (!t) return;
		if (i == null) { if (powerArm?.op === 'takaSwap' && powerArm.target) powerArm = null; return; }
		if (powerArm?.op === 'takaSwap' && powerArm.idx === i && powerArm.target === t) return;
		powerArm = { op: 'takaSwap', label: 'Swap', sub: 'host', idx: i, target: t };
	}
	$: if (!goldFor && powerArm?.op === 'takaSwap' && powerArm.target) powerArm = null;
	// a teammate's swap: their hand (or, for Hold my Saké, discard) card goes in for the card they have in play
	function armMateSwap(idx: number, src: 'hand' | 'discard') {
		powerArm = { op: 'mateSwap', label: 'Swap in', sub: mine ? heroCards(mine.hero)[idx]?.name : '', idx, src }; armed = null; playedArm = null; orderArm = null;
	}
	$: if (powerArm && powerArm.op === 'ignatiaFlip' && !igReady) powerArm = null;
	$: if (powerArm && powerArm.op === 'snorriInscribe' && !powerArm.target && !snEdit) powerArm = null;
	function armIgnatiaFlip() { if (igReady) { powerArm = { op: 'ignatiaFlip', label: 'Flip coin', sub: 'Chaos Incarnate' }; armed = null; playedArm = null; orderArm = null; } }
	// the rune panel hands over the arrangement to confirm (a stable function: the panel calls it reactively)
	function snDraft(o: Rune[] | null) {
		snHeld = o;
		if (!o) { if (powerArm?.op === 'snorriInscribe' && !powerArm.target) powerArm = null; return; }
		if (powerArm?.op === 'snorriInscribe' && powerArm.order?.join() === o.join()) return;
		powerArm = { op: 'snorriInscribe', label: 'Inscribe', sub: 'the runes', order: [...o] }; armed = null; playedArm = null; orderArm = null;
	}
	// how far up a phone's screen the raised hand reaches, a tapped card grown (1.45 ×, 36 px up) included (real px): the
	// rune panel stands above it
	$: snHandUp = bannerHand
		? (land ? 60 : 108) + handOrdered.length * (Math.min(44, Math.max(34, vhPx * 0.052)) + 3)
		: land ? Math.min(66, Math.max(54, vhPx * 0.15)) * 1.396 * 1.45 + 38 : 100 + 62 * 1.396 * 1.45 + 38;
	// a card's Discard takes over the ring; once it's done or dropped, the arrangement still on the panel comes back to it
	let snHeld: Rune[] | null = null;
	const snFree = () => !!snHeld && snEdit && !powerArm && armed == null && !playedArm && !orderArm;
	// (a beat later: set inside the reactive pass, the ring above had already been worked out and kept its old words)
	$: if (snHeld && snEdit && !powerArm && armed == null && !playedArm && !orderArm) queueMicrotask(() => { if (snFree()) powerArm = { op: 'snorriInscribe', label: 'Inscribe', sub: 'the runes', order: [...snHeld!] }; });
	function snPickSecond(r: Rune | null) { session.cardAction({ kind: 'power', pid: clientId, op: 'snorriSecond', rune: r }); }
	// the host fixing a Snorri's runes from the Game lobby
	let runeFor: string | null = null;
	let runeDraft: Rune[] = [...RUNES];
	// the host fixes a Gydion's spellbook (☰ Game lobby → Book): each spell between the book and the ether, the Wish count
	let bookFor: string | null = null, bookOpen = false;
	export function openBookFor(pid: string) { if ($ms.host !== clientId || cards[pid]?.hero !== 'gydion') return; bookFor = pid; bookOpen = true; }
	$: if (!bookOpen) bookFor = null;
	$: bookSt = bookFor ? gyOf($ms, bookFor) : {};
	const gyFix = (more: Record<string, unknown>) => session.cardAction({ kind: 'power', pid: clientId, op: 'gyFix', target: bookFor, ...more } as never);
	export function openRunesFor(pid: string) { if ($ms.host !== clientId || cards[pid]?.hero !== 'snorri') return; runeFor = pid; runeDraft = [...(runesOf($ms, pid) ?? RUNES)]; }
	$: if (runeFor) { const o = runeDraft, cur = runesOf($ms, runeFor); const same = !!cur && cur.join() === o.join();
		if (same) { if (powerArm?.target) powerArm = null; } else if (powerArm?.order?.join() !== o.join() || powerArm?.target !== runeFor) powerArm = { op: 'snorriInscribe', label: 'Inscribe', sub: 'host', order: [...o], target: runeFor }; }
	$: if (!runeFor && powerArm?.op === 'snorriInscribe' && powerArm.target) powerArm = null;
	$: actAt = actingIdx($ms);
	$: actor = revealed ? actorOf($ms) : null;
	$: actorName = actor ? heroName(cards[actor]?.hero ?? '') : '';
	// the board rests (still sea, still rims) under anything that covers it: the deck, the level-up choice, the reveal
	$: covered = deckOpen || !!lvConfirm || !!deckFor || curtain;
	// the strip's level ring (8 arcs round the portrait, the 8th purple) — like the desktop boards
	const lvArc = (i: number, r = 22) => {
		const a0 = ((i * 45 + 5) * Math.PI) / 180, a1 = ((i * 45 + 40) * Math.PI) / 180;
		return `M ${(25 + r * Math.sin(a0)).toFixed(2)} ${(25 - r * Math.cos(a0)).toFixed(2)} A ${r} ${r} 0 0 1 ${(25 + r * Math.sin(a1)).toFixed(2)} ${(25 - r * Math.cos(a1)).toFixed(2)}`;
	};
	// the phone's top bar shows the turn's state in its free middle: planning dots, or the acting order
	export let phoneStatus: { planning: boolean; countdown: boolean; dots: { pid?: string; color: string; ok: boolean }[]; order: { pid?: string; portrait: string; color: string; team: string }[]; acting: number; reversed?: boolean } | null = null;
	$: phoneStatus = phone2 ? { planning: !revealed || levelPhase, countdown: countdownActive, dots: h2dots, order: h2order.map((e) => ({ pid: e.pid, portrait: e.portrait, color: e.color, team: e.team })), acting: em2Pick && revealed ? -1 : actAt, reversed: turnReversed } : null;
	function endAct() { session.cardAction({ kind: 'endAct', pid: clientId }); }
	// the host's notes for the match report (kept in the shared state, so the game record — and the next host — has them)
	function addNote(text: string) {
		if (!iAmHost) return;
		let i: number | undefined;
		try { i = segOf($ms).i; } catch { /* ignore */ }
		const by = $players.find((q: Player) => q.id === clientId)?.name ?? '';
		const n = { id: `n_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 5)}`, r: $ms.round, t: $ms.turn, ...(i != null ? { i } : {}), at: Date.now(), text, by };
		session.update({ notes: [...($ms.notes ?? []), n] });
	}
	function dropNote(id: string) {
		if (!iAmHost) return;
		session.update({ notes: ($ms.notes ?? []).map((n) => (n.id === id ? { ...n, del: true } : n)) });
	}
	function pointAct(k: number) { if (iAmHost) session.cardAction({ kind: 'setAct', pid: clientId, idx: k }); }
	// a tap in the turn order LOADS a move onto the action ring, which confirms it: Nudge (another player — hurry up,
	// nudge.ts limits) or, for the host, Skip to (another card becomes the one acting). The host's tap on the card
	// acting now = Nudge.
	let orderArm: { kind: 'nudge' | 'point'; pid: string; k: number } | null = null;
	export function armNudge(pid: string) { if (!pid || pid === clientId) return; orderArm = { kind: 'nudge', pid, k: -1 }; armed = null; playedArm = null; }
	export function pickOrder(k: number) {
		const pid = h2order[k]?.pid;
		if (!pid) return;
		if (iAmHost && k !== actAt) { orderArm = { kind: 'point', pid, k }; armed = null; playedArm = null; }
		else armNudge(pid);
	}
	// a loaded move goes stale when the turn moves on (or the card it pointed at starts acting)
	$: dropStaleArm($ms.round, $ms.turn, revealed, actAt);
	function dropStaleArm(..._: unknown[]) { if (orderArm?.kind === 'point' && (!revealed || orderArm.k === actAt)) orderArm = null; }
	let tickNow = Date.now();
	let tickT: ReturnType<typeof setInterval> | null = null;
	$: if (orderArm?.kind === 'nudge' && !tickT) tickT = setInterval(() => (tickNow = Date.now()), 500);
	$: if (orderArm?.kind !== 'nudge' && tickT) { clearInterval(tickT); tickT = null; }
	const nudgeLeftAt = (pid: string, _now: number) => session.nudgeWait(pid);
	$: nudgeLeft = orderArm?.kind === 'nudge' ? nudgeLeftAt(orderArm.pid, tickNow) : 0;
	// (called from the ring's closures: a function, so the ring doesn't depend on what it clears)
	function dropArm() { orderArm = null; }
	function askNext(on: boolean) { nextAsk = on; }
	const pidName = (pid: string) => $players.find((q: Player) => q.id === pid)?.name ?? heroName(cards[pid]?.hero ?? '');
	// a nudge that landed on us: a small note under the top bar (and a buzz where phones can)
	const nudgedStore = session.nudged;
	let nudgeNote: { id: string; name: string; color: string } | null = null;
	let nudgeT: ReturnType<typeof setTimeout> | null = null;
	$: showNudge($nudgedStore);
	function showNudge(n: { id: string; from: string; at: number } | null) {
		if (!n || nudgeNote?.id === n.id || Date.now() - n.at > 8000) return;
		const p = $players.find((q: Player) => q.id === n.from);
		nudgeNote = { id: n.id, name: p?.name ?? 'Someone', color: colorHex(p?.color ?? '') };
		try { navigator.vibrate?.(140); } catch { /* not on this device */ }
		if (nudgeT) clearTimeout(nudgeT);
		nudgeT = setTimeout(() => (nudgeNote = null), 3600);
	}
	// YOUR TURN: a short cue when the card acting now is yours (after the reveal curtain); Effects → Cue switches it off
	let yourTurn: YourTurn;
	// a turn Emmitt reversed: once its cards are revealed (after the curtain) the hourglass fills the screen, once per turn
	// (never for a turn already under way when this screen joined); the YOUR TURN cue waits for it (Effects → Clock)
	let timeSplash: TimeSplash, timeUntil = 0;
	let timeSeen: string | null = reversedTurn($ms, `${$ms.round}-${$ms.turn}`) && (($ms.revealAt ?? 0) > 0) ? `${$ms.round}-${$ms.turn}` : null;
	$: timeCheck(turnReversed, revealed, curtain, battlePhase);
	function timeCheck(..._: unknown[]) {
		// !wasRevealed: this reactive line runs BEFORE syncCurtain opens the curtain on the reveal tick, so without it the
		// clock played under the curtain and nobody saw it — it waits until this player clicks the curtain off
		if (!turnReversed || !revealed || !wasRevealed || curtain || battlePhase) return;
		const key = pctx.key;
		if (key === timeSeen) return;
		timeSeen = key;
		if (!$boardPrefs.emClock) return;
		timeUntil = Date.now() + (timeSplash?.play() ?? 0);
	}
	let cueKey = '';
	$: cueCheck(actor, revealed, curtain, actAt);
	function cueCheck(..._: unknown[]) {
		if (!revealed || !wasRevealed || curtain || actor !== clientId || !mine || !$boardPrefs.turnCue) return;
		const key = `${$ms.round}-${$ms.turn}-${actAt}`;
		if (key === cueKey) return;
		cueKey = key;
		const me = $players.find((q: Player) => q.id === clientId);
		const c = myTurnCard != null ? heroCards(mine.hero)[myTurnCard] : null;
		const cue = { hero: mine.hero, heroName: heroName(mine.hero), card: c?.name ?? '', color: colorHex(me?.color ?? ''), team: (myTeam === 'blue' ? 'blue' : 'orange') as 'blue' | 'orange' };
		const wait = timeUntil - Date.now();
		if (wait > 0) setTimeout(() => yourTurn?.play(cue), wait - 400); else yourTurn?.play(cue);
	}
	// the host's Next round after the level-up step: one tap loads it, the second goes — until then anyone may still
	// change this round's level-ups (and a change that leaves someone owing a level-up takes the question back)
	let nextAsk = false;
	$: if (!levelPhase || levelWaiting.length) nextAsk = false;
	function nextRound() { nextAsk = false; onAdvanceTurn(); }
	$: battlePhase = $ms.battlePhase ?? false;
	// the 4★ dash effects (the Dashboard switch) rest once the minion battle starts — no motion through the battle and
	// the level-up (the user: don't distract people)
	$: dashFx = $boardPrefs.dash && !battlePhase;
	$: levelPhase = $ms.levelPhase ?? false;
	// the battle's removals come first; then the host opens the level-up step
	function startLevelUp() { session.act('level up!', levelPatch($ms)); }
	// the level-up step opening: a splash for you — Level up, or (can't afford one) a pity coin
	let levelSplash: LevelSplash;
	let wasLevel: boolean | null = null;
	let splashUntil = 0; // the forced deck waits for the splash to finish
	$: watchLevel(levelPhase);
	// enough coins to pay every level from here up to 8 (the ultimate)
	function reachesUlt(c: PlayerCardState) {
		let need = 0;
		for (let l = levelOf(c); l < 8; l++) need += levelCost(l);
		return levelOf(c) < 8 && c.coins >= need;
	}
	function watchLevel(on: boolean) {
		if (wasLevel === false && on && mine) splashUntil = Date.now() + (levelSplash?.play(mustLevel(mine) ? 'up' : 'pity', mine.coins, reachesUlt(mine)) ?? 0);
		wasLevel = on;
	}
	// the battle hands every card back (like a round end) so players can level up / swap now
	// it also runs the end-of-turn push check and counts the battle zone (battle.ts)
	function startBattle() {
		const patch = battlePatch($ms);
		session.act([...laneNotes($ms, patch), battleText(battleResult({ ...$ms, ...patch })), 'cards return to hand'].join(' · '), patch);
	}
	// then the level-up phase: forced while you can afford it (the deck opens by
	// itself), and the host's "Next round" waits until everyone present is done
	$: levelWaiting = levelPhase ? seatedWithCards.filter((p) => mustLevel(cards[p.id])) : [];
	$: iMustLevel = levelPhase && !!mine && mustLevel(mine);
	let autoOpened = false;
	$: if (!levelPhase) autoOpened = false;
	$: if (iMustLevel && !autoOpened) { autoOpened = true; setTimeout(openForced, Math.max(0, splashUntil - Date.now())); }
	function openForced() { if (levelPhase && mine && mustLevel(mine)) { deckOpen = true; deckTab = 'deck'; } }
	// phone level-up / swap confirmation
	let lvConfirm: { kind: 'take' | 'swap'; idx: number } | null = null;
	function confirmLevel() {
		if (lvConfirm && mine) {
			// the ultimate unlocks through the paid manual move (works outside the level-up phase too)
			if (lvConfirm.idx === myUlt) moveTo(myUlt, 'hand');
			else session.cardAction({ kind: lvConfirm.kind, pid: clientId, idx: lvConfirm.idx });
		}
		lvConfirm = null; deckSel = null;
	}
	const canTakeNow = (cs: PlayerCardState, i: number) => levelPhase && canAfford(cs) && canPick(cs, i);

	// a splash (the crest) for every new turn / new round
	let turnSplash: TurnSplash;
	let lastRT: string | null = null;
	$: watchTurn($ms.round, $ms.turn);
	function watchTurn(r: number, t: number) {
		const k = `${r}.${t}`;
		if (lastRT !== null && k !== lastRT) {
			const [pr, pt] = lastRT.split('.').map(Number);
			if (r > pr) turnSplash?.play('round', r, t);
			else if (r === pr && t > pt) turnSplash?.play('turn', r, t);
		}
		lastRT = k;
	}

	const allStats = (cs: PlayerCardState) => {
		const deltas = statDeltas(cs);
		return STAT_DEFS.map((d) => {
			const base = d.baseIdx !== null ? heroStat(cs.hero, d.baseIdx) : null;
			const delta = deltas[d.key] ?? 0;
			return { ...d, base, delta, cur: (base ?? 0) + delta };
		});
	};

	// overlay + examine
	let overlayId: string | null = null;
	type ExCard = { hid: string; idx: number; pid?: string; secret?: boolean };
	// `list`: several cards to page through (e.g. a player's active effects) — ‹ › / swipe
	let examine: (ExCard & { list?: ExCard[] }) | null = null;
	$: exList = examine?.list && examine.list.length > 1 ? examine.list : null;
	$: exPos = exList && examine ? exList.findIndex((c) => c.hid === examine!.hid && c.idx === examine!.idx) : -1;
	function stepExamine(d: number) {
		if (!examine || !exList) return;
		const n = exList[((exPos < 0 ? 0 : exPos) + d + exList.length) % exList.length];
		examine = { ...n, list: exList };
	}
	let exSwipeX: number | null = null;
	const exSwipeEnd = (e: PointerEvent) => {
		if (exSwipeX == null) return;
		const dx = e.clientX - exSwipeX; exSwipeX = null;
		if (Math.abs(dx) > 40) stepExamine(dx < 0 ? 1 : -1);
	};
	$: ovPlayer = seated.find((p) => p.id === overlayId) ?? null;
	// board hands us a player id to preview → open their overlay, then clear it
	$: if (previewId) { overlayId = previewId; previewId = null; }

	// local player
	$: mine = cards[clientId] ?? null;
	$: myReady = mine?.pending != null;
	$: canCommit = !!mine && !myReady && !revealed && !battlePhase && !spawnWaiting.length; // no playing cards between the battle and the next round, or before every hero is on the board
	let selected: number | null = null; // card being previewed (centered)
	let previewSrc: 'hand' | 'discard' = 'hand'; // where the previewed card came from
	let committing = false; // preview flip animation on commit
	$: myName = seated.find((p) => p.id === clientId)?.name ?? 'You';
	$: myColor = seated.find((p) => p.id === clientId)?.color ?? 'spectator';
	$: myInit = mine ? initOf(mine, true, clientId) : null;
	// your hand, always in colour order: Silver, Gold, Red, Blue, Green (then the rest)
	const COLOR_ORDER: Record<string, number> = { SILVER: 0, GOLD: 1, RED: 2, BLUE: 3, GREEN: 4 };
	const colorRank = (hero: string, idx: number) => COLOR_ORDER[heroCards(hero)[idx]?.color] ?? 9;
	$: handDefault = mine ? [...mine.hand].sort((a, b) => colorRank(mine!.hero, a) - colorRank(mine!.hero, b) || a - b) : [];
	// …unless you dragged the cards into your own order (handOrder.ts): private, this tab only, per game and hero
	$: handKey = mine ? `goa2-hand:${$ms.gameId ?? ''}:${mine.hero}` : '';
	let handCustom: number[] | null = null, handKeyLoaded = '';
	$: if (handKey !== handKeyLoaded) { handKeyLoaded = handKey; handCustom = loadHandOrder(handKey); }
	function loadHandOrder(k: string): number[] | null { try { const v = k && sessionStorage.getItem(k); return v ? JSON.parse(v) : null; } catch { return null; } }
	$: handOrdered = arrangeHand(handDefault, handCustom);
	function reorderHand(card: number, onto: number) {
		handCustom = moveCard(handOrdered, card, onto);
		try { if (handKey) sessionStorage.setItem(handKey, JSON.stringify(handCustom)); } catch { /* private window */ }
	}
	$: handSortOpts = { onMove: reorderHand };

	// initiative of the card a player has in play this turn = the card's printed
	// initiative + their initiative upgrades (NOT the hero's base stat).
	// Opponents' is shown only once revealed.
	// (+ what the board does to it: Hanu's Hurry up!, Tali's Ice — match.ts iniAdjust)
	function initOf(cs: PlayerCardState, show: boolean, pid: string): number | null {
		const idx = cs.pending;
		if (!show || idx == null || idx === PASS) return null;
		if ($ms.cards?.[pid]?.pending === idx) return cardInitiative($ms, pid);
		const v = heroCards(cs.hero)[idx]?.initiative;
		return v == null ? null : v + (statDeltas(cs).init ?? 0);
	}

	// click a turn slot: a face-up card previews; anything else falls through to
	// the container (a player row / your dash opens the full board)
	function peekSlot(e: Event, cs: PlayerCardState, t: number) {
		// Time Warp: a tap on one of your resolved slots picks it (the ring confirms the swap)
		if (warpOff && mine && pidOf(cs) === clientId && warpSlots(mine, turnIdx).includes(t)) { e.stopPropagation(); warpPick = t; return; }
		// your own face-down card can be read any time (no need to take it back); others' stay hidden
		const own = pidOf(cs) === clientId && t === turnIdx && !revealed;
		const i = cs.turns[t] ?? (t === turnIdx && (revealed || own) ? cs.pending : null);
		if (i != null && i !== PASS) { e.stopPropagation(); examine = { hid: cs.hero, idx: i, pid: pidOf(cs), secret: own && cs.turns[t] == null }; }
	}
	const pidOf = (cs: PlayerCardState) => Object.keys(cards).find((k) => cards[k] === cs || viewCards[k] === cs);
	// the card sitting in turn slot t (played, or this turn's once revealed)
	const slotIdx = (cs: PlayerCardState, t: number) => { const i = cs.turns[t] ?? (t === turnIdx && revealed ? cs.pending : null); return i != null && i !== PASS ? i : null; };

	// ── lingering card effects (see effects.ts) ──────────────────────────────
	// Switched on from a played card's zoom view by its owner (or the host); the
	// card glows in the player's colour with a duration badge, the player's row gets
	// a chip, the left HUD lists it, and it ends itself when its time runs out.
	$: effects = $ms.effects ?? [];
	$: fxFor = (pid: string | undefined, idx: number | null) => (pid && idx != null ? effects.find((e) => e.pid === pid && e.idx === idx) : undefined);
	$: fxLabel = (e: Effect) => effectLabel(e, $ms.round, $ms.turn);
	$: colorOf = (pid: string) => colorHex(seated.find((p) => p.id === pid)?.color ?? '');
	$: examineFx = examine?.pid ? fxFor(examine.pid, examine.idx) : undefined;
	$: examineDetected = examine ? detectDuration(heroCards(examine.hid)[examine.idx]?.description) : null;
	// (not on your own still-hidden card: an effect would show it to everyone before the reveal)
	$: canFx = !!examine?.pid && (examine.pid === clientId || iAmHost) && !examine.secret;
	// a played card (turn slot / this turn's card) can be retrieved or discarded by an effect (owner or host)
	$: exOwner = examine?.pid ? cards[examine.pid] : undefined;
	$: canDiscardEx = canFx && !!exOwner && !!examine && (exOwner.turns.includes(examine.idx) || exOwner.pending === examine.idx);
	let fxOpen = false; // "Activate effect" pressed → pick how long
	$: if (examine) fxOpen = false;
	// a played card's Retrieve (back to the hand) / Discard (card effects): with the action ring (2.0 HUD / phone)
	// the button only LOADS it and the ring confirms (× drops it); the classic HUD acts at once
	let playedArm: { pid: string; idx: number; hid: string; kind: 'retrieve' | 'discard' } | null = null;
	$: if (playedArm && !(cards[playedArm.pid] && (cards[playedArm.pid].turns.includes(playedArm.idx) || cards[playedArm.pid].pending === playedArm.idx))) playedArm = null;
	function playedAction(kind: 'retrieve' | 'discard') {
		if (!examine?.pid) return;
		const a = { pid: examine.pid, idx: examine.idx, hid: examine.hid, kind };
		examine = null;
		if (hud2 || phone2) { playedArm = a; armed = null; return; }
		runPlayed(a);
	}
	// Mrak: his played Stone Carapace / Rock Solid can answer an attack or a forced discard (autocards playedDefence)
	$: mrakPlayed = myAttack || myForced ? playedDefence($ms, clientId) : null;
	function armMrak() { if (mrakPlayed != null && mine) { playedArm = { pid: clientId, idx: mrakPlayed, hid: mine.hero, kind: 'discard' }; armed = null; } }
	function runPlayed(a: { pid: string; idx: number; kind: 'retrieve' | 'discard' }) {
		session.cardAction({ kind: a.kind === 'retrieve' ? 'retrievePlayed' : 'discardPlayed', pid: a.pid, idx: a.idx });
		playedArm = null;
	}
	function activateFx(pid: string, hero: string, idx: number, dur: EffectDur) {
		const name = heroCards(hero)[idx]?.name ?? 'Effect';
		const e: Effect = { id: `fx_${pid}_${idx}_${Date.now().toString(36)}`, pid, hero, idx, name, dur, round: $ms.round, turn: $ms.turn, ...endOf(dur, $ms.round, $ms.turn) };
		session.act(`${name} — ${DUR_LABEL[dur].toLowerCase()} effect active`, { effects: [...effects.filter((x) => !(x.pid === pid && x.idx === idx)), e] });
	}
	// the corner flame marking a card whose effect is live (glow + flame; no badge under it)
	// After the reveal, if YOUR card this turn names a lingering effect, the dash
	// action asks "Activate effect?" — No: carry on; Yes: pick how long (✕ = back).
	let fxDecided = new Set<string>();
	let fxStage: 'ask' | 'pick' = 'ask';
	$: myTurnCard = mine && revealed ? slotIdx(mine, turnIdx) : null;
	$: myTurnDur = mine && myTurnCard != null ? detectDuration(heroCards(mine.hero)[myTurnCard]?.description) : null;
	$: fxKey = `${$ms.round}-${$ms.turn}-${myTurnCard}`;
	$: fxAsking = !!mine && myTurnCard != null && !!myTurnDur && !fxFor(clientId, myTurnCard) && !fxDecided.has(fxKey)
		&& !(mine.hero === 'emmitt' && RE_REVERSE.test(heroCards('emmitt')[myTurnCard]?.description ?? '')); // his gold: the ring's Reverse time instead
	$: if (!fxAsking) fxStage = 'ask';
	function fxNo() { fxDecided = new Set(fxDecided).add(fxKey); fxStage = 'ask'; }
	function fxPickDur(d: EffectDur) {
		if (mine && myTurnCard != null) activateFx(clientId, mine.hero, myTurnCard, d);
		fxDecided = new Set(fxDecided).add(fxKey); fxStage = 'ask';
	}
	function endFx(e: Effect) { session.act(`${e.name} — effect ended`, { effects: effects.filter((x) => x.id !== e.id) }); }
	// the left HUD's effects list opens a card through here
	export function showCard(hid: string, idx: number, pid?: string, list?: ExCard[]) { examine = { hid, idx, pid, list }; }
	// the phone's turn order (top bar): every card in play this turn, in order, opened at the one acting
	export function showOrder() {
		const shown = h2order.filter((e) => e.idx >= 0); // (not a gap left by a retrieved card)
		if (!shown.length) return;
		const list = shown.map((e) => ({ hid: e.hero, idx: e.idx, pid: e.pid }));
		const at = list.find((e) => e.pid === h2order[Math.max(0, actAt)]?.pid) ?? list[list.length - 1];
		examine = { hid: at.hid, idx: at.idx, pid: at.pid, list };
	}
	// phone top bar: the Ultimate button opens the unlock confirmation once it's affordable
	/** the host: open another player's deck for a free edit (level them up / down; cardstate hostMove) */
	let deckFor: string | null = null;
	export function openDeckFor(pid: string) { if ($ms.host === clientId && cards[pid]) deckFor = pid; }
	$: if (deckFor && ($ms.host !== clientId || !cards[deckFor])) deckFor = null;
	$: forCs = deckFor ? cards[deckFor] : null;
	$: forSeat = deckFor ? Object.entries($ms.seatMap ?? {}).find(([, v]) => v.id === deckFor) : undefined;
	$: forName = forSeat?.[1].name ?? $players.find((q: Player) => q.id === deckFor)?.name ?? '';
	$: forTeam = forSeat ? teamForSeat(Number(forSeat[0]), $ms.seats) : null;
	export function askUnlockUlt() { if (mine && myUlt >= 0) lvConfirm = { kind: 'take', idx: myUlt }; }

	// discard piles (dash + boards): hover (mouse) or tap to fan out every card;
	// click one to preview it (your own open in the hand preview, so you can recover)
	let discOpen: string | null = null; // 'dash' or the board owner's id
	let discTimer: ReturnType<typeof setTimeout> | null = null;
	function discEnter(e: PointerEvent, key: string) {
		if (e.pointerType !== 'mouse') return;
		if (discTimer) { clearTimeout(discTimer); discTimer = null; }
		discOpen = key;
	}
	function discLeave(e: PointerEvent) {
		if (e.pointerType !== 'mouse') return;
		if (discTimer) clearTimeout(discTimer);
		discTimer = setTimeout(() => { discOpen = null; discTimer = null; }, 260);
	}
	function discTap(key: string) { discOpen = discOpen === key ? null : key; }
	// a pile someone else owns: a card lying face down there (Takahide's Bushido) is never opened for them
	function pileTap(cs: PlayerCardState, hero: string, own: boolean, key: string) {
		const vis = own ? cs.discard : cs.discard.filter((i) => !isHidden(cs, i));
		if (!vis.length) return;
		if (vis.length === 1 && cs.discard.length === 1) openDiscard(hero, vis[0], own);
		else discTap(key);
	}
	function openDiscard(hero: string, idx: number, own: boolean) {
		discOpen = null;
		if (own && mateOff?.from === 'both' && !(powerArm?.op === 'mateSwap' && powerArm.idx === idx)) { armMateSwap(idx, 'discard'); return; }
		if (own) preview(idx, 'discard');
		else examine = { hid: hero, idx };
	}

	function preview(idx: number, src: 'hand' | 'discard' = 'hand') { selected = idx; previewSrc = src; }
	function closePreview() { if (!committing) selected = null; }
	// previewing a hand card: swipe (or ‹ ›) through the rest of your hand
	$: pvList = previewSrc === 'hand' ? handOrdered : [];
	$: pvPos = selected != null ? pvList.indexOf(selected) : -1;
	function stepPreview(d: number) {
		if (committing || pvList.length < 2 || pvPos < 0) return;
		selected = pvList[(pvPos + d + pvList.length) % pvList.length];
	}
	let swipeX: number | null = null;
	function swipeStart(e: PointerEvent) { swipeX = e.clientX; }
	function swipeEnd(e: PointerEvent) {
		if (swipeX == null) return;
		const dx = e.clientX - swipeX; swipeX = null;
		if (Math.abs(dx) > 40) stepPreview(dx < 0 ? 1 : -1);
	}
	function commit(idx: number) {
		if (!canCommit) return;
		committing = true; // flip the preview to its back, then send + close
		setTimeout(() => {
			session.cardAction({ kind: 'commit', pid: clientId, idx });
			committing = false;
			selected = null;
		}, 460);
	}
	function takeBack() { if (mine && !revealed) session.cardAction({ kind: 'uncommit', pid: clientId }); }
	function defend(idx: number) { if (mine) { session.cardAction({ kind: 'defend', pid: clientId, idx }); selected = null; } }
	function pullBack(idx: number) { if (mine) { session.cardAction({ kind: 'undiscard', pid: clientId, idx }); selected = null; } }
	function changeCoins(d: number) { if (mine) session.cardAction({ kind: 'coins', pid: clientId, delta: d }); }
	const ROMAN = ['I', 'II', 'III', 'IV'];

	// ── deck view: manage your cards across hand / deck / upgrade / removed ──────
	// The upgrade cards (Tier II & III) sit in a fixed grid. Columns run RED, BLUE,
	// GREEN with each colour's primary (variant A) left of its alternative (B); the
	// top row is Tier II, the bottom Tier III:
	//   PR2 AR2 PB2 AB2 PG2 AG2   (level 2)
	//   PR3 AR3 PB3 AB3 PG3 AG3   (level 3)
	let deckOpen = false;
	// phones: one deck section at a time (tabs) instead of one long scroll
	let deckTab: 'hand' | 'deck' | 'upgrade' | 'removed' = 'hand';
	let deckSel: number | null = null; // card being managed (selected in the deck view)
	const GRID_COLORS = ['RED', 'BLUE', 'GREEN'];
	function findCard(hero: string, color: string, level: number, first: number): number {
		return heroCards(hero).findIndex(
			(c) => c.color === color && (c.level ?? 1) === level && (c.variant?.first ?? 1) === first
		);
	}
	// grid rows (level 2 then 3); each row is 6 cells, ordered by colour then variant
	function deckGrid(hero: string) {
		return [2, 3].map((level) =>
			GRID_COLORS.flatMap((color) =>
				[1, 2].map((first) => ({ color, level, first, idx: findCard(hero, color, level, first) }))
			)
		);
	}
	$: myGrid = mine ? deckGrid(mine.hero) : [];
	// phone grid is 3 wide: order each tier as R B G (variant A) then R B G (variant B),
	// so every colour sits in its own column
	const phoneCells = (grid: ReturnType<typeof deckGrid>) =>
		grid.map((row) => [1, 2].flatMap((first) => GRID_COLORS.map((color) => row.find((c) => c.color === color && c.first === first)!)).filter(Boolean));
	// basics never leave the hand — pin them to the right with a partition
	const isBasic = (hero: string, idx: number) => ['GOLD', 'SILVER'].includes(heroCards(hero)[idx]?.color);
	// phone Hand tab: one slot per colour (the card you currently hold in it); anything else goes in `extra`
	const SLOT_COLORS: Array<[string, string, string]> = [['RED', 'Red', '#e0524a'], ['BLUE', 'Blue', '#3f7fe0'], ['GREEN', 'Green', '#41ae59']];
	function colourSlots(hero: string, rest: number[]) {
		const used = new Set<number>();
		const slots = SLOT_COLORS.map(([color, label, hex]) => {
			const idx = rest.find((i) => !used.has(i) && heroCards(hero)[i]?.color === color);
			if (idx != null) used.add(idx);
			return { color, label, hex, idx: idx ?? null };
		});
		return { slots, extra: rest.filter((i) => !used.has(i)) };
	}
	function handSplit(cs: PlayerCardState) {
		const basics: number[] = [], rest: number[] = [];
		for (const i of cs.hand) (isBasic(cs.hero, i) ? basics : rest).push(i);
		return { basics, rest };
	}
	// which zone a card index is in for this player (null = still in the draw deck)
	function zoneOf(cs: PlayerCardState, idx: number): CardZone | null {
		if (cs.hand.includes(idx)) return 'hand';
		if (cs.upgrade.includes(idx)) return 'upgrade';
		if (cs.removed.includes(idx)) return 'removed';
		return null; // in the deck
	}
	// count of upgrade cards still available to draw (not held, upgraded or removed)
	function deckCards(cs: PlayerCardState) {
		return deckGrid(cs.hero).flat().map((g) => g.idx).filter((i) => i >= 0 && zoneOf(cs, i) === null);
	}
	function moveTo(idx: number, to: CardZone) {
		if (mine && idx >= 0) session.cardAction({ kind: 'cardmove', pid: clientId, idx, to });
		deckSel = null;
	}
	function statIcon(itemName: string | undefined) {
		const map: Record<string, string> = { ATTACK: 'item_attack', DEFENSE: 'item_defense', INITIATIVE: 'item_initiative', MOVEMENT: 'item_movement', RANGE: 'item_range', AREA: 'item_area' };
		return itemName ? icon(map[itemName]) : undefined;
	}
	// the ultimate (PURPLE) card — shown separately, unlocked at level 8
	$: myUlt = mine ? ultimateIndex(mine.hero) : -1;
	// double-click any card in the deck view to examine it full size
	function examineCard(hid: string, idx: number) { if (idx >= 0) examine = { hid, idx }; }

	// ── dramatic reveal curtain: when everyone's ready, all cards flip up at once ──
	import { onDestroy } from 'svelte';
	let curtain = false; // overlay visible (stays until a click / Esc — the user's call)
	let wasRevealed = false;
	let curtainSnap: { entries: RevealEntry[]; order: string[]; flips: number[]; turn: number; myTeam: 'orange' | 'blue' } | null = null;
	$: syncCurtain(revealed);
	function syncCurtain(r: boolean) {
		if (r && !wasRevealed) { wasRevealed = true; showCurtain(); }
		else if (!r) { wasRevealed = false; curtain = false; }
	}
	// a snapshot as it opens: a later claim / Emmitt's pick doesn't re-deal it
	function showCurtain() {
		if (noCurtain) return;
		const p = turnPlan($ms);
		const entries = seatedWithCards.map((pl): RevealEntry => {
			const cs = viewCards[pl.id], i = cs?.pending, play = i != null && i >= 0;
			return { pid: pl.id, name: pl.name, hero: cs.hero, team: pTeam(pl), color: colorHex(pl.color), card: play ? i : null, card2: play ? (cs.pending2 ?? null) : null, ini: play ? cardInitiative($ms, pl.id) : null };
		});
		curtainSnap = { entries, order: p.order, flips: p.flips, turn: $ms.turn, myTeam: viewTeam };
		curtain = true;
	}
	function skipCurtain() { curtain = false; }
	onDestroy(() => { if (countTick) clearInterval(countTick); if (lowerTimer) clearTimeout(lowerTimer); if (discTimer) clearTimeout(discTimer); });

	// ── token / marker shelf: each hero's own kit (see tokens.ts) ──────────────
	// Pick one → it rides under the cursor → tap a hex to place it (GameView).
	let tokenDrawer = false;
	$: myKit = mine ? HERO_KIT[mine.hero] ?? [] : [];
	type ShelfItem = { key: string; img: string | undefined; letter?: string; title: string; cls: string; label: string; arm: ArmToken };
	$: mySeat = seated.find((p) => p.id === clientId)?.seat ?? -1;
	$: myTeam = mySeat >= 0 ? teamForSeat(mySeat, $ms.seats) : 'orange';
	$: shelf = myKit.map((tk): ShelfItem => {
		if (tk === 'companion') {
			const name = COMPANIONS[mine!.hero] ?? 'Companion';
			return { key: tk, img: undefined, letter: name[0], title: `Deploy ${name}`, cls: 'emblem comp', label: name,
				arm: { token: 'companion', letter: name[0], label: name, color: myColor, team: myTeam ?? 'neutral', owner: clientId } };
		}
		const nm = tokenName(tk);
		return { key: tk, img: icon(tk), title: MINES.has(tk) ? `${nm} (placed face down)` : nm, cls: tk.startsWith('token_') ? '' : 'marker', label: '',
			arm: { token: tk, img: icon(tk), color: myColor, team: myTeam ?? 'neutral', owner: clientId } };
	});
	$: myTokenCount = Object.values($ms.pieces ?? {}).filter((p) => p.kind === 'token' && p.owner === clientId).length;
	// supply left per token (a marker/rune placed again just moves, so it never runs out)
	$: leftOf = (tk: string) => (tk.startsWith('marker_') || tk.startsWith('rune_') ? Infinity : tokensLeft($ms.pieces ?? {}, clientId, tk));
	// the shelf stays open while you place (so you can drop several, one at a time);
	// clicking anywhere else closes it
	// picking a token closes the drawer: it sits over the board right by your hero, where tokens usually go
	function armToken(it: ShelfItem) { onArmToken(it.arm); tokenDrawer = false; }

	// ── area radius: a temporary, translucent area around your hero (1–8 hexes),
	// in your colour, seen by everyone; it clears when the turn advances
	// public (everyone sees it, logged) or private (only on your screen; privateRadius.ts)
	$: turnKey = `${$ms.round}-${$ms.turn}`;
	$: myRadius = $radiusPrivate ? ($privRadius && $privRadius.key === turnKey ? $privRadius.n : 0) : $ms.radii?.[clientId] ?? 0;
	let radiusOpen = false;
	function setPrivacy(priv: boolean) {
		if (priv === $radiusPrivate) return;
		const n = myRadius;
		if (priv && $ms.radii?.[clientId]) { const next = { ...($ms.radii ?? {}) }; delete next[clientId]; session.act('cleared their radius', { radii: next }); }
		if (!priv) privRadius.set(null);
		radiusPrivate.set(priv);
		if (priv && n) privRadius.set({ n, key: turnKey });
	}
	function setRadius(n: number) {
		if ($radiusPrivate) { privRadius.set(n > 0 ? { n, key: turnKey } : null); radiusOpen = false; return; }
		const next = { ...($ms.radii ?? {}) };
		if (n > 0) next[clientId] = n; else delete next[clientId];
		session.act(n > 0 ? `shows a radius ${n} area` : 'cleared their radius', { radii: next });
		radiusOpen = false;
	}
	function clearTokens() {
		const next = { ...$ms.pieces };
		for (const id in next) if (next[id].kind === 'token' && next[id].owner === clientId) delete next[id];
		session.act('cleared their tokens', { pieces: next });
	}

	const fan = (k: number, n: number) => {
		const t = n === 1 ? 0 : k / (n - 1) - 0.5;
		return { rot: t * 11, y: Math.abs(t) * Math.abs(t) * 34 };
	};

	// ── hand display prefs (per viewer, remembered in this browser) ────────────
	// autoRetract: the hand tucks behind the dash leaving the card tips; hovering
	// (mouse) or a first tap (touch) raises it. spreadHand: lay cards side by side
	// with no overlap instead of fanning them.
	const PREF_RETRACT = 'goa2-hand-retract';
	const PREF_SPREAD = 'goa2-hand-spread';
	const PREF_DOCK = 'goa2-hand-dock'; // dock: cards sit inside the dash, none over the board
	const readPref = (k: string, dflt: boolean) => { try { const v = localStorage.getItem(k); return v == null ? dflt : v === '1'; } catch { return dflt; } };
	const writePref = (k: string, v: boolean) => { try { localStorage.setItem(k, v ? '1' : '0'); } catch { /* ignore */ } };
	let autoRetract = readPref(PREF_RETRACT, true);
	let spreadHand = readPref(PREF_SPREAD, false);
	function toggleRetract() { autoRetract = !autoRetract; writePref(PREF_RETRACT, autoRetract); handUp = false; }
	function toggleSpread() { spreadHand = !spreadHand; writePref(PREF_SPREAD, spreadHand); }
	let dockHand = readPref(PREF_DOCK, false);
	// phone: the fan button turns the hand into a stack of banners (hand + ultimate);
	// "hide" then tucks them against the right edge, only the coloured markers showing
	const PREF_BANNERS = 'goa2-hand-banners';
	let bannerHand = readPref(PREF_BANNERS, false);
	// phone hand button cycles: fanned cards → spread cards → banners → fanned …
	function cycleHandStyle() {
		if (bannerHand) { bannerHand = false; spreadHand = false; }
		else if (spreadHand) { bannerHand = true; spreadHand = false; }
		else spreadHand = true;
		writePref(PREF_BANNERS, bannerHand); writePref(PREF_SPREAD, spreadHand); handUp = false; bannerOpen = null;
	}
	// hidden banners: each one tucks on its own — tap one to pull it out (the last
	// one goes back), tap it again to read it, tap anywhere else to tuck them all
	let bannerOpen: number | null = null;
	function bannerTap(key: number, open: () => void) {
		if (autoRetract && bannerOpen !== key) { bannerOpen = key; return; }
		open();
	}

	// Desktop/tablet: ONE UI scale for the whole layout (see layout.ts). The dash is a
	// fixed DASH_W × DASH_H design scaled as a whole; it runs under a shortened player
	// panel (and, on portrait screens, under the HUD too) when it needs the room.
	$: vw = areaW || winW;
	$: lay = uiLayout(vw, vhPx);
	$: dashUnderPanel = lay.underPanel;
	$: dashVars = layoutVars(lay);
	function toggleDock() { dockHand = !dockHand; writePref(PREF_DOCK, dockHand); handUp = false; }
	let handUp = false;
	let lowerTimer: ReturnType<typeof setTimeout> | null = null;
	function raiseHand(e: PointerEvent) {
		if (e.pointerType !== 'mouse') return;
		if (lowerTimer) { clearTimeout(lowerTimer); lowerTimer = null; }
		handUp = true;
	}
	// small delay so sliding between overlapping cards doesn't drop the hand
	function lowerHandSoon(e: PointerEvent) {
		if (e.pointerType !== 'mouse') return;
		if (lowerTimer) clearTimeout(lowerTimer);
		lowerTimer = setTimeout(() => { handUp = false; lowerTimer = null; }, 350);
	}
	// touch: the first tap on a tucked hand raises it; the next tap previews
	function handCardClick(idx: number) {
		if (autoRetract && !handUp) { handUp = true; return; }
		if (em2Take(idx)) return;
		preview(idx);
	}
	// tapping anywhere outside the hand tucks it away again
	function onWindowDown(e: PointerEvent) {
		const t = e.target as Element | null;
		if (handUp && !t?.closest?.('.tray')) handUp = false;
		if (bannerOpen != null && !t?.closest?.('.bstack, .pvwrap, .pvbar, .scrim2')) bannerOpen = null;
		if (discOpen && !t?.closest?.('.discwrap, .discpop, .dw.pile')) discOpen = null; // (the 2.0 dash's pile + its pop-up count as inside)
		// token shelf: close on any outside click — except the click that drops a held token
		if (radiusOpen && !t?.closest?.('.radwrap')) radiusOpen = false;
		if (tokenDrawer && !t?.closest?.('.tokwrap') && !(holdingToken && t?.closest?.('.board-wrap, .placehint'))) tokenDrawer = false;
	}
	$: retracted = autoRetract && !handUp;
	// ── the 2.0 HUD (desktop / tablet) ─────────────────────────────────────────
	// viewer-relative: the enemy on the left, your teammates on the right (spectators watch as the Titans)
	$: viewTeam = (mySeat >= 0 ? myTeam : 'blue') as 'orange' | 'blue';
	$: h2enemies = others.filter((p) => pTeam(p) !== viewTeam);
	$: h2allies = others.filter((p) => pTeam(p) === viewTeam);
	$: h2tight = Math.max(h2enemies.length, h2allies.length + 1) > 2; // 3 to a column (6 players)
	$: h2compact = compact || Math.max(h2enemies.length, h2allies.length + 1) > 3; // 8+ players: nameplates
	// the docked hand's banner row (design px): across the screen, or — when three full boards a column come down to the
	// dash's height — only the gap between the columns (it wraps there)
	$: h2rowMax = h2tight && !h2compact ? vw / lay.s - 2 * (20 + 344 + 16) : Math.min(1400, vw / lay.s - 40);
	const SHORT_DUR: Record<string, string> = { 'This turn': 'Turn', 'Next turn': 'Next turn', 'This round': 'Round' };
	// the Chronicle: who wrote a line (log entries carry the player's name) → their hero and colour
	$: chronWho = (name: string) => {
		const p = seated.find((x) => x.name === name);
		const cs = p ? cards[p.id] : null;
		return p && cs ? { hero: heroName(cs.hero), color: colorHex(p.color), team: pTeam(p) } : null;
	};
	$: chronFx = seated.flatMap((p): FxGroup[] => {
		const list = effects.filter((e) => e.pid === p.id);
		if (!list.length || !cards[p.id]) return [];
		return [{ pid: p.id, hero: cards[p.id].hero, heroName: heroName(cards[p.id].hero), team: pTeam(p), color: colorHex(p.color),
			list: list.map((e) => ({ idx: e.idx, name: e.name, color: GLOW[heroCards(e.hero)[e.idx]?.color] ?? '#888', dur: SHORT_DUR[fxLabel(e)] ?? fxLabel(e) })) }];
	});
	function readFx(pid: string, hero: string, idx: number) {
		const list = effects.filter((e) => e.pid === pid).map((e) => ({ hid: e.hero, idx: e.idx, pid: e.pid }));
		examine = { hid: hero, idx, pid, list };
	}
	// the order row after the reveal: highest initiative first; a tie goes to the team holding the tie-breaker
	$: h2order = actOrder
		.map((pid) => ({ p: $players.find((q: Player) => q.id === pid), pid, cs: viewCards[pid] ?? cards[pid], ini: initOf(cards[pid], true, pid) ?? 0 }))
		.filter((x) => !!x.cs)
		.map((x, k, all): OrderEntry => ({ pid: x.pid, hero: x.cs.hero, heroName: heroName(x.cs.hero), player: x.p?.name ?? '', team: (teamOfPid(x.pid) ?? 'orange'), idx: cards[x.pid].pending!, ini: x.ini,
			tied: k > 0 && flipAfter.has(all[k - 1].pid), tieImg: k > 0 ? coinArt(teamOfPid(all[k - 1].pid) ?? 'orange') : undefined, portrait: portraitCss(x.cs.hero), color: colorHex(x.p?.color ?? '') }));
	const teamOfPid = (pid: string) => { const p = $players.find((q: Player) => q.id === pid); return p ? pTeam(p) : ($ms.pieces?.[pid]?.team as 'orange' | 'blue' | undefined) ?? null; };
	// the planning dots in each player's colour: the enemy on the left, your team on the right (you last)
	$: h2dots = [...seatedWithCards.filter((p) => pTeam(p) !== viewTeam), ...seatedWithCards.filter((p) => pTeam(p) === viewTeam && p.id !== clientId), ...seatedWithCards.filter((p) => p.id === clientId)]
		.map((p) => ({ pid: p.id, team: pTeam(p), color: colorHex(p.color), ok: levelPhase ? !mustLevel(cards[p.id]) : isReady(cards[p.id]), portrait: cards[p.id] ? portraitCss(cards[p.id].hero) : '', hero: heroName(cards[p.id]?.hero ?? '') }));
	// ── the compact parts' layout (design px) ──
	// nameplates up in the top row (boards AND top bar compact): the enemy left of the bar, your team right of it, you last
	$: platesTop = compact && cTop;
	$: canvasW = vw / lay.s;
	$: meP = seated.find((p) => p.id === clientId) ?? null;
	$: npRight = meP && cards[clientId] ? [...h2allies, meP] : h2allies;
	$: npN = Math.max(h2enemies.length, npRight.length, 1);
	// the right column: your teammates, then the Chronicle — or, with the Chronicle in the corner, YOUR board in its slot
	$: colRight = cLog ? npRight : h2allies;
	// the room beside the bar: the canvas less the two corner buttons (82 each) and the gaps; plates aim for 190 wide
	$: topW = platesTop ? Math.round(Math.max(440, Math.min(560, canvasW - 200 - 2 * npN * 190))) : 640;
	$: npW = Math.round(Math.max(118, Math.min(210, (canvasW - 200 - topW - 2 * (npN - 1) * 8) / (2 * npN))));
	// the order bar just under the top bar (and its beam); the columns under that
	$: orderTop = cTop ? 62 : 100;
	$: colTop = orderTop + (cOrder ? 30 : 60) + (cOrder ? 26 : 34);
	// the Chronicle in the corner: beside the dash when there's room, else just above its left end
	$: DASH_W = 900 + (myPower === 'takahide' ? 84 : myPower === 'snorri' ? 100 : myPower === 'emmitt' ? 104 : myPower === 'ignatia' ? 92 : myPower === 'nebkher' ? 136 : myPower === 'razzle' ? 94 : myPower === 'gydion' ? 85 : myPower ? 60 : 0); // the dash's width (design px) without the ultimate's compartment (+ a 4★ hero's button)
	$: myUltOpen = !!mine && myUlt >= 0 && (mine.ultimate || ultReady);
	$: logRoom = canvasW / 2 - DASH_W / 2 - 14 - (myUltOpen ? 96 : 0) - 36;
	// the ultimate's compartment narrows the log beside the dash rather than lifting it above (down to 130 wide)
	$: logBeside = logRoom + (myUltOpen ? 96 : 0) >= 220 && logRoom >= 130;
	$: logW = logBeside ? Math.min(340, logRoom) : 300;
	// the host's Notes box, bottom-right: the same rule, less the docked hand's rack (HudDash slides the ring right by the
	// rack, which is as long as the hand) — it stays beside the dash and narrows to the room left, like the Chronicle;
	// only when even a narrow box won't fit does it go above the dash's right end
	let notesBig = false; // the notes' big writing window is open: it stands above the dash (the dash sits on a higher layer) and over the boards
	$: dockRack = dockHand && mine ? Math.max(56, 32 + 27 * handOrdered.length) : 0;
	$: notesRoom = canvasW / 2 - DASH_W / 2 - 14 - dockRack - 36;
	$: notesBeside = notesRoom >= (dockRack ? 120 : 220);
	$: notesW = notesBeside ? Math.min(340, notesRoom) : 300;
	// the card picked in your hand (armed to commit, or open to defend / discard): the action ring takes its colour
	const CARD_HUE: Record<string, string> = { RED: '#b8322f', BLUE: '#2a64c4', GREEN: '#2b8a43', GOLD: '#c9982f', SILVER: '#8d99a8' };
	$: ringCard = armed ?? (selected != null && previewSrc === 'hand' && mine?.hand.includes(selected) ? selected : null);
	// …otherwise, on your acting turn, every action that comes from the card you played takes THAT card's colour
	$: playedHue = mine && revealed && myTurnCard != null && (!!ringAsk || actor === clientId) ? CARD_HUE[heroCards(mine.hero)[myTurnCard]?.color ?? ''] ?? '' : '';
	$: ringColor = mine && ringCard != null ? CARD_HUE[heroCards(mine.hero)[ringCard]?.color ?? ''] ?? '' : playedHue;
	const itemBonus = (pid: string, act: string) => { const d = cards[pid] ? statDeltas(cards[pid]) : {}; return (act === 'attack' ? d.atk : act === 'defense' ? d.def : act === 'movement' ? d.move : 0) ?? 0; };
	// arm, then commit: a click on a hand card arms it, the action ring commits it; a click on the armed card reads it
	let armed: number | null = null;
	// what the armed card is for: commit (a click on a hand card, or Commit in its preview) or discard (Discard in the
	// preview — the ring then asks to confirm: "Discard <card>")
	let armedKind: 'commit' | 'discard' | 'place' = 'commit';
	// a card you retrieved left a gap in your turn slots: another hand card may take it, this turn only (× = leave it)
	$: gap = mine && revealed && !battlePhase ? openSlot(mine, turnIdx) : null;
	$: gapKey = gap != null ? `${$ms.round}-${$ms.turn}-${gap}-${mine?.open?.[gap]}` : '';
	let gapNo = '';
	$: canPlace = gap != null && !!mine?.hand.length;
	$: placing_ = canPlace && gapNo !== gapKey && !myAttack && !myForced; // hand taps pick the card for it
	function skipGap() { gapNo = gapKey; }
	function placeTake(idx: number) { if (!placing_ || (armed === idx && armedKind === 'place')) return false; armFor('place', idx); return true; }
	$: if (armed != null && (!mine || !mine.hand.includes(armed) || (armedKind === 'commit' && !canCommit) || (armedKind === 'place' && !canPlace))) armed = null;
	function armFor(kind: 'commit' | 'discard' | 'place', idx: number) { armed = idx; armedKind = kind; selected = null; playedArm = null; orderArm = null; if (powerArm?.op === 'snorriInscribe' && !powerArm.target) powerArm = null; }
	// Takahide's swap offer catches a hand pick from any hand style (fan, banners, the docked rack): true = taken
	function mateTake(idx: number) {
		if (em2Take(idx)) return true;
		if (placeTake(idx)) return true;
		if (!mateOff || (powerArm?.op === 'mateSwap' && powerArm.idx === idx)) return false;
		armMateSwap(idx, 'hand');
		return true;
	}
	function handCardClick2(idx: number) {
		if (autoRetract && !handUp && !dockHand) { handUp = true; return; }
		if (em2Take(idx)) return; // Alternative Timelines: this one is the second card
		if (placeTake(idx)) return;
		// Takahide offers a swap: a hand card goes in for the card you have in play (the ring confirms)
		if (mateOff && !(powerArm?.op === 'mateSwap' && powerArm.idx === idx)) { armMateSwap(idx, 'hand'); return; }
		if (canCommit && armed !== idx) { armed = idx; armedKind = 'commit'; playedArm = null; orderArm = null; return; }
		armed = null;
		preview(idx);
	}
	function commitArmed() {
		if (armed == null || !canCommit) return;
		session.cardAction({ kind: 'commit', pid: clientId, idx: armed });
		armed = null;
	}
	$: ultReady = !!mine && myUlt >= 0 && allowedMoves(mine, myUlt).includes('hand');
	function onUlt() {
		if (!mine || myUlt < 0) return;
		if (!mine.ultimate && ultReady) lvConfirm = { kind: 'take', idx: myUlt };
		else examineCard(mine.hero, myUlt);
	}
	const waitFor = (ps: Player[]) => (ps.length === 1 ? ps[0].name : `${ps.length} players`);
	// the ONE action, in a word (the same steps as the classic dash's action slot)
	$: order2 = ((): Order => {
		// game over: the ring brings the results (the victory card + battle report) back
		if ($ms.wonBy) return { label: 'Results', sub: 'Game over', kind: 'go', run: onResults };
		if (ringAsk) return playedHue ? { ...ringAsk, tint: true } : ringAsk;
		// a played card loaded from its preview: Retrieve (to the hand) / Discard — the ring confirms
		if (playedArm) { const a = playedArm; return { label: a.kind === 'retrieve' ? 'Retrieve' : 'Discard', sub: heroCards(a.hid)[a.idx]?.name, card: true, kind: a.kind === 'retrieve' ? 'go' : 'bad', pulse: true, run: () => runPlayed(a), cancel: () => (playedArm = null) }; }
		// a tap in the turn order: Nudge them / (host) Skip to their card
		if (orderArm) {
			const a = orderArm, who = pidName(a.pid), drop = dropArm;
			if (a.kind === 'point') return { label: 'Skip to', sub: heroName(cards[a.pid]?.hero ?? '') || who, kind: 'go', pulse: true, run: () => { pointAct(a.k); drop(); }, cancel: drop };
			if (nudgeLeft > 0) return { label: 'Nudge', sub: `in ${Math.ceil(nudgeLeft / 1000)} s`, kind: 'off', cancel: drop };
			return { label: 'Nudge', sub: who, kind: 'go', pulse: true, run: () => { session.nudge(a.pid); drop(); }, cancel: drop };
		}
		if (rzArm) { const a = rzArm; return { label: a.label, sub: a.sub, kind: 'bad', pulse: true, run: () => { a.run(); rzArm = null; }, cancel: () => (rzArm = null) }; }
		if (gyArm) { const a = gyArm; return { label: a.label, sub: a.sub, kind: 'go', pulse: true, run: () => { gyArm = null; a.run(); }, cancel: () => (gyArm = null) }; }
		if (gyPick) { const sp = spellOf(gyPick); return { label: 'Cast', sub: sp?.name, kind: 'go', pulse: true, run: gyCastGo, cancel: () => (gyPick = null) }; }
		if (powerArm) { const a = powerArm; return { label: a.label, sub: a.sub, kind: 'go', pulse: true, card: a.op === 'takaSwap' || a.op === 'mateSwap' || a.op === 'snorriInscribe', run: () => { session.cardAction({ kind: 'power', pid: clientId, op: a.op, order: a.order, target: a.target, idx: a.idx, src: a.src, dir: a.dir, color: a.color }); powerArm = null; snHeld = null; if (a.target) { runeFor = null; goldFor = null; } }, cancel: () => { powerArm = null; snHeld = null; if (a.target) { runeFor = null; goldFor = null; } } }; }
		// Time Warp names you: pick a resolved slot, then the ring swaps it in
		if (warpOff && mine) {
			if (warpPick != null) { const t = warpPick, i = mine.turns[t]; return { label: 'Swap in', sub: i != null ? heroCards(mine.hero)[i]?.name : '', card: true, kind: 'go', pulse: true, run: () => sendWarp(t), cancel: dropWarpPick }; }
			return { label: 'Time Warp', sub: 'Pick a resolved card', kind: 'wait' };
		}
		// a card chosen in its preview to discard (any time — a defence, or an effect): the ring asks once more
		if (armed != null && armedKind === 'discard' && mine) { const i = armed; return { label: 'Discard', sub: heroCards(mine.hero)[i]?.name, card: true, kind: 'bad', pulse: true, run: () => { defend(i); armed = null; }, cancel: () => (armed = null) }; }
		if (armed != null && armedKind === 'place' && mine && gap != null) { const i = armed; return { label: 'Place', sub: heroCards(mine.hero)[i]?.name, card: true, kind: 'go', pulse: true, run: () => { session.cardAction({ kind: 'place', pid: clientId, idx: i }); armed = null; }, cancel: () => (armed = null) }; }
		if (iCanRespawn) return { label: 'Respawn', kind: 'team', pulse: true, run: onRespawn };
		if (iMustEnter) return { label: 'Spawn hero', kind: 'team', pulse: true, run: onEnter };
		// attacked: Defeated until you discard a card (your defence); then the ring splits — Defended | Defeated
		if (myAttack) return myAttack.discarded
			? { label: 'Defended', kind: 'team', split: { left: { label: rzCrowdOn ? `Defended +${rzCrowd}` : 'Defended', run: () => answerAttack('defended') }, right: { label: 'Defeated', run: () => answerAttack('defeated') } } }
			: mrakPlayed != null ? { label: 'Defend', kind: 'team', split: { left: { label: 'Defend', run: armMrak }, right: { label: 'Defeated', run: () => answerAttack('defeated') } } }
			: { label: 'Defeated', sub: temporal ? 'Defend with Initiative' : rzCrowdOn ? `Crowd Control +${rzCrowd}` : undefined, subShort: rzCrowdOn && !temporal ? `+${rzCrowd}` : undefined, kind: 'bad', run: () => answerAttack('defeated') };
		// forced to discard: pick a card (it arms Discard, above); "…or die" can also take the defeat
		if (myForced && mrakPlayed != null && !forcedColor) { const nm = heroCards(mine?.hero ?? '')[mrakPlayed]?.name ?? 'Played card'; return myForced.die
			? { label: 'Discard', kind: 'team', split: { left: { label: 'Discard', run: armMrak }, right: { label: 'Defeated', run: () => forceAnswer(clientId, 'defeated') } } }
			: { label: 'Discard', sub: `or ${nm}`, subShort: nm, kind: 'go', run: armMrak }; }
		if (myForced) return myForced.die
			? { label: 'Defeated', sub: 'or discard', kind: 'bad', run: () => forceAnswer(clientId, 'defeated') }
			: forcedColor ? (hasForcedColor ? { label: 'Discard', sub: `A ${colName(forcedColor)} card`, subShort: colName(forcedColor), kind: 'wait', cancel: () => forceAnswer(clientId, 'cancel') } : { label: `No ${colName(forcedColor)}`, sub: 'card to discard', kind: 'go', run: () => forceAnswer(clientId, 'none') })
			: mine && mine.hand.length ? { label: 'Discard', sub: myForced.only === 'basic' ? 'A basic card' : myForced.only === 'nonbasic' ? 'A non-basic card' : 'Pick a card', subShort: myForced.only === 'basic' ? 'Basic' : myForced.only === 'nonbasic' ? 'Non-basic' : undefined, kind: 'wait' } : { label: 'No card', kind: 'go', run: () => forceAnswer(clientId, 'none') };
		if (myForcing) { const t = myForcing[0], more = Object.values($ms.forced ?? {}).filter((f) => f.by === clientId).length - 1; return { label: 'Waiting', sub: heroName(cards[t]?.hero ?? '') + (more > 0 ? ` +${more}` : ''), kind: 'wait', cancel: () => forceAnswer(t, 'cancel') }; }
		if (spawnWaiting.length) return { label: 'Waiting', sub: waitFor(spawnWaiting), kind: 'wait' };
		if (battlePhase) {
			if ($ms.battle?.remove) return { label: 'Waiting', sub: teamName($ms.battle.loser), kind: 'wait' };
			if (!levelPhase) return iAmHost ? { label: 'Level up', kind: 'lvl', run: startLevelUp } : { label: 'Waiting', sub: 'Host', kind: 'wait' };
			if (iMustLevel) return { label: 'Level up', kind: 'lvl', pulse: true, run: () => { deckOpen = true; deckTab = 'deck'; } };
			if (levelWaiting.length) return { label: 'Waiting', sub: waitFor(levelWaiting), kind: 'wait' };
			if (!iAmHost) return { label: 'Waiting', sub: 'Host', kind: 'wait' };
			return nextAsk ? { label: 'Next round', sub: 'Level-ups lock', kind: 'next', pulse: true, run: nextRound, cancel: () => askNext(false) }
				: { label: 'All done', sub: 'Next round?', kind: 'go', run: () => askNext(true) };
		}
		if (revealed) {
			// Alternative Timelines: both his cards are up — nobody acts until he returns one to his hand
			if (em2Pick) {
				if (em2Pick === clientId && mine) {
					if (em2Ret) { const keep = em2Ret === 1 ? mine.pending2 : mine.pending; return { label: 'Keep', sub: keep != null ? heroCards(mine.hero)[keep]?.name : '', card: true, kind: 'go', pulse: true, run: () => { em2Keep(em2Ret === 1 ? 2 : 1); em2Ret = null; }, cancel: () => (em2Ret = null) }; }
					return { label: 'Return', sub: 'Pick a card', kind: 'wait' };
				}
				return { label: 'Waiting', sub: `${heroName(cards[em2Pick]?.hero ?? '')} · choosing`, kind: 'wait', alt: iAmHost ? { label: 'Keep the first', run: () => em2Keep(1, em2Pick!) } : undefined };
			}
			// you retrieved a played card: another may take its slot (× = leave it empty)
			if (placing_ && gap != null) return { label: 'Place', sub: `Turn ${gap + 1}`, kind: 'wait', cancel: skipGap };
			// Emmitt's gold: Reverse time? (× = not this time)
			if (emAsk && actor === clientId) return { label: 'Reverse time', short: 'Reverse', sub: 'Next turn', card: true /* the phone pill keeps just the label */, kind: 'go', tint: true, pulse: true, run: () => session.cardAction({ kind: 'power', pid: clientId, op: 'emReverse' }), cancel: declineEm };
			// Time Capsule / Future Proof: take back this turn's discards? (× = no)
			if (capAsk) { const n = capBack.length; return { label: 'Retrieve', sub: `${n} discarded card${n === 1 ? '' : 's'}`, kind: 'go', pulse: true, run: () => session.cardAction({ kind: 'power', pid: clientId, op: 'capsule' }), cancel: declineCap }; }
			// your card names a lingering effect: on your turn the ring asks first (× = no effect), then End turn
			// Takahide's gold / Bushido: Swap opens his gold cards (the pick loads Swap · <gold> above); × = not this time
			if (actor === clientId && tkKind && tkNo !== fxKey) return { label: 'Swap', sub: tkKind === 'bushido' ? 'Bushido · gold card' : 'Gold card', subShort: 'Gold', kind: 'go', tint: true, pulse: true, run: () => (tkOpen = true), cancel: () => { tkNo = fxKey; tkOpen = false; } };
			// Diabolical Laughter: the laugh comes first ('if you do' — the swaps wait for it); × = no laugh this card
			if (actor === clientId && nkKind === 'laugh' && !nkLaughed && nkNoLaugh !== fxKey) return { label: 'Laugh', sub: nkTargets.length ? `${nkTargets.length} must discard` : 'Diabolically', kind: 'go', tint: true, pulse: true, run: () => session.cardAction({ kind: 'power', pid: clientId, op: 'nkLaugh' }), cancel: nkSkipLaugh };
			// Razzle: her card's chances come first, each with its own × (not this time): spawn doubles · retrieve ·
			// take bodies off · Crowd Control — then Twin Strike (her ultimate) once the attack has ended
			if (actor === clientId && myPower === 'razzle') {
				if (rzKind === 'spawn' && !rzSkipped('spawn', fxKey, rzNo)) return placingDouble != null ? { label: 'Place', sub: 'Tap a space', kind: 'wait', cancel: () => onArmDouble(null) }
					: { label: 'Spawn', sub: `${rzN} left`, kind: 'go', tint: true, pulse: true, run: () => (rzOpen = true), cancel: () => rzSkip('spawn') };
				if (rzKind === 'retrieve' && !rzSkipped('retrieve', fxKey, rzNo)) return { label: 'Retrieve', sub: `${rzN} card${rzN === 1 ? '' : 's'}`, kind: 'go', tint: true, pulse: true, run: () => (rzOpen = true), cancel: () => rzSkip('retrieve') };
				if (rzRem && !rzSkipped('remove', fxKey, rzNo)) return { label: 'Remove', sub: rzRem === 'all' ? 'Any of you' : 'Some of you', kind: 'go', tint: true, pulse: true, run: () => (rzOpen = true), cancel: () => rzSkip('remove') };
				if (rzKind === 'clear' && !rzSkipped('clear', fxKey, rzNo)) return { label: 'Remove doubles', sub: 'Crowd Control', kind: 'go', tint: true, pulse: true, run: rzClear, cancel: () => rzSkip('clear') };
				if (rzTw === 'offer' && !rzSkipped('twin', fxKey, rzNo)) return { label: 'Twin Strike', sub: 'Attack again', kind: 'go', tint: true, pulse: true, run: rzTwinGo, cancel: () => rzSkip('twin') };
				if (rzTw === 'live' && !rzSkipped('twin', fxKey, rzNo)) return { label: 'Twin Strike', sub: 'Another body · new target', kind: 'wait', cancel: () => rzSkip('twin') };
			}
			// Gydion: Prepare (or Wish) on his silver · Cast on a casting card (the book opens) · then the spell's follow-up;
			// each has its own × (not this time)
			if (actor === clientId && gyMine) {
				if (gyM === 'prepare' && !gySkipped('prep', fxKey, gyNo)) return gyWishOk
					? { label: 'Prepare', kind: 'go', split: { left: { label: 'Prepare', run: () => gyReq('gyPrepare'), icon: heroLogo('gydion'), bg: 'radial-gradient(circle at 80% 45%, #6f7c8c, #2a313b 80%)' }, right: { label: 'Wish', run: () => gyReq('gyWish'), icon: schoolIcon('wish'), bg: 'radial-gradient(circle at 20% 45%, #8a4fd1, #3a1660 80%)' } } }
					: { label: 'Prepare', sub: 'Spells', kind: 'go', tint: true, pulse: true, run: () => gyReq('gyPrepare'), cancel: () => gySkip('prep') };
				if (gyM === 'cast' && !gySkipped('cast', fxKey, gyNo)) return { label: 'Cast', sub: gySt.wishOpen === gyMark ? 'Any spell · Wish' : 'A spell', subShort: gySt.wishOpen === gyMark ? 'Any spell' : 'A spell', kind: 'go', tint: true, pulse: true, run: () => (gyOpen = true), cancel: () => gySkip('cast') };
				if (gyFollow?.kind === 'strike') return { label: 'Strike', sub: 'Up to 3 spells', subShort: 'Up to 3', kind: 'go', tint: true, pulse: true, run: () => (gyOpen = true), cancel: () => gyStrikeGo([]) };
				if (gyFollow?.kind === 'force') return { label: 'Discard', sub: 'Pick a hero', subShort: 'Pick', kind: 'go', tint: true, pulse: true, run: () => (gyOpen = true), cancel: () => gySkip('force') };
				if (gyFollow?.kind === 'drink') return { label: 'Retrieve', sub: 'A discard', subShort: 'Card', kind: 'go', tint: true, pulse: true, run: () => (gyOpen = true), cancel: () => gySkip('drink') };
				if (gyRaise.length) return { label: 'Raise', sub: 'Tap a spawn point', subShort: 'Tap a point', kind: 'wait', cancel: () => gySkip('raise') };
			}
			// his Name a colour / Crack cards: the ring opens his panel instead (confirming there switches the effect on)
			if (fxAsking && actor === clientId && (nkKind === 'name' || nkKind === 'crack')) return { label: nkKind === 'name' ? 'Name' : 'Crack', sub: nkKind === 'name' ? 'a colour' : 'reality', kind: 'go', tint: true, pulse: true, run: () => (nkOpen = true), cancel: fxNo };
			if (fxAsking && actor === clientId && mine && myTurnCard != null) { const c = myTurnCard; const hero = mine.hero; return { label: 'Effect?', sub: heroCards(hero)[c]?.name, card: true, kind: 'go', tint: true, run: () => (examine = { hid: hero, idx: c, pid: clientId }), cancel: fxNo }; }
			if (actor === clientId) return { label: 'End turn', kind: 'go', tint: true, pulse: true, run: endAct };
			if (canClaim) return { label: 'Go first', sub: `Tied with ${actorName}`, kind: 'team', run: claimTie, alt: iAmHost ? { label: 'Skip', run: endAct } : undefined };
			if (actor) return { label: 'Waiting', sub: actorName, kind: 'wait', alt: iAmHost ? { label: 'Skip', run: endAct } : undefined };
			// everyone has acted (turn 4: the minion battle comes next)
			if (!iAmHost) return { label: 'Waiting', sub: 'Host', kind: 'wait' };
			return isFinalTurn ? { label: 'Minion battle', kind: 'next', run: startBattle } : { label: 'Next turn', kind: 'next', run: onAdvanceTurn };
		}
		// Alternative Timelines: after the first card, a second? (× = just one this turn)
		if (em2Wants && mine) {
			if (em2Arm != null) return { label: 'Commit', sub: `${heroCards(mine.hero)[em2Arm]?.name ?? ''} · 2nd`, kind: 'go', pulse: true, run: em2Commit, cancel: () => (em2Arm = null) };
			if (em2Mode) return { label: 'Second card', sub: 'Pick from hand', kind: 'wait', cancel: () => (em2Mode = false), alt: { label: 'Take back', run: takeBack } };
			return { label: 'Second card', sub: 'Alternative Timelines', kind: 'go', pulse: true, run: em2Start, cancel: em2One, alt: { label: 'Take back', run: takeBack } };
		}
		if (myReady) return { label: 'Take back', sub: mine?.pending2 != null ? 'Both cards' : `${readyCount} of ${seatedWithCards.length} in`, kind: 'quiet', run: takeBack };
		if (armed != null && armedKind === 'commit' && canCommit && mine) return { label: 'Commit', sub: heroCards(mine.hero)[armed]?.name, card: true, kind: 'go', pulse: true, run: commitArmed, cancel: () => (armed = null) };
		if (mine && !mine.hand.length) return { label: 'Waiting', kind: 'wait' };
		if (!mine) return { label: 'Watching', sub: `${readyCount} of ${seatedWithCards.length} in`, kind: 'wait' };
		return { label: 'Commit', kind: 'off' };
	})();
	const markArt = (k: 'poison' | 'bounty') => icon(`marker_${k}`);
	const canUndoNow = session.canUndo;
</script>

<!-- Escape closes the card view (its scrim never has focus, and the dialog inside stops keys) -->
<svelte:window on:pointerdown={onWindowDown} on:keydown={(e) => { if (e.key === 'Escape' && (examine || selected != null)) { if (examine) examine = null; else closePreview(); e.preventDefault(); } }} bind:innerWidth={winW} bind:innerHeight={winH} />

<!-- controls shared by the desktop dash and the phone dash -->
{#snippet plate(p: Player, cs: PlayerCardState, w = npW)}
	<Nameplate {cs} runes={runeMap[p.id]} runeFx={dashFx} spells={spellMap[p.id] ?? null} doubt={doubtMap[p.id] ?? null} onSpell={openSpell(p.id)} name={p.name} color={colorHex(p.color)} team={pTeam(p)} {turnIdx} {revealed} ready={isReady(cards[p.id] ?? cs)} me={p.id === clientId} width={w}
		fx={!!fxFor(p.id, slotIdx(cs, turnIdx))} onOpen={() => (overlayId = p.id)} onSlot={(e, t) => peekSlot(e, cs, t)} />
{/snippet}
<!-- a 4★ hero's own button, at the size its dash gives it -->
{#snippet powerBtn(size: number)}
	{#if myPower === 'ignatia'}
		<IgnatiaCoin {size} phone={mobile} face={$ms.tieBreaker} split={igSplit} ult={!!mine?.ultimate} ready={igReady} used={igUsed} flames={dashFx} art={(t) => coinArt(t)} onPress={armIgnatiaFlip} />
	{:else if myPower === 'takahide' && mine}
		<TakaGold {size} cs={mine} kind={tkKind} bind:open={tkOpen} {turnIdx} fx={dashFx} phone={mobile} onPick={tkPick} />
	{:else if myPower === 'emmitt'}
		<EmmittClock {size} phone={mobile} mode={em2Wants || (mine?.pending2 != null && !revealed) ? 'green' : emMode} fx={dashFx} ready={em2Wants} onPress={em2Start} label={em2Wants ? 'Alternative Timelines: play a second card' : ''} />
	{:else if myPower === 'nebkher'}
		<NebkherEye {size} phone={mobile} fx={dashFx} ult={!!mine?.ultimate} kind={nkKind} doubt={nkDoubt} enemies={nkEnemies} laughed={nkLaughed} swapsLeft={nkLeft} stolen={nkStolen}
			targets={nkTargets.map((t) => heroName(cards[t]?.hero ?? ''))} crackDir={nkCrackDir} crackPick={nkCrackPick} namePick={nkNamePick} bind:open={nkOpen} onLaugh={nkArmLaugh} onSwap={nkSwapNow} onName={nkName} onCrack={nkCrackSet} onSteal={nkStealSet} onRead={nkRead} />
	{:else if myPower === 'razzle'}
		<RazzleTop {size} phone={mobile} fx={dashFx} sparkle={$boardPrefs.sparkle} ult={!!mine?.ultimate} kind={rzKind} bodies={rzBodies} left={rzN} discard={mine?.discard ?? []} picking={placingDouble}
			removes={rzRem} twin={rzTw} bind:open={rzOpen} onFace={onArmDouble} onClear={rzClear} onRetrieve={rzRetrieve} onRemove={rzRemoveBody} onRemoveAll={rzRemoveAll} onTwin={rzTwinGo} />
	{:else if myPower === 'gydion'}
		<GydionBook {size} phone={mobile} fx={dashFx} ult={!!mine?.ultimate} mode={gyBtnMode} school={gySchool} left={gyBookL.filter((x) => x !== 'wish').length} wishes={gySt.wish ?? 0}
			label={gyM === 'prepare' ? 'Spellbook · Prepare Spells' : gyM === 'cast' ? 'Spellbook · cast a spell' : 'Spellbook'} onPress={() => (gyOpen = !gyOpen)} />
	{:else if myPower === 'snorri'}
		<SnorriRunes {size} bind:open={snOpen} runes={snRunes} {turnIdx} second={snSecond} ult={!!mine?.ultimate} canEdit={snEdit} canSecond={snCan2} fx={dashFx} phone={mobile} {land} reading={selected != null} handUp={snHandUp} onDraft={snDraft} onSecond={snPickSecond} />
	{/if}
{/snippet}
{#snippet radiusCtl()}
	<span class="radwrap">
					<button class="radbtn" class:on={myRadius > 0} on:click={() => (radiusOpen = !radiusOpen)} title={myRadius ? `Radius ${myRadius} showing — click to change or clear` : 'Show an area radius around your hero'} aria-label="Area radius">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke-dasharray="3 2.4" /><circle cx="12" cy="12" r="4.2" /><circle cx="12" cy="12" r="1.2" fill="currentColor" stroke="none" /></svg>
						<b>{myRadius || '–'}</b>
					</button>
					{#if radiusOpen}
						<div class="radpop">
							<div class="toklbl">Area radius</div>
							<div class="radvis" role="group" aria-label="Who sees it">
								<button class:on={!$radiusPrivate} on:click={() => setPrivacy(false)} title="Everyone sees your radius">Public</button>
								<button class:on={$radiusPrivate} on:click={() => setPrivacy(true)} title="Only you see it — nothing is shared or logged">Private</button>
							</div>
							<div class="radgrid">
								{#each [1, 2, 3, 4, 5, 6, 7, 8] as n}
									<button class="radn" class:on={myRadius === n} on:click={() => setRadius(n)}>{n}</button>
								{/each}
							</div>
							<div class="tokfoot">
								<span class="tokhint">Clears at end of turn</span>
								<button class="tokclear" disabled={!myRadius} on:click={() => setRadius(0)}>Clear</button>
							</div>
						</div>
					{/if}
				</span>
{/snippet}
<!-- a companion on the shelf looks like the piece on the board: a hex in your colour with its crest (Pyro / Turret) -->
{#snippet compIcon(letter: string, art: string | undefined = COMP_ART[letter])}
	<svg class="compico" viewBox="-50 -50 100 100" aria-hidden="true">
		<polygon points="0,-48 41.6,-24 41.6,24 0,48 -41.6,24 -41.6,-24" fill={colorHex(myColor)} stroke="#0b1220" stroke-width="3" stroke-linejoin="round" />
		<polygon points="0,-40 34.6,-20 34.6,20 0,40 -34.6,20 -34.6,-20" fill="#0d1118" />
		{#if art}<clipPath id="compico-hex"><polygon points="0,-40 34.6,-20 34.6,20 0,40 -34.6,20 -34.6,-20" /></clipPath><image href={art} x={-40 * COMP_HALF} y={-40 * COMP_HALF} width={80 * COMP_HALF} height={80 * COMP_HALF} clip-path="url(#compico-hex)" />{:else if letter === 'T'}<use href="#crest-gun" x="-29" y="-29" width="58" height="58" />{:else if letter === 'P'}<use href="#crest-dragon" x="-29" y="-29" width="58" height="58" />{:else}<text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-size="40" fill="#f6ead2">{letter}</text>{/if}
	</svg>
{/snippet}
{#snippet tokenCtl()}
	<div class="tokwrap">
		<button class="tokbtn" class:on={tokenDrawer} disabled={!shelf.length} on:click={() => (tokenDrawer = !tokenDrawer)} title={shelf.length ? 'Tokens and Markers' : 'Your hero has no tokens or markers'}>
			{#if !shelf.length}<span class="tokglyph">◈</span>{:else if shelf[0].letter}{@render compIcon(shelf[0].letter)}{:else if TOKEN_ART[shelf[0].key]}{@render compIcon('', TOKEN_ART[shelf[0].key])}{:else}<img src={shelf[0].img} alt="" />{/if}
			{#if myTokenCount}<span class="tokct">{myTokenCount}</span>{/if}
		</button>
		{#if tokenDrawer}
			<div class="tokdrawer">
				<div class="toklbl">Tokens and Markers</div>
				<div class="tokgrid">
					{#each shelf as it (it.key)}
						{@const left = leftOf(it.key)}
						<button class="tok {it.cls}" class:out={left === 0} disabled={left === 0} on:click={() => armToken(it)} title={left === 0 ? `${it.title} — all in play` : it.title}>
							{#if it.letter}{@render compIcon(it.letter)}{:else if TOKEN_ART[it.key]}<span class="tokart">{@render compIcon('', TOKEN_ART[it.key])}</span>{:else}<img src={it.img} alt="" />{/if}{#if it.label}<span class="toktag">{it.label}</span>{/if}
							{#if left !== Infinity}<span class="tokleft">{left}</span>{/if}
						</button>
					{/each}
				</div>
				<div class="tokfoot">
					<span class="tokhint">Pick one · tap a hex to place</span>
					<button class="tokclear" disabled={!myTokenCount} on:click={clearTokens} title="Remove every token and marker you've placed">Clear</button>
				</div>
			</div>
		{/if}
	</div>
{/snippet}
{#snippet actionBody()}
		{#if iCanRespawn}
			<button class="act tohand" style={teamVars(myTeam)} on:click={onRespawn}>⤴ Respawn</button>
		{:else if iMustEnter}
			<button class="act tohand spawnglow" style={teamVars(myTeam)} on:click={onEnter}>⤴ Spawn hero</button>
		{:else if myAttack}
			{#if myAttack.discarded}<button class="act tohand" style={teamVars(myTeam)} on:click={() => answerAttack('defended')}>🛡 Defended</button>{/if}
			<button class="act takeback" on:click={() => answerAttack('defeated')}>Defeated</button>
		{:else if myForced}
			<span class="waithost">{myForced.die ? 'Discard a card — or:' : forcedColor ? `Discard a ${colName(forcedColor)} card, if able` : myForced.only === 'basic' ? 'Discard a basic card' : myForced.only === 'nonbasic' ? 'Discard a non-basic card' : 'Discard a card'}</span>
			{#if myForced.die}<button class="act takeback" on:click={() => forceAnswer(clientId, 'defeated')}>Defeated</button>
			{:else if mine && !mine.hand.length}<button class="act" on:click={() => forceAnswer(clientId, 'none')}>No card</button>{/if}
		{:else if myForcing}
			<span class="waithost">Waiting for {heroName(cards[myForcing[0]]?.hero ?? '')} to discard…</span>
			<button class="act takeback" on:click={() => myForcing && forceAnswer(myForcing[0], 'cancel')}>Call off</button>
		{:else if spawnWaiting.length}
			<span class="waithost">Waiting for {spawnWaiting.map((p) => p.name).join(', ')} to spawn…</span>
		{:else}

		{#if fxAsking && fxStage === 'ask'}
			<span class="fxq">Activate effect?</span>
			<span class="fxrow2"><button class="fxb yes" on:click={() => (fxStage = 'pick')}>Yes</button><button class="fxb" on:click={fxNo}>No</button></span>
		{:else if fxAsking}
			<span class="fxrow2">
				{#each ['turn', 'next', 'round'] as d}
					<button class="fxb dur" class:on={myTurnDur === d} on:click={() => fxPickDur(d as EffectDur)} title={DUR_LABEL[d as EffectDur]}>{d === 'turn' ? 'Turn' : d === 'next' ? 'Next' : 'Round'}</button>
				{/each}
				<button class="fxb x" on:click={() => (fxStage = 'ask')} title="Back">✕</button>
			</span>
		{:else if battlePhase && iAmHost}
			<!-- after the battle every card is back in hand (nothing is "revealed" any more),
			     so the level-up phase gets its own branch: the host moves on to the next round -->
			{#if $ms.battle?.remove}
				<span class="waithost">Waiting for the {teamName($ms.battle.loser)} to remove {$ms.battle.remove} minion{$ms.battle.remove === 1 ? '' : 's'}…</span>
			{:else if !levelPhase}
				<button class="act primary" on:click={startLevelUp}>Level Up ⬆</button>
			{:else if levelWaiting.length}
				<span class="waithost" title="Level-ups are forced while a hero can afford them">Waiting for {levelWaiting.map((p) => p.name).join(', ')} to level up…</span>
			{:else}
				{#if nextAsk}<button class="act primary" on:click={nextRound}>Sure? Level-ups lock →</button><button class="act" on:click={() => (nextAsk = false)}>✕</button>
				{:else}<button class="act primary" on:click={() => (nextAsk = true)}>Next round →</button>{/if}
			{/if}
		{:else if battlePhase}
			<span class="waithost">Waiting for host…</span>
		{:else if revealed && actor === clientId}
			<button class="act primary" on:click={endAct}>End turn →</button>
		{:else if revealed && actor}
			<span class="waithost">{actorName} is acting…</span>
			{#if canClaim}<button class="act primary" on:click={claimTie} title="You tied with {actorName}: your team chooses who goes first">Go first</button>{/if}
			{#if iAmHost}<button class="act takeback" on:click={endAct} title="Skip their turn (they're away)">Skip</button>{/if}
		{:else if revealed && iAmHost}
			{#if !isFinalTurn}
				<button class="act primary" on:click={onAdvanceTurn}>Next turn →</button>
			{:else}
				<button class="act primary" on:click={startBattle}>Minion Battle</button>
			{/if}
		{:else if revealed}
			<span class="waithost">Waiting for host…</span>
		{:else if myReady}
			<button class="act takeback" on:click={takeBack}>↩ Take back</button>
		{/if}
		{/if}
{/snippet}

{#if $ms.cards}
	<!-- ───────── phone: the other players, a sideways-scrolling strip ───────── -->
	{#if mobile}
		{#if land && lHas}
			<button class="sgrip l" class:shut={lShut} use:shelfDrag={{ side: 'left', open: !lShut, set: setL, drag: (v) => (lDrag = v) }} on:click={() => setL(lShut)} aria-label={lShut ? 'Show the other players' : 'Hide the other players'}>
				<svg viewBox="0 0 24 24"><path d={lShut ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'} /></svg>
			</button>
		{/if}
		<div class="mstrip" class:p2={phone2} class:land class:dense={land && h2enemies.length + h2allies.length >= 5} style={land ? slide('left', lShut, lDrag) : ''}
			use:shelfDrag={{ side: 'left', open: !lShut, set: setL, drag: (v) => (lDrag = land && lHas ? v : null) }}>
			{#each phone2 ? [...h2enemies, ...h2allies] : others as p (p.id)}
				{@const cs = viewCards[p.id]}
				{#if cs}
					{@const ini = initOf(cs, revealed, p.id)}
					{@const cfx = fxFor(p.id, slotIdx(cs, turnIdx))}
					<div class="mpc" class:fxon={effects.some((e) => e.pid === p.id)} class:fally={phone2 && p.id === h2allies[0]?.id && h2enemies.length > 0} style="{teamVars(pTeam(p))} --fxc:{colorOf(p.id)}" role="button" tabindex="0" on:click={() => (overlayId = p.id)} on:keydown={(e) => e.key === 'Enter' && (overlayId = p.id)}>
						<span class="mpic">{#if phone2}<svg class="lring" viewBox="0 0 50 50" aria-hidden="true">{#each Array(8) as _, i (i)}<path d={lvArc(i)} class:on={i < levelOf(cs) || (i === 7 && cs.ultimate)} class:ult={i === 7} />{/each}</svg>{/if}<PlayerIcon hero={cs.hero} team={pTeam(p)} color={colorHex(p.color)} size={phone2 ? '24px' : '28px'} ring={2} ult={cs.ultimate} /></span>
						<span class="mpn"><b>{p.name}</b><small>{heroName(cs.hero)}</small></span>
						<span class="mlv">{#if !phone2}<em>Lv {levelOf(cs)}</em>{/if}<i class="mini" class:off={ini == null}>{@html CLOCK}<b>{ini ?? '–'}</b></i></span>
						<span class="mcard fxwrap" class:fx={!!cfx} style="--fxc:{colorOf(p.id)}"><TurnSlot heroId={cs.hero} played={cs.turns[turnIdx]} pending={cs.pending} isCurrent {revealed} peekable={p.id === clientId} examinable on:click={(e) => peekSlot(e, cs, turnIdx)} />{#if runeNow[p.id]}<span class="mrune"><RuneMark rune={runeNow[p.id]} size={13} on fx={false} /></span>{/if}{#if doubtMap[p.id]}<span class="mdoubt"><DoubtChip color={doubtMap[p.id]} size={13} mini /></span>{/if}</span>
						{#if phone2}<span class="msb"><StatBubbles {cs} size={land ? 15 : 17} /></span>
						{:else}<span class="msx">{#each allStats(cs) as r}<span class:up={r.delta > 0}>{#if r.delta > 0}<span class="pp">{#each Array(r.delta) as _}<i></i>{/each}</span>{/if}<img src={statImg(r.key)} alt={r.label} /></span>{/each}</span>{/if}
					</div>
				{/if}
			{/each}
		</div>
	{:else if !hud2}
	<!-- ───────── right side: the OTHER players ───────── -->
		<div class="ppanel" class:dense class:withdash={!!mine && dashUnderPanel} style={dashVars}>
			<div class="pptitle">
				Players
				<span class="phasetag" class:resolve={revealed} class:counting={countdownActive}>
					{revealed ? `Revealed · Turn ${$ms.turn}` : countdownActive ? `Revealing… ${countdownLabel}` : `Planning · Turn ${$ms.turn} · ${readyCount}/${seatedWithCards.length} ready`}
				</span>
			</div>
			{#each others as p (p.id)}
				{@const cs = viewCards[p.id]}
				{@const st = statusMap[p.id] ?? EMPTY_STATUS}
				{#if p.id === firstBlueId}<div class="ppdiv"></div>{/if}
				<!-- a row opens that player's board; a face-up card inside previews directly -->
				<div class="prow" class:ultrow={cs?.ultimate} style="--tint:{teamTint(p)}; {teamVars(pTeam(p))}" role="button" tabindex="0"
					on:click={() => (overlayId = p.id)} on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && (overlayId = p.id)}>
					<div class="prtop">
						<PlayerIcon hero={cs?.hero ?? ''} team={pTeam(p)} color={colorHex(p.color)} size="2rem" ring={2} ult={!!cs?.ultimate}>
							{#if cs?.ultimate}<span class="crown">♛</span>{/if}
						</PlayerIcon>
						<span class="pmid">
							<span class="pname">
								{p.name}<em>Lv {cs ? levelOf(cs) : 1}</em>
								{#if cs}<span class="coin" title="Coins">{cs.coins}</span>{/if}
								{#if cs && cs.discard.length}<span class="dchip" title="Cards in discard pile"><i class="trashi">{@html TRASH}</i>{cs.discard.length}</span>{/if}
								{#if st.poison}<span class="statmk pois" title="Poison"><img src={icon('marker_poison')} alt="" /></span>{/if}
								{#if st.bounty}<span class="statmk bnty" title="Bounty"><img src={icon('marker_bounty')} alt="" /></span>{/if}
							</span>
							<span class="phero">{cs ? heroName(cs.hero) : ''}</span>
						</span>
						{#if cs && dense}
							<span class="dslot">
								<span class="fxwrap" class:fx={!!fxFor(p.id, slotIdx(cs, turnIdx))} style="--fxc:{colorOf(p.id)}"><TurnSlot heroId={cs.hero} played={cs.turns[turnIdx]} pending={cs.pending} isCurrent {revealed} peekable={p.id === clientId} examinable on:click={(e) => peekSlot(e, cs, turnIdx)} />{#if runeNow[p.id]}<span class="mrune"><RuneMark rune={runeNow[p.id]} size={13} on fx={false} /></span>{/if}{#if doubtMap[p.id]}<span class="mdoubt"><DoubtChip color={doubtMap[p.id]} size={13} mini /></span>{/if}</span>
							</span>
						{/if}
						{#if cs && isSkipped(cs)}<span class="skiptag" title="No cards left — skipped this turn">skip</span>
						{:else if cs && !revealed}<span class="rdot" class:on={isReady(cs)} title={isReady(cs) ? 'Ready' : 'Not ready'}></span>{/if}
						<!-- this turn's initiative (card + upgrades), once revealed — sits above the radius stat -->
						{#if cs}
							{@const ini = initOf(cs, revealed, p.id)}
							<span class="initb" class:off={ini == null} title="Initiative this turn">
								<i class="inicon">{@html CLOCK}</i><b>{ini ?? '–'}</b>
							</span>
						{/if}
					</div>
					{#if cs}
						<div class="pstats">
							{#each allStats(cs) as r}
								<span class="pstat" class:up={r.delta > 0}>
									<span class="stripes">{#each Array(r.delta) as _}<span class="stripe"></span>{/each}</span>
									<img src={icon(r.icon)} alt={r.label} />
									<b>{r.delta > 0 ? '+' + r.delta : '–'}</b>
								</span>
							{/each}
						</div>
						{#if !dense}
							<div class="pturns">
								{#each [0, 1, 2, 3] as t}
									<span class="fxwrap" class:fx={!!fxFor(p.id, slotIdx(cs, t))} style="--fxc:{colorOf(p.id)}"><TurnSlot heroId={cs.hero} played={cs.turns[t]} pending={cs.pending} isCurrent={t === turnIdx} {revealed} label={ROMAN[t]} peekable={p.id === clientId} examinable on:click={(e) => peekSlot(e, cs, t)} /></span>
								{/each}
								<!-- discard: the most recent card, count below (like your dash) -->
								<span class="pdisc" title="Discard pile">
									<span class="trashw">{@html TRASH}</span>
									{#if cs.discard.length}
										<span class="pdcard">{#if p.id !== clientId && isHidden(cs, cs.discard[cs.discard.length - 1])}<CardBack hero={cs.hero} />{:else}<Card heroId={cs.hero} card={heroCards(cs.hero)[cs.discard[cs.discard.length - 1]]} />{/if}</span>
										<span class="pdct">{cs.discard.length}</span>
									{/if}
								</span>
							</div>
						{/if}
					{/if}
				</div>
			{/each}
		</div>

	{/if}


	<!-- ───────── 2.0 HUD: the order row, the side columns (the enemy left · your teammates + the Chronicle right) ───────── -->
	{#if hud2 && !mobile}
		<div class="h2helm">
			<div class="h2order" style="top:{orderTop}px">
				<HudOrder planning={!revealed || levelPhase} title={levelPhase ? 'Levelling' : 'Planning'} doneWord={levelPhase ? 'done' : 'ready'} countdown={countdownActive ? countdownLabel : ''} dots={h2dots} order={h2order} bonus={itemBonus} tieArt={coinArt($ms.tieBreaker)}
					compact={cOrder} runeAt={runeNow} reversed={turnReversed} me={clientId} small={h2order.length > 4} acting={em2Pick && revealed ? -1 : actAt} canPoint={iAmHost} onPoint={pickOrder} onNudge={armNudge} onRead={(pid, hid, idx) => (examine = { hid, idx, pid })} />
			</div>
			{#if platesTop}
				<!-- nameplates either side of the compact top bar: the enemy on the left, your team on the right (you last) -->
				<div class="nprow l" style="right:calc(50% + {topW / 2 + 10}px)">
					{#each h2enemies as p (p.id)}{@const cs = viewCards[p.id]}{#if cs}{@render plate(p, cs)}{/if}{/each}
				</div>
				<div class="nprow r" style="left:calc(50% + {topW / 2 + 10}px)">
					{#each npRight as p (p.id)}{@const cs = viewCards[p.id] ?? cards[p.id]}{#if cs}{@render plate(p, cs)}{/if}{/each}
				</div>
			{/if}
			<div class="h2col l" class:tight={h2tight} class:np={compact} style="top:{colTop}px">
				{#if !platesTop}
					{#each h2enemies as p (p.id)}
						{@const cs = viewCards[p.id]}
						{#if cs}{#if compact}{@render plate(p, cs, 344)}{:else}<HudBoard {cs} own={p.id === clientId} runes={runeMap[p.id]} runeFx={dashFx} spells={spellMap[p.id] ?? null} onSpell={openSpell(p.id)} ether={etherMap[p.id] ?? null} onEther={openEther(p.id)} doubt={doubtMap[p.id] ?? null} name={p.name} color={colorHex(p.color)} team={pTeam(p)} {turnIdx} {revealed} ready={isReady(cards[p.id] ?? cs)} compact={h2compact} small={h2tight}
							fxAt={(t) => !!fxFor(p.id, slotIdx(cs, t))} onOpen={() => (overlayId = p.id)} onSlot={(e, t) => peekSlot(e, cs, t)} />{/if}{/if}
					{/each}
				{/if}
			</div>
			<div class="h2col r" class:tight={h2tight} class:np={compact} style="top:{colTop}px">
				{#if !platesTop}
					{#each colRight as p (p.id)}
						{@const cs = viewCards[p.id]}
						{#if cs}{#if compact}{@render plate(p, cs, 344)}{:else}<HudBoard {cs} own={p.id === clientId} runes={runeMap[p.id]} runeFx={dashFx} spells={spellMap[p.id] ?? null} onSpell={openSpell(p.id)} ether={etherMap[p.id] ?? null} onEther={openEther(p.id)} doubt={doubtMap[p.id] ?? null} name={p.name} color={colorHex(p.color)} team={pTeam(p)} {turnIdx} {revealed} ready={isReady(cards[p.id] ?? cs)} compact={h2compact} small={h2tight}
							fxAt={(t) => !!fxFor(p.id, slotIdx(cs, t))} onOpen={() => (overlayId = p.id)} onSlot={(e, t) => peekSlot(e, cs, t)} />{/if}{/if}
					{/each}
				{/if}
				{#if !cLog}<Chronicle log={$ms.log ?? []} who={chronWho} fx={chronFx} host={iAmHost} canUndo={$canUndoNow} team={viewTeam} small={h2tight} onUndo={() => session.undo()} onRead={readFx} />{/if}
			</div>
			{#if cLog}
				<div class="h2log" style="width:{logW}px; bottom:{logBeside ? 12 : 116}px">
					<Chronicle compact log={$ms.log ?? []} who={chronWho} fx={chronFx} host={iAmHost} canUndo={$canUndoNow} team={viewTeam} onUndo={() => session.undo()} onRead={readFx} />
				</div>
			{/if}
			{#if iAmHost}
				<div class="h2notes" class:big={notesBig} style="width:{notesW}px; bottom:{notesBeside && !notesBig ? 12 : 116}px">
					<HostNotes bind:big={notesBig} notes={$ms.notes ?? []} round={$ms.round} turn={$ms.turn} onAdd={addNote} onDrop={dropNote} />
				</div>
			{/if}
		</div>
	{/if}

	<!-- ───────── overlay: a player's whole board ───────── -->
	{#if phone2 && overlayId && ovPlayer && viewCards[overlayId]}
		{@const pcs = viewCards[overlayId]}
		{@const pid = ovPlayer.id}
		<PhoneBoard cs={pcs} own={pid === clientId} runes={runeMap[pid]} runeFx={dashFx} spells={spellMap[pid] ?? null} onSpell={openSpell(pid)} ether={etherMap[pid] ?? null} onEther={openEther(pid)} doubt={doubtMap[pid] ?? null} name={ovPlayer.name} color={colorHex(ovPlayer.color)} team={pTeam(ovPlayer)} {turnIdx} {revealed} status={statusMap[pid] ?? EMPTY_STATUS} {markArt}
			fxAt={(t) => !!fxFor(pid, slotIdx(pcs, t))} onStatus={(k) => toggleStatus(pid, k)} onSlot={(e, t) => peekSlot(e, pcs, t)}
			onRead={(list, at) => (examine = { hid: pcs.hero, idx: list[at], pid, list: list.map((i) => ({ hid: pcs.hero, idx: i, pid })) })} onClose={() => (overlayId = null)} />
	{:else if overlayId && ovPlayer && viewCards[overlayId]}
		{@const cs = viewCards[overlayId]}
		{@const oh = cs.hero}
		{@const od = heroCards(oh)}
		{@const oid = ovPlayer.id}
		{@const ost = statusMap[oid] ?? EMPTY_STATUS}
		{@const own = oid === clientId}
		<div class="scrim" on:click={() => (overlayId = null)} on:keydown={(e) => e.key === 'Escape' && (overlayId = null)} role="presentation">
			<!-- the hero's art sits faintly behind the board -->
			<div class="modal board" style="{teamVars(pTeam(ovPlayer))} --bgimg:url('{heroSplash(oh)}')" on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				<div class="mhead">
					<PlayerIcon hero={oh} team={pTeam(ovPlayer)} color={colorHex(ovPlayer.color)} size="3rem" ult={cs.ultimate} />
					<div class="mtitle">
						<div class="mnm hero">{heroName(oh)}</div>
						<div class="mtt" style="color:{teamTint(ovPlayer)}">{heroTitle(oh)} · {ovPlayer.name} · Lv {levelOf(cs)}</div>
					</div>
					{#if cs.ultimate && ultimateIndex(oh) >= 0}
						<button class="ultchip" on:click={() => examineCard(oh, ultimateIndex(oh))} title="Ultimate — click to enlarge">
							<span class="ultchip-card"><Card heroId={oh} card={od[ultimateIndex(oh)]} /></span>
							<span class="ultchip-tx"><b>Ultimate Unlocked</b><em>{od[ultimateIndex(oh)]?.name}</em></span>
						</button>
					{/if}
					<span class="coin lg" title="Coins">{cs.coins}</span>
					<button class="ix" on:click={() => (overlayId = null)}>✕</button>
				</div>
				<div class="statusctl">
					<span class="sclbl">Status</span>
					<!-- one of each marker exists: tap to put it on this player (it leaves anyone else), tap again to remove -->
					<button class="sctog pois" class:on={!!ost.poison} aria-pressed={!!ost.poison} on:click={() => toggleStatus(oid, 'poison')}>
						<img src={icon('marker_poison')} alt="" /><span>Poison</span>
					</button>
					<button class="sctog bnty" class:on={!!ost.bounty} aria-pressed={!!ost.bounty} on:click={() => toggleStatus(oid, 'bounty')}>
						<img src={icon('marker_bounty')} alt="" /><span>Bounty</span>
					</button>
					{#if doubtMap[oid]}<DoubtChip color={doubtMap[oid]} size={15} />{/if}
					{#if etherMap[oid]}<EtherChip count={etherMap[oid].length} size={15} label onOpen={() => openEther(oid)(etherMap[oid])} />{/if}
				</div>
				<div class="stats6">
					{#each allStats(cs) as r}
						<div class="stat6" class:up={r.delta > 0}>
							<div class="stripes">{#each Array(r.delta) as _}<span class="stripe"></span>{/each}</div>
							<img class="si" src={statImg(r.key)} alt={r.label} />
							<div class="sv">{r.delta > 0 ? '+' + r.delta : '–'}</div>
							<div class="slbl">{r.label}</div>
						</div>
					{/each}
				</div>
				<!-- the four turns, then the discard pile at the same size -->
				<div class="turns">
					{#each [0, 1, 2, 3] as t}
						<div class="tbox" class:current={t === turnIdx} style="--tint:{teamTint(ovPlayer)}">
							<div class="tlabel">Turn {t + 1}{#if runeMap[oid]}{@const rs = runeMap[oid]}{@const r = rs?.at[t] ?? null}<span class="tlrune"><RuneMark rune={r} size={24} on={t === turnIdx && !!r} second={!!r && rs?.second === r} fx={dashFx} /></span>{/if}{#if spellMap[oid]?.[t]}<span class="tlrune sp"><SpellMark spells={spellMap[oid][t]} size={24} now={t === turnIdx} onOpen={openSpell(oid)} /></span>{/if}</div>
							<div class="tslot">
								<span class="tbroman">{ROMAN[t]}</span>
								<span class="fxwrap" class:fx={!!fxFor(oid, slotIdx(cs, t))} style="--fxc:{colorOf(oid)}"><TurnSlot heroId={oh} played={cs.turns[t]} pending={cs.pending} isCurrent={t === turnIdx} {revealed} back={!own && isHidden(cs, cs.turns[t])} veil={own && isHidden(cs, cs.turns[t])} peekable={oid === clientId} examinable on:click={(e) => peekSlot(e, cs, t)} /></span>
								
							</div>
						</div>
					{/each}
					<div class="tbox disc" style="--tint:{teamTint(ovPlayer)}">
						<div class="tlabel">Discard{#if cs.discard.length}<span class="ct">{cs.discard.length}</span>{/if}</div>
						<div class="tslot discwrap" role="group" aria-label="Discard pile" on:pointerenter={(e) => cs.discard.length > 1 && discEnter(e, oid)} on:pointerleave={discLeave}>
							<span class="tbroman trash">{@html TRASH}</span>
							{#if cs.discard.length}
								<!-- one card: open it straight away; several: fan them out to choose -->
								<button class="dstack" on:click={() => pileTap(cs, oh, own, oid)} title={cs.discard.length === 1 ? 'Preview' : 'Show the discard pile'}>
									{#each cs.discard.slice(-3) as i, di (i)}
										<span class="dsk" style="--i:{di}; --n:{Math.min(3, cs.discard.length)}">{#if !own && isHidden(cs, i)}<span class="fdb" style="display:block; width:100%; aspect-ratio:1192 / 1664; border-radius:6%; overflow:hidden"><CardBack hero={oh} /></span>{:else}<Card heroId={oh} card={od[i]} />{/if}</span>
									{/each}
								</button>
								{#if discOpen === oid}
									<div class="discpop">
										{#each cs.discard.filter((i) => own || !isHidden(cs, i)) as i (i)}
											<button class="dpc" on:click={() => openDiscard(oh, i, own)} title={own ? 'Preview (you can recover it to your hand)' : 'Preview'}><Card heroId={oh} card={od[i]} /></button>
										{/each}
									</div>
								{/if}
							{/if}
						</div>
					</div>
				</div>
				<!-- removed cards: small, across the whole bottom row -->
				<div class="removedrow">
					<div class="ilabel">Removed <span class="ct">{cs.removed.length}</span></div>
					<div class="rrow">
						{#each cs.removed as i (i)}<button class="rmini" on:click={() => (examine = { hid: oh, idx: i })}><Card heroId={oh} card={od[i]} /></button>{/each}
						{#if !cs.removed.length}<span class="empty-note">—</span>{/if}
					</div>
				</div>
			</div>
		</div>
	{/if}

	<!-- ───────── examine one card ───────── -->
	{#if examine}
		<div class="scrim2" on:click={() => (examine = null)} on:keydown={(e) => e.key === 'Escape' && (examine = null)} role="presentation">
			<div class="bigwrap" role="dialog" aria-modal="true" tabindex="-1" on:click|stopPropagation on:keydown|stopPropagation>
				<div class="exrow" class:multi={!!exList}>
					{#if exList}<button class="pvnav prev" on:click={() => stepExamine(-1)} aria-label="Previous card">‹</button>{/if}
					<div class="bigcard" class:fxon={!!examineFx} style="--fxc:{examine.pid ? colorOf(examine.pid) : '#fde047'}"
						on:pointerdown={(e) => (exSwipeX = e.clientX)} on:pointerup={exSwipeEnd} on:pointercancel={() => (exSwipeX = null)} role="presentation"><Card heroId={examine.hid} card={heroCards(examine.hid)[examine.idx]} /></div>
					{#if exList}<button class="pvnav next" on:click={() => stepExamine(1)} aria-label="Next card">›</button>{/if}
				</div>
				{#if exList}<span class="exdots">{#each exList as c, i (i)}<i class:on={i === exPos}></i>{/each}</span>{/if}
				{#if examine.pid && (canFx || examineFx)}
					<!-- a played card: Activate effect (then how long) or Discard; a live effect can be ended -->
					<div class="fxctl">
						{#if examineFx}
							<span class="fxstate">Effect active · <b>{fxLabel(examineFx)}</b></span>
							{#if canFx}<button class="fxend" on:click={() => endFx(examineFx)}>End effect</button>{/if}
							{#if canDiscardEx}<button class="fxret" on:click={() => playedAction('retrieve')}>Retrieve</button><button class="fxdisc" on:click={() => playedAction('discard')}>Discard</button>{/if}
						{:else if fxOpen}
							<div class="fxdurs">
								{#each ['turn', 'next', 'round'] as d}
									<button class="fxdur" class:on={examineDetected === d} on:click={() => examine?.pid && activateFx(examine.pid, examine.hid, examine.idx, d as EffectDur)} title={examineDetected === d ? 'From the card text' : ''}>
										{DUR_LABEL[d as EffectDur]}{#if examineDetected === d}<i>✦</i>{/if}
									</button>
								{/each}
							</div>
							<button class="fxend" on:click={() => (fxOpen = false)} title="Back">✕</button>
						{:else}
							<button class="fxgo" on:click={() => (fxOpen = true)}>Activate effect</button>
							{#if canDiscardEx}<button class="fxret" on:click={() => playedAction('retrieve')}>Retrieve</button><button class="fxdisc" on:click={() => playedAction('discard')}>Discard</button>{/if}
						{/if}
					</div>
				{/if}
			</div>
		</div>
	{/if}

	<!-- ───────── desktop deck: upgrade tree + every card as a banner ───────── -->
	{#if deckOpen && mine && !mobile}
		<DeckView cs={mine} teamStyle={teamVars(myTeam)} player={myName} onClose={() => { deckOpen = false; deckSel = null; }}
			levelPhase={levelPhase} onMove={(i, to) => moveTo(i, to)}
			onTake={(i) => session.cardAction({ kind: 'take', pid: clientId, idx: i })}
			onSwap={(i) => session.cardAction({ kind: 'swap', pid: clientId, idx: i })}
			onPreview={(i) => mine && examineCard(mine.hero, i)} />
	{/if}

	<!-- the host swapping a Takahide's gold (Game lobby → Gold): pick one from the deck, the action ring confirms -->
	{#if goldFor && cards[goldFor]}
		<div class="runefix" class:dk={!mobile}>
			<TakaGold modal phone={mobile} cs={cards[goldFor]} {turnIdx} fx={false} title="{pidName(goldFor)}'s gold" onPick={tkPickHost} onClose={() => (goldFor = null)} />
		</div>
	{/if}

	<!-- the host setting a Snorri's runes (Game lobby → Runes): tap two to swap, the action ring confirms -->
	{#if runeFor && cards[runeFor]}
		<div class="runefix" class:dk={!mobile}>
			<RunePanel variant="modal" title="{pidName(runeFor)}'s runes" runes={runesOf($ms, runeFor)} bind:draft={runeDraft} {turnIdx} canEdit fx={false} onClose={() => (runeFor = null)} />
		</div>
	{/if}

	<!-- the host editing another player's deck (free moves, no coins) -->
	{#if deckFor && forCs}
		{@const fid = deckFor}
		{#if mobile}
			<PhoneDeck cs={forCs} free teamStyle={teamVars(forTeam)} player={forName}
				onClose={() => (deckFor = null)}
				onCoins={(d) => session.cardAction({ kind: 'hostCoins', pid: clientId, target: fid, delta: d })}
				onMove={(i, to) => session.cardAction({ kind: 'hostMove', pid: clientId, target: fid, idx: i, to })}
				onAsk={() => {}} onRead={(i) => forCs && examineCard(forCs.hero, i)} />
		{:else}
		<DeckView cs={forCs} free teamStyle={teamVars(forTeam)} player={forName}
			onClose={() => (deckFor = null)}
			onCoins={(d) => session.cardAction({ kind: 'hostCoins', pid: clientId, target: fid, delta: d })}
			onMove={(i, to) => session.cardAction({ kind: 'hostMove', pid: clientId, target: fid, idx: i, to })}
			onTake={() => {}} onSwap={() => {}} onPreview={(i) => forCs && examineCard(forCs.hero, i)} />
		{/if}
	{/if}

	<!-- ───────── phone deck view: tabs across the four zones ───────── -->
	{#if deckOpen && mine && mobile && phone2}
		<PhoneDeck cs={mine} {levelPhase} teamStyle={teamVars(myTeam)} onClose={() => { deckOpen = false; deckSel = null; }}
			onMove={(i, to) => moveTo(i, to)} onAsk={(kind, idx) => (lvConfirm = { kind, idx })} onRead={(i) => mine && examineCard(mine.hero, i)} />
	{/if}
	{#if deckOpen && mine && mobile && !phone2}
		{@const dh = mine.hero}
		{@const split = handSplit(mine)}
		{@const selZone = deckSel != null ? zoneOf(mine, deckSel) : null}
		{@const selInGrid = deckSel != null && myGrid.flat().some((g) => g.idx === deckSel)}
		<div class="scrim" on:click={() => { deckOpen = false; deckSel = null; }} on:keydown={(e) => e.key === 'Escape' && (deckOpen = false)} role="presentation">
			<div class="deckmodal" class:mob={mobile} style={teamVars(myTeam)} on:click|stopPropagation on:keydown|stopPropagation role="dialog" aria-modal="true" tabindex="-1">
				<div class="mhead">
					<span class="mav" style="--tint:{ORANGE}"><img src={heroLogo(dh)} alt="" /></span>
					<div class="mtitle">
						<div class="mnm">{heroName(dh)} · Deck<em class="lvtag">Lv {levelOf(mine)}</em></div>
						<div class="mtt">{mobile ? 'Tap a card, then choose where it goes' : 'Select a card, then send it to your hand, upgrade area or removed pile'}</div>
					</div>
					<button class="ix" on:click={() => { deckOpen = false; deckSel = null; }}>✕</button>
				</div>
				<div class="dklv" class:hot={iMustLevel}>
					<span class="coin lg" title="Coins">{mine.coins}</span>
					{#if levelOf(mine) >= 8}Max level — ultimate active
					{:else if iMustLevel}⬆ Level up! {levelOf(mine)} → {levelOf(mine) + 1} costs {levelCost(levelOf(mine))} · pick a glowing card
					{:else if levelPhase && (mine.roundPicks ?? []).length}Levelled up · swap this round's pick until the round ends
					{:else if levelPhase}Not enough coins · +1 pity coin at round end
					{:else}Next level costs {levelCost(levelOf(mine))}{/if}
				</div>
				{#if mobile}
					<div class="dktabs" role="tablist">
						{#each [['hand', 'Hand', mine.hand.length], ['deck', 'Deck', deckCards(mine).length], ['upgrade', 'Upgrade', mine.upgrade.length], ['removed', 'Removed', mine.removed.length]] as [k, lbl, n] (k)}
							<button class="dktab {k}" class:on={deckTab === k} role="tab" aria-selected={deckTab === k} on:click={() => (deckTab = k as typeof deckTab)}>{lbl}<b>{n}</b></button>
						{/each}
					</div>
				{/if}

				<!-- HAND (phones): shelves — basics · your colours · ultimate -->
				{#if mobile && deckTab === 'hand'}
					{@const cols = colourSlots(dh, split.rest)}
					<div class="hshelves">
						<div class="hshelf">
							<div class="hs-h"><span>Basics</span><em>🔒 always in hand</em></div>
							<div class="hs-pair">
								{#each split.basics as i (i)}
									<button class="hs-card basic {heroCards(dh)[i]?.color === 'GOLD' ? 'g' : 's'}" on:click={() => examineCard(dh, i)} title="Tap to preview">
										<Card heroId={dh} card={heroCards(dh)[i]} /><span class="dklock">🔒</span>
									</button>
								{/each}
							</div>
						</div>
						<div class="hshelf">
							<div class="hs-h"><span>Your colours</span><em>swap as you level up</em></div>
							<div class="hs-tri">
								{#each cols.slots as sl (sl.color)}
									<div class="hs-col" style="--c:{sl.hex}">
										<span class="hs-pill">{sl.label}{sl.idx != null ? ` · ${ROMAN[(heroCards(dh)[sl.idx]?.level ?? 1) - 1]}` : ''}</span>
										{#if sl.idx != null}
											<button class="hs-card col" class:sel={deckSel === sl.idx} on:click={() => (deckSel = sl.idx)}><Card heroId={dh} card={heroCards(dh)[sl.idx]} /></button>
										{:else}
											<div class="hs-empty">—</div>
										{/if}
									</div>
								{/each}
							</div>
							{#if cols.extra.length}
								<div class="hs-extra">
									{#each cols.extra as i (i)}<button class="hs-card" class:sel={deckSel === i} on:click={() => (deckSel = i)}><Card heroId={dh} card={heroCards(dh)[i]} /></button>{/each}
								</div>
							{/if}
						</div>
						{#if myUlt >= 0}
							{@const ultReady = allowedMoves(mine, myUlt).includes('hand')}
							<div class="hs-ult" class:on={mine.ultimate}>
								<button class="hs-ultthumb" on:click={() => examineCard(dh, myUlt)} title="Tap to preview your ultimate"><Card heroId={dh} card={heroCards(dh)[myUlt]} /></button>
								<div class="hs-ultinfo">
									<b>Ultimate · {heroCards(dh)[myUlt]?.name}</b>
									<div class="hs-lv">{#each Array(8) as _, k (k)}<i class:on={k < levelOf(mine) || (k === 7 && ultReady)} class:rdy={k === 7 && ultReady}></i>{/each}</div>
									<span>{mine.ultimate ? 'Unlocked · tap to read' : 'Unlocks at level 8 · tap to preview'}</span>
								</div>
								{#if mine.ultimate && allowedMoves(mine, myUlt).includes('deck')}
									<button class="act ghost sm" on:click={() => moveTo(myUlt, 'deck')}>↺ Undo</button>
								{:else if mine.ultimate}
									<span class="hs-seal">★</span>
								{:else if allowedMoves(mine, myUlt).includes('hand')}
									<button class="act sm ultbtn" on:click={() => (lvConfirm = { kind: 'take', idx: myUlt })}>Unlock ★</button>
								{:else}
									<span class="hs-seal">🔒</span>
								{/if}
							</div>
						{/if}
					</div>
				{/if}

				<!-- UPGRADE DECK grid (fixed positions; status shows where each card is) -->
				{#if !mobile || deckTab === 'deck'}
				<div class="dklabel">Upgrade deck — Tier II &amp; III <span class="ct">{deckCards(mine).length} in deck</span></div>
				<div class="dkgrid">
					{#each phoneCells(myGrid) as row}
						{#each row as cell (cell.color + cell.level + cell.first)}
							{#if cell.idx >= 0}
								{@const z = zoneOf(mine, cell.idx)}
								<button class="dkcard" class:zpick={canTakeNow(mine, cell.idx)} class:sel={deckSel === cell.idx} class:zhand={z === 'hand'} class:zupg={z === 'upgrade'} class:zrem={z === 'removed'} class:zdeck={z === null}
									on:click={() => (deckSel = cell.idx)} on:dblclick={() => examineCard(dh, cell.idx)}>
									<Card heroId={dh} card={heroCards(dh)[cell.idx]} />
									{#if z === 'hand'}<span class="dkbadge hand">In hand</span>
									{:else if z === 'upgrade'}<span class="dkbadge upg">Upgrade</span>
									{:else if z === 'removed'}<span class="dkbadge rem">Removed</span>{/if}
								</button>
							{:else}
								<div class="dkcard empty"></div>
							{/if}
						{/each}
					{/each}
				</div>
				{/if}

				<!-- UPGRADE + REMOVED zones -->
				<div class="dkzones">
					{#if !mobile || deckTab === 'upgrade'}
					<div class="dkzone upg">
						<div class="dklabel">
							Upgrade area <span class="ct">{mine.upgrade.length}</span>
							<span class="zhint">stat growth · hidden from others</span>
							<span class="zgrow">
								{#each allStats(mine).filter((r) => r.delta > 0) as r}
									<span class="growchip"><img src={icon(r.icon)} alt={r.label} />+{r.delta}</span>
								{/each}
							</span>
						</div>
						<div class="dkrow">
							{#each mine.upgrade as i (i)}
								{@const it = heroCards(dh)[i]?.item}
								<button class="dkcard sm" class:sel={deckSel === i} on:click={() => (deckSel = i)} on:dblclick={() => examineCard(dh, i)}>
									<Card heroId={dh} card={heroCards(dh)[i]} />
									{#if statIcon(it)}<span class="dkitem"><img src={statIcon(it)} alt="" />+1</span>{/if}
								</button>
							{/each}
							{#if !mine.upgrade.length}<span class="empty-note">Cards you skip on level-up go here</span>{/if}
						</div>
					</div>
					{/if}
					{#if !mobile || deckTab === 'removed'}
					<div class="dkzone rem">
						<div class="dklabel">Removed <span class="ct">{mine.removed.length}</span> <span class="zhint">open to all players</span></div>
						<div class="dkrow">
							{#each mine.removed as i (i)}
								<button class="dkcard sm" class:sel={deckSel === i} on:click={() => (deckSel = i)} on:dblclick={() => examineCard(dh, i)}>
									<Card heroId={dh} card={heroCards(dh)[i]} />
								</button>
							{/each}
							{#if !mine.removed.length}<span class="empty-note">Drop cards taken out of play here</span>{/if}
						</div>
					</div>
					{/if}
				</div>

				<!-- action bar: destinations for the selected card -->
				{#if deckSel != null}
					<div class="dkbar">
						<span class="dksel">Selected · {heroCards(dh)[deckSel]?.name}</span>
						<!-- one row: preview · destinations · cancel -->
						<div class="dkacts">
							{#if mobile}<button class="act ghost sm" on:click={() => examineCard(dh, deckSel!)}>Preview</button>{/if}
							{#if canTakeNow(mine, deckSel)}
								{@const tw = twinOf(dh, deckSel)}
								<button class="act tohand sm lvtake" on:click={() => (lvConfirm = { kind: 'take', idx: deckSel! })}>Take{#if tw >= 0 && heroCards(dh)[tw]?.item} · +1 <img src={statIcon(heroCards(dh)[tw]?.item)} alt="" />{/if}</button>
							{:else if levelPhase && swapSource(mine, deckSel) != null}
								<button class="act tohand sm lvtake" on:click={() => (lvConfirm = { kind: 'swap', idx: deckSel! })}>Swap to this path</button>
							{:else}
							{@const ok = allowedMoves(mine, deckSel)}
							{#if ok.includes('hand')}<button class="act tohand sm" on:click={() => moveTo(deckSel!, 'hand')}>→ Hand</button>{/if}
							{#if ok.includes('upgrade')}<button class="act sm" on:click={() => moveTo(deckSel!, 'upgrade')}>→ Upgrade</button>{/if}
							{#if ok.includes('deck')}<button class="act todeck sm" on:click={() => moveTo(deckSel!, 'deck')}>→ Deck</button>{/if}
							{#if ok.includes('removed')}<button class="act danger sm" on:click={() => moveTo(deckSel!, 'removed')}>→ Remove</button>{/if}
							{/if}
							<button class="act ghost sm" on:click={() => (deckSel = null)}>Cancel</button>
						</div>
					</div>
				{/if}
			</div>
		</div>
	{/if}

	<!-- the level-up / ultimate choice (the desktop deck has its own; this one serves the phone deck and the dash's Unlock) -->
	{#if gyMine && gyOpen}
		<div class="gywrap" class:dk={!mobile} class:ph={mobile} use:outside={{ on: gyOpen, close: () => (gyOpen = false) }}><SpellbookWindow bind:open={gyOpen} phone={mobile} ult={!!mine?.ultimate} wishes={gySt.wish ?? 0} book={gyBookL} gone={gySt.gone ?? []} struck={gySt.struck ?? []}
			prepared={!!gySt.prep} options={gyOpts} acting={gyActing} preparing={gyM === 'prepare'} picked={gyPick} nums={(id) => spellNums($ms, clientId, id)} follow={gyFollow} onPick={gyPickSpell} onStrike={gyStrikeGo} onForce={gyForceArm} onDrink={gyDrinkGo} /></div>
	{/if}
	{#if bookFor && bookOpen && cards[bookFor]}
		<div class="gywrap host" class:dk={!mobile} class:ph={mobile} use:outside={{ on: bookOpen, close: () => (bookOpen = false) }}><SpellbookWindow bind:open={bookOpen} phone={mobile} host={pidName(bookFor)} ult={!!cards[bookFor].ultimate} wishes={bookSt.wish ?? 0}
			book={bookSpells($ms, bookFor)} gone={bookSt.gone ?? []} struck={bookSt.struck ?? []} prepared={!!bookSt.prep} nums={(id) => spellNums($ms, bookFor ?? '', id)}
			onFix={(spell, on) => gyFix({ spell, on })} onWish={(n) => gyFix({ wish: n })} /></div>
	{/if}
	{#if lvConfirm && mine && (mobile || !deckOpen)}
		<div class="lvwrap" class:dk={!mobile}><LevelConfirm cs={mine} idx={lvConfirm.idx} kind={lvConfirm.kind} teamStyle={teamVars(myTeam)} onConfirm={confirmLevel} onCancel={() => (lvConfirm = null)} /></div>
	{/if}

	<!-- Alternative Timelines: both his cards are up; he taps the one to RETURN to his hand, the ring confirms the keep -->
	{#if tlCards.length && revealed && !curtain && mine}
		<div class="tlpick" class:ph={mobile}>
			<div class="tlh"><b>Alternative Timelines</b><span>Tap the card to return to your hand</span></div>
			<div class="tlcards">
				{#each tlCards as t (t.w)}
					<button class="tlc" class:ret={em2Ret === t.w} class:keep={em2Ret != null && em2Ret !== t.w} on:click={() => (em2Ret = em2Ret === t.w ? null : t.w)}>
						<Card heroId={mine.hero} card={heroCards(mine.hero)[t.ci]} />
						<em class="tlt">{em2Ret === t.w ? 'Return to hand' : em2Ret != null ? 'Keep' : ''}</em>
					</button>
				{/each}
			</div>
		</div>
	{/if}

	<!-- ───────── centered preview of a picked hand card ───────── -->
	{#if mine && selected != null}
		<div class="pvscrim" on:click={closePreview} on:keydown={(e) => e.key === 'Escape' && closePreview()} role="presentation"></div>
		<div class="pvwrap" role="presentation" style={dashVars}>
			{#if pvList.length > 1}<button class="pvnav prev" on:click={() => stepPreview(-1)} aria-label="Previous card">‹</button>{/if}
			<div class="pvcard" style="--glow:{cardGlow(mine.hero, selected)}" on:pointerdown={swipeStart} on:pointerup={swipeEnd} on:pointercancel={() => (swipeX = null)} role="presentation">
				<div class="pvflip" class:up={committing}>
					<div class="pvface front"><Card heroId={mine.hero} card={heroCards(mine.hero)[selected]} /></div>
					<div class="pvface back"><CardBack hero={mine.hero} /></div>
				</div>
			</div>
			{#if pvList.length > 1}<button class="pvnav next" on:click={() => stepPreview(1)} aria-label="Next card">›</button>{/if}
		</div>
		<!-- actions sit in the freed space below the hand -->
		<div class="pvbar" style={dashVars}>
			{#if pvList.length > 1}<span class="pvdots">{#each pvList as c (c)}<i class:on={c === selected}></i>{/each}</span>{/if}
			{#if previewSrc === 'discard'}
				<button class="act tohand" style={teamVars(myTeam)} on:click={() => pullBack(selected!)}>Recover to hand</button>
			{:else}
				<!-- 2.0 HUD: the choice goes to the action ring, which asks to confirm; classic: straight away -->
				{#if canCommit}<button class="act tohand" style={teamVars(myTeam)} on:click={() => (hud2 || phone2 ? armFor('commit', selected!) : commit(selected!))}>Commit{hud2 || phone2 ? '' : ` · Turn ${$ms.turn}`}</button>{/if}
				{#if canPlace && gap != null && mine?.hand.includes(selected!)}<button class="act tohand" style={teamVars(myTeam)} on:click={() => armFor('place', selected!)}>Place · Turn {gap + 1}</button>{/if}
				<!-- discard any time, as often as effects demand -->
				{#if mine?.hand.includes(selected!)}<button class="act discard" on:click={() => (hud2 || phone2 ? armFor('discard', selected!) : defend(selected!))}>Discard</button>{/if}
			{/if}
			<button class="act" on:click={closePreview}>Close</button>
		</div>
	{/if}

	<!-- ───────── bottom: hand floats ABOVE the dashboard (unless docked) ───────── -->
	{#if mine && mobile}
		<!-- ───────── phone: hand tips above a compact dash ───────── -->
		{#if bannerHand}
			<!-- hand as banners (the ultimate lives in the dash); hidden = tucked to the right edge, markers showing -->
			<div class="bstack" class:p2={phone2} class:land use:handSort={handSortOpts}>
				{#each handOrdered as idx (idx)}
					<div class="bwrap" data-h={idx} class:tucked={autoRetract && bannerOpen !== idx}>
						<CardBanner heroId={mine.hero} {idx} sel={selected === idx} on:click={() => bannerTap(idx, () => { if (!mateTake(idx)) preview(idx); })} />
					</div>
				{/each}
			</div>
		{:else}
			<div class="tray mob" class:p2={phone2} class:land class:retracted class:spread={spreadHand} use:handSort={handSortOpts}>
				{#each handOrdered as idx, k (idx)}
					{@const f = fan(k, handOrdered.length)}
					<button class="hc" data-h={idx} class:armed={phone2 && armed === idx} style="--rot:{spreadHand ? 0 : f.rot}deg; --y:{spreadHand ? 0 : f.y}px" on:click={() => (phone2 ? handCardClick2(idx) : handCardClick(idx))}>
						<Card heroId={mine.hero} card={heroCards(mine.hero)[idx]} />
					</button>
				{/each}
			</div>
		{/if}
		{#if phone2}
			{#if land}
				<button class="sgrip r" class:shut={rShut} use:shelfDrag={{ side: 'right', open: !rShut, set: setR, drag: (v) => (rDrag = v) }} on:click={() => setR(rShut)} aria-label={rShut ? 'Show your dash' : 'Hide your dash'}>
					<svg viewBox="0 0 24 24"><path d={rShut ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7'} /></svg>
				</button>
			{/if}
			<PhoneDash {land} shut={rShut} drag={rDrag} onShelf={setR} onDrag={(v) => (rDrag = v)} cs={mine} swapOffer={!!mateOff} runes={runeMap[clientId]} runeFx={dashFx} power={myPower ? powerBtn : undefined} color={colorHex(myColor)} team={myTeam === 'blue' ? 'blue' : 'orange'} {turnIdx} {revealed} ini={myInit} fxAt={(t) => !!fxFor(clientId, slotIdx(mine, t))}
				deckCount={deckCards(mine).length} levelUp={iMustLevel} ultIdx={myUlt} {ultReady} order={order2} {ringColor} autoHide={autoRetract}
				handStyle={bannerHand ? 'banners' : spreadHand ? 'spread' : 'fan'} {pingArmed} radius={radiusCtl} tokens={tokenCtl}
				onMe={() => (overlayId = clientId)} onSlot={(e, t) => peekSlot(e, mine, t)} onDiscPick={(i) => openDiscard(mine.hero, i, true)}
				onDeck={() => (deckOpen = true)} {onUlt} {onPing} onAutoHide={toggleRetract} onStyle={cycleHandStyle} />
		{:else}
		<div class="mdash" class:ultdash={mine.ultimate} style={teamVars(myTeam)}>
			<div class="mdl">
				<div class="mdtop">
					<button class="mdme" on:click={() => (overlayId = clientId)} title="Open your board"><PlayerIcon hero={mine.hero} team={myTeam ?? 'orange'} color={colorHex(myColor)} size="32px" ring={2} ult={mine.ultimate} /></button>
					<button class="mdid" on:click={() => (overlayId = clientId)}><b>{myName}</b><small>{heroName(mine.hero)}<em>Lv {levelOf(mine)}</em></small></button>
				</div>
				<span class="msx">{#each allStats(mine) as r}<span class:up={r.delta > 0}>{#if r.delta > 0}<span class="pp">{#each Array(r.delta) as _}<i></i>{/each}</span>{/if}<img src={statImg(r.key)} alt={r.label} /></span>{/each}</span>
			</div>
			<!-- middle: turn slots, and under them the action (Take back / Activate effect? / Next turn) -->
			<div class="mmid">
			<div class="mslots">
				{#each [0, 1, 2, 3] as t}
					{@const dfx = fxFor(clientId, slotIdx(mine, t))}
					<span class="msl fxwrap" class:fx={!!dfx} style="--fxc:{colorOf(clientId)}"><TurnSlot heroId={mine.hero} played={mine.turns[t]} pending={mine.pending} isCurrent={t === turnIdx} {revealed} label={ROMAN[t]} peekable examinable on:click={(e) => peekSlot(e, mine, t)} /></span>
				{/each}
				<span class="msep"></span>
				<span class="msl mdisc discwrap" role="group" aria-label="Discard pile">
					{#if mine.discard.length}
						<button class="mdstack" on:click={() => (mine.discard.length === 1 ? openDiscard(mine.hero, mine.discard[0], true) : discTap('dash'))} title="Discard">
							<Card heroId={mine.hero} card={heroCards(mine.hero)[mine.discard[mine.discard.length - 1]]} />
							<span class="ds-count">{mine.discard.length}</span>
						</button>
						{#if discOpen === 'dash'}
							<div class="discpop up">
								{#each mine.discard as i (i)}
									<button class="dpc" on:click={() => openDiscard(mine.hero, i, true)}><Card heroId={mine.hero} card={heroCards(mine.hero)[i]} /></button>
								{/each}
							</div>
						{/if}
					{:else}<span class="mtrash">{@html TRASH}</span>{/if}
				</span>
				<button class="msl mdeck" class:lvup={iMustLevel} on:click={() => (deckOpen = true)} title="Your deck — {deckCards(mine).length} cards"><span class="mdeck-card"><CardBack hero={mine.hero} /></span><b>{deckCards(mine).length}</b></button>
			</div>
			<div class="mact">{@render actionBody()}</div>
			</div>
			<div class="mbtns">
				<span class="mb" class:off={myInit == null} title="Your initiative this turn"><i class="inicon">{@html CLOCK}</i><b>{myInit ?? '–'}</b></span>
				{@render radiusCtl()}
				<button class="mb" class:on={!autoRetract} on:click={toggleRetract} aria-label="Show / hide hand" title={autoRetract ? 'Hand hidden — tap to show' : 'Hand shown — tap to hide'}>
					<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
						<rect x="4.5" y="2.5" width="8" height="11" rx="1.4" fill="rgba(9,13,22,.9)" transform="rotate(-9 8.5 8)" />
						<rect x="11.5" y="2.5" width="8" height="11" rx="1.4" fill="rgba(9,13,22,.9)" transform="rotate(9 15.5 8)" />
						<path d="M2.5 15.5h19" />
						{#if autoRetract}<path d="M9 18.5l3 3 3-3" />{:else}<path d="M9 21.5l3-3 3 3" />{/if}
					</svg>
				</button>
				<button class="mb" class:on={bannerHand || spreadHand} on:click={cycleHandStyle} aria-label="Hand style: fan, spread or banners" title={bannerHand ? 'Banners — tap to fan the cards' : spreadHand ? 'Spread — tap for banners' : 'Fanned — tap to spread'}>
					<svg viewBox="0 0 24 24" fill="rgba(9,13,22,.9)" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true">
						{#if bannerHand}
							<path d="M3 4.5h18v4H3z" /><path d="M3 10h18v4H3z" /><path d="M3 15.5h18v4H3z" /><path d="M7 4.5v15" fill="none" />
						{:else if spreadHand}
							<rect x="1.5" y="6" width="6.2" height="10" rx="1.2" /><rect x="8.9" y="6" width="6.2" height="10" rx="1.2" /><rect x="16.3" y="6" width="6.2" height="10" rx="1.2" />
						{:else}
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" transform="rotate(-22 12 21)" />
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" transform="rotate(22 12 21)" />
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" />
						{/if}
					</svg>
				</button>
				{@render tokenCtl()}
				<!-- undo is the host's; red so it reads apart, disabled for everyone else -->
				<button class="mb undo" disabled={!iAmHost || !$canUndoS} on:click={() => session.undo()} title={iAmHost ? 'Undo the last move this turn' : 'Only the host can undo'} aria-label="Undo">↶</button>
			</div>
		</div>
		{/if}
	{:else if mine && hud2}
		{#if !dockHand}
			<div class="tray h2" class:retracted class:spread={spreadHand} use:handSort={handSortOpts}>
				{#each handOrdered as idx, k (idx)}
					{@const f = fan(k, handOrdered.length)}
					<button class="hc" data-h={idx} class:armed={armed === idx} style="--rot:{spreadHand ? 0 : f.rot}deg; --y:{spreadHand ? 0 : f.y * lay.s}px"
						on:click={() => handCardClick2(idx)} on:pointerenter={raiseHand} on:pointerleave={lowerHandSoon}>
						<Card heroId={mine.hero} card={heroCards(mine.hero)[idx]} />
					</button>
				{/each}
			</div>
		{/if}
		<div class="h2dash">
			<HudDash drawer={myPower === 'snorri' ? snOpen : undefined} drawerTight={canvasW / 2 < DASH_W / 2 + 70 + Math.max(myUltOpen ? 96 : 0, dockRack)} cs={mine} swapOffer={!!mateOff} runes={runeMap[clientId]} runeFx={dashFx} power={myPower ? powerBtn : undefined} name={myName} color={colorHex(myColor)} team={myTeam === 'blue' ? 'blue' : 'orange'} {turnIdx} {revealed} ini={myInit} marks={statusMap[clientId] ?? EMPTY_STATUS} {markArt}
				ultIdx={myUlt} {ultReady} deckCount={deckCards(mine).length} levelUp={iMustLevel} order={order2} fxAt={(t) => !!fxFor(clientId, slotIdx(mine, t))}
				autoHide={autoRetract} spread={spreadHand} docked={dockHand} hand={handOrdered} onReorder={reorderHand} rowMax={h2rowMax} {ringColor} {armed} {pingArmed} discOpen={discOpen === 'dash'} radius={radiusCtl} tokens={tokenCtl}
				onMe={() => (overlayId = clientId)} onCoins={changeCoins} onSlot={(e, t) => peekSlot(e, mine, t)}
				onDiscard={() => (mine.discard.length === 1 ? openDiscard(mine.hero, mine.discard[0], true) : discTap('dash'))} onDiscPick={(i) => openDiscard(mine.hero, i, true)}
				onDeck={() => (deckOpen = true)} {onUlt} onPing={onPing} onAutoHide={toggleRetract} onSpread={toggleSpread} onDock={toggleDock} onPick={(i) => (mateTake(i) ? null : canCommit && armed !== i ? (armed = i) : preview(i))} />
		</div>
	{:else if mine}
		{@const mst = statusMap[clientId] ?? EMPTY_STATUS}
		{#if !dockHand}
			<div class="tray" class:retracted class:spread={spreadHand} style={dashVars}>
				{#each handOrdered as idx, k (idx)}
					{@const f = fan(k, handOrdered.length)}
					<button class="hc" style="--rot:{spreadHand ? 0 : f.rot}deg; --y:{spreadHand ? 0 : f.y * lay.s}px"
						on:click={() => handCardClick(idx)} on:pointerenter={raiseHand} on:pointerleave={lowerHandSoon}>
						<Card heroId={mine.hero} card={heroCards(mine.hero)[idx]} />
					</button>
				{/each}
			</div>
		{/if}

		<div class="dash" class:ultdash={mine.ultimate} style="{teamVars(myTeam)}; {dashVars}">
			<!-- LEFT: you · tokens · deck -->
			<div class="dleft">
				<div class="dself">
					<button class="dsopen" on:click={() => (overlayId = clientId)} title="Open your board">
						<PlayerIcon hero={mine.hero} team={myTeam ?? 'orange'} color={colorHex(myColor)} size="2.4rem" ult={mine.ultimate}>
							{#if mine.ultimate}<span class="crown">♛</span>{/if}
						</PlayerIcon>
					</button>
					<span class="dsmid">
						<!-- name · level · initiative · radius (fixed slots) … status markers pinned right -->
						<span class="dsname">
							<button class="dsopen dsnmbtn" on:click={() => (overlayId = clientId)} title="Open your board"><span class="dsnm">{myName}</span><em>Lv {levelOf(mine)}</em></button>
							<span class="initb" class:off={myInit == null} title="Your initiative this turn (card + upgrades)"><i class="inicon">{@html CLOCK}</i><b>{myInit ?? '–'}</b></span>
							{@render radiusCtl()}
							<button class="radbtn pingbtn" class:on={pingArmed} on:click={onPing} aria-label="Ping"
								title={pingArmed ? 'Tap the board to ping a spot — or press again to ping your hero' : 'Ping: point something out on the board (or Alt+click it)'}>
								<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3" fill="currentColor" stroke="none" /><path d="M6.3 6.3a8 8 0 0 0 0 11.4M17.7 6.3a8 8 0 0 1 0 11.4M3.5 3.5a12 12 0 0 0 0 17M20.5 3.5a12 12 0 0 1 0 17" /></svg>
							</button>
														<span class="dsmk">
								{#if mst.poison}<img class="pois" src={icon('marker_poison')} alt="Poison" title="Poisoned" />{/if}
								{#if mst.bounty}<img class="bnty" src={icon('marker_bounty')} alt="Bounty" title="Bounty on you" />{/if}
							</span>
						</span>
						<button class="dsopen dsbody" on:click={() => (overlayId = clientId)} title="Open your board">
						<span class="dshero">{heroName(mine.hero)}</span>
					<span class="dstats">
						{#each allStats(mine) as r}
							<span class="pstat" class:up={r.delta > 0}>
								<span class="stripes">{#each Array(r.delta) as _}<span class="stripe"></span>{/each}</span>
								<img src={icon(r.icon)} alt={r.label} /><b>{r.delta > 0 ? '+' + r.delta : '–'}</b>
							</span>
						{/each}
					</span>
						</button>
					</span>
				</div>

				<!-- tokens and markers: one shelf; the button shows its first item -->
				{@render tokenCtl()}

				<!-- your deck (face-down stack) and, once unlocked, your ultimate -->
				<button class="deckstack" class:lvup={iMustLevel} on:click={() => (deckOpen = true)} title="View & manage your deck">
					<span class="ds-card ds3"><CardBack blank /></span>
					<span class="ds-card ds2"><CardBack blank /></span>
					<span class="ds-card ds1"><CardBack hero={mine.hero} /></span>
					<span class="ds-count">{deckCards(mine).length}</span>
				</button>
				<!-- the ultimate's slot is always reserved, so unlocking it shifts nothing -->
				{#if mine.ultimate && myUlt >= 0}
					<button class="ultmini" on:click={() => (examine = { hid: mine.hero, idx: myUlt })} title="Your ultimate — click to enlarge">
						<Card heroId={mine.hero} card={heroCards(mine.hero)[myUlt]} />
						<span class="ultmini-tag">ULT</span>
					</button>
				{:else}
					<span class="ultmini locked" title="Ultimate — unlocks at level 8">ULT</span>
				{/if}
			</div>

			<!-- CENTRE: this round's four turns + your discard (numerals / trash sit faintly behind) -->
			<div class="dmine">
				<div class="dm-turns">
					{#each [0, 1, 2, 3] as t}
						{@const has = mine.turns[t] != null || (t === turnIdx && mine.pending != null && mine.pending !== PASS)}
						<!-- click a slot to open your board; click a face-up card to preview it -->
						<div class="dm-slot" role="button" tabindex="-1" title="Open your board" on:click={() => (overlayId = clientId)} on:keydown={(e) => e.key === 'Enter' && (overlayId = clientId)}>
							<span class="roman">{['I', 'II', 'III', 'IV'][t]}</span>
							{#if has}
								{@const dfx = fxFor(clientId, slotIdx(mine, t))}
								<div class="dm-on fxwrap" class:fx={!!dfx} style="--fxc:{colorOf(clientId)}"><TurnSlot heroId={mine.hero} played={mine.turns[t]} pending={mine.pending} isCurrent={t === turnIdx} {revealed} peekable
									examinable on:click={(e) => peekSlot(e, mine, t)} /></div>
							{/if}
						</div>
					{/each}
					<div class="dm-slot disc discwrap" role="group" aria-label="Discard pile" on:pointerenter={(e) => mine.discard.length > 1 && discEnter(e, 'dash')} on:pointerleave={discLeave}>
						<span class="roman trash">{@html TRASH}</span>
						{#if mine.discard.length}
							<button class="discstack" on:click={() => (mine.discard.length === 1 ? openDiscard(mine.hero, mine.discard[0], true) : discTap('dash'))} title={mine.discard.length === 1 ? 'Preview (you can recover it to your hand)' : 'Discard — show all'}>
								{#each mine.discard.slice(-3) as i, di (i)}
									<span class="disc-card" style="--i:{di}"><Card heroId={mine.hero} card={heroCards(mine.hero)[i]} /></span>
								{/each}
								<span class="ds-count">{mine.discard.length}</span>
							</button>
							{#if discOpen === 'dash'}
								<div class="discpop up">
									{#each mine.discard as i (i)}
										<button class="dpc" on:click={() => openDiscard(mine.hero, i, true)} title="Preview (you can recover it to your hand)"><Card heroId={mine.hero} card={heroCards(mine.hero)[i]} /></button>
									{/each}
								</div>
							{/if}
						{/if}
					</div>
				</div>
			</div>

			<!-- RIGHT: turn actions · coins · hand display options · docked hand -->
			<div class="dright">
				<!-- fixed-width slot for the turn buttons, so nothing shifts when one appears -->
				<div class="dact">
					{@render actionBody()}
				</div>

				<!-- money: coins from killing minions, spent on level-ups -->
				<div class="coinctl" title="Coins — killing minions earns them, spend on level-ups">
					<button class="cbtn" on:click={() => changeCoins(-1)} aria-label="Remove coin">−</button>
					<span class="coin lg">{mine.coins}</span>
					<button class="cbtn" on:click={() => changeCoins(1)} aria-label="Add coin">+</button>
				</div>

				<!-- hand display: auto-hide · fan / spread · dock into the dash -->
				<div class="handopts">
				<button class="hopt" class:on={autoRetract} on:click={toggleRetract} aria-pressed={autoRetract} aria-label="Auto-hide hand"
					title={dockHand ? (autoRetract ? 'Auto-hide: ON — ribbons only; hover one to see its banner' : 'Auto-hide: OFF — your hand stays up as banners') : autoRetract ? 'Auto-hide hand: ON — hover or tap the card tips to raise it' : 'Auto-hide hand: OFF — cards stay up'}>
					<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
						<rect x="4.5" y="2.5" width="8" height="11" rx="1.4" fill="rgba(9,13,22,.9)" transform="rotate(-9 8.5 8)" />
						<rect x="11.5" y="2.5" width="8" height="11" rx="1.4" fill="rgba(9,13,22,.9)" transform="rotate(9 15.5 8)" />
						<path d="M2.5 15.5h19" />
						{#if autoRetract}<path d="M9 18.5l3 3 3-3" />{:else}<path d="M9 21.5l3-3 3 3" />{/if}
					</svg>
				</button>
				<button class="hopt" class:on={spreadHand} disabled={dockHand} on:click={toggleSpread} aria-pressed={spreadHand} aria-label="Hand layout"
					title={spreadHand ? 'Hand layout: spread out — click to fan' : 'Hand layout: fanned — click to spread out'}>
					<svg viewBox="0 0 24 24" fill="rgba(9,13,22,.9)" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true">
						{#if spreadHand}
							<rect x="1.5" y="6" width="6.2" height="10" rx="1.2" /><rect x="8.9" y="6" width="6.2" height="10" rx="1.2" /><rect x="16.3" y="6" width="6.2" height="10" rx="1.2" />
						{:else}
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" transform="rotate(-22 12 21)" />
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" transform="rotate(22 12 21)" />
							<rect x="8.5" y="4" width="7" height="11" rx="1.3" />
						{/if}
					</svg>
				</button>
					<button class="hopt dock" class:on={dockHand} on:click={toggleDock} aria-pressed={dockHand} aria-label="Dock hand in the dash"
						title={dockHand ? 'Hand docked in the dash — click to bring it back over the board' : 'Dock your hand inside the dash (nothing over the board)'}>
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
							<rect x="2.5" y="12.5" width="19" height="9" rx="2" />
							<rect x="6" y="14.5" width="3.4" height="5" rx="0.6" fill="currentColor" stroke="none" />
							<rect x="10.3" y="14.5" width="3.4" height="5" rx="0.6" fill="currentColor" stroke="none" />
							<rect x="14.6" y="14.5" width="3.4" height="5" rx="0.6" fill="currentColor" stroke="none" />
							{#if dockHand}<path d="M9 7.5l3-3 3 3M12 4.5v6" />{:else}<path d="M9 7l3 3 3-3M12 3.5v6.5" />{/if}
						</svg>
					</button>
				</div>

				<!-- docked-hand well: always reserved, so docking / undocking shifts nothing -->
				<div class="dockhand" class:empty={!dockHand}>
					{#if dockHand}
						<DockHand heroId={mine.hero} hand={handOrdered} fanned={!autoRetract} onPick={(i) => preview(i)} />
					{:else}
						<button class="dockhint" on:click={toggleDock} title="Dock your hand here">Dock hand here</button>
					{/if}
				</div>
			</div>
		</div>
	{:else if iAmHost}
		<!-- the host without a hero (watching): no hand, coins or level-ups — only the action ring, to move the game on -->
		{#if mobile}
			<PhoneDash {land} shut={rShut} drag={rDrag} onShelf={setR} onDrag={(v) => (rDrag = v)} cs={null} order={order2} />
		{:else}
			<div class="h2dash"><HudDash cs={null} order={order2} /></div>
		{/if}
	{/if}

	<!-- ───────── synced pre-reveal countdown (take back your card to cancel) ───────── -->
	{#if countdownActive}
		<div class="countdown">
			{#key countdownLabel}<span class="cd-num" class:go={countdownLabel === 'Reveal!'}>{countdownLabel}</span>{/key}
		</div>
	{/if}

	<!-- ───────── new turn / new round splash ───────── -->
	<TurnSplash bind:this={turnSplash} {mobile} />
	<LevelSplash bind:this={levelSplash} {mobile} />

	<!-- ───────── dramatic simultaneous reveal ───────── -->
	<YourTurn bind:this={yourTurn} look={TURN_CUE_DEFAULT} mobile={mobile} />
	<div class="spvwrap" class:dk={!mobile}><SpellPreview bind:ids={spellView} phone={mobile} title={spellWho} pips={spellPips} /></div>
	<TimeSplash bind:this={timeSplash} phone={mobile} />
	{#if nudgeNote}
		{#key nudgeNote.id}<div class="nudge" class:ph={mobile} style="--nc:{nudgeNote.color}" role="status"><span class="ng">⏳</span><span><b>{nudgeNote.name}</b> is waiting on you</span></div>{/key}
	{/if}
	{#if curtain && curtainSnap}
		<RevealCurtain {...curtainSnap} {mobile} me={clientId} face="player" onClose={skipCurtain} />
	{/if}
{/if}

<style>
	/* ── the 2.0 HUD: one layer in design px (1440 × 900), zoomed as a whole; only the parts take clicks ── */
	.h2helm { position: absolute; inset: 0; z-index: 7; zoom: var(--uis, 1); pointer-events: none; }
	.h2order { position: absolute; top: 100px; left: 0; right: 0; }
	.nprow { position: absolute; top: 8px; display: flex; gap: 8px; }
	.nprow.l { flex-direction: row; }
	.h2col.np { gap: 10px; }
	.h2log { position: absolute; left: 20px; z-index: 2; }
	.h2notes { position: absolute; right: 20px; z-index: 2; }
	.h2notes.big { z-index: 30; }
	.h2col { position: absolute; top: 194px; width: 344px; display: flex; flex-direction: column; gap: 24px; }
	.h2col.tight { gap: 10px; }
	.h2col.l { left: 20px; } .h2col.r { right: 20px; }
	.h2dash { position: absolute; left: 0; right: 0; bottom: 12px; z-index: 11; display: flex; justify-content: center; zoom: var(--uis, 1); pointer-events: none; }
	.tray.h2 { left: calc(380px * var(--uis, 1)); right: calc(380px * var(--uis, 1)); bottom: calc(12px * var(--uis, 1) + var(--dh, 88px) + 24px * var(--uis, 1)); }
	.tray .hc.armed { z-index: 2; }
	.tray .hc.armed :global(.cardface) { box-shadow: 0 0 0 3px #f4dfa8, 0 0 18px 4px rgba(244, 223, 168, 0.6); border-radius: 8px; }
	.tray.retracted .hc.armed { transform: translateY(calc(var(--y) - 26px * var(--uis, 1))) rotate(var(--rot)); }
	/* tucked behind the dash: only the tops show above it (the rest is cut off at the dash's top edge) */
	.tray.h2.retracted { transform: translateY(calc(var(--cw) * 1.396 - 2px * var(--uis, 1))); clip-path: inset(-800px -800px calc(var(--cw) * 1.396 - 22px * var(--uis, 1)) -800px); }
	/* right-side player panel */
	.ppanel { position: absolute; top: 12px; right: 12px; bottom: 12px; z-index: 6; width: 244px; padding: 10px; overflow-y: auto; display: flex; flex-direction: column; gap: 4px; color: #e5e7eb; background: rgba(9,13,22,.72); border: 1px solid rgba(199,154,78,.4); border-radius: 14px; zoom: var(--uis, 1); }
	.pptitle { font-size: .6rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 800; color: #b8a06a; padding: 2px 4px 4px; display: flex; flex-direction: column; gap: 3px; }
	.phasetag { font-size: .56rem; letter-spacing: .04em; font-weight: 700; color: #7d8ba0; text-transform: none; }
	.phasetag.resolve { color: #efb46a; }
	.ppdiv { height: 1px; margin: 5px 2px; background: linear-gradient(90deg, transparent, rgba(199,154,78,.35), transparent); }
	.prow { display: flex; flex-direction: column; gap: 4px; padding: 6px 7px; border-radius: 11px; cursor: pointer; text-align: left; background: rgba(12,18,32,.44); border: 1px solid rgba(255,255,255,.1); border-left: 3px solid var(--tint); color: #e5e7eb; transition: transform .12s, background .12s; }
	.prow:hover { background: rgba(20,28,46,.6); transform: translateY(-2px); }
	.prow:focus-visible { outline: 2px solid rgba(239,180,106,.7); outline-offset: 1px; }
	/* level-8 opponent: team colour stays on the left, purple washes to the right */
	.prow.ultrow { border-color: rgba(165,110,230,.5); border-left-color: var(--tint);
		background: linear-gradient(90deg, rgba(12,18,32,.5) 0%, rgba(120,60,190,.24) 52%, rgba(155,92,232,.36) 100%);
		box-shadow: inset 0 0 0 1px rgba(165,110,230,.26), 0 0 15px rgba(165,110,230,.26); animation: ultpulse 3.4s ease-in-out infinite; }
	.prow.ultrow:hover { background: linear-gradient(90deg, rgba(20,28,46,.6) 0%, rgba(130,70,200,.3) 52%, rgba(165,100,240,.42) 100%); }
	.prow.ultrow::after { content: '★'; position: absolute; top: 5px; right: 8px; font-size: .7rem; color: #d9b6ff; text-shadow: 0 0 6px rgba(165,110,230,.9); }
	.prow { position: relative; }
	.prtop { display: flex; align-items: center; gap: 8px; }
	.pmid { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; line-height: 1.05; }
	.pname { font-family: 'Modesto Poster', serif; font-size: .84rem; color: #f3f6fb; display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
	.pname em { font-style: normal; font-size: .56rem; font-weight: 700; color: #8b9bb0; }
	.trashi { display: inline-flex; width: .72rem; height: .72rem; opacity: .8; }
	.trashi :global(svg) { width: 100%; height: 100%; }
	.dchip { display: inline-flex; align-items: center; gap: 2px; font-size: .54rem; font-weight: 800; font-variant-numeric: tabular-nums; color: #9fb0c4; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.12); border-radius: 5px; padding: 0 4px; }
	/* compact HUD status markers (poison / bounty) */
	.statmk { display: inline-flex; align-items: center; gap: 1px; font-size: .56rem; font-weight: 900; font-variant-numeric: tabular-nums; padding: 0 3px 0 2px; border-radius: 999px; line-height: 1; }
	.statmk img { width: .82rem; height: .82rem; object-fit: contain; border-radius: 50%; }
	.statmk.pois { color: #c8f5cf; background: rgba(65,174,89,.2); box-shadow: 0 0 0 1px rgba(65,174,89,.4); }
	.statmk.bnty { color: #ffe6a6; background: rgba(232,182,74,.2); box-shadow: 0 0 0 1px rgba(232,182,74,.45); }
	/* status controls in the board overlay */
	.statusctl { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin: 0 0 10px; padding: 7px 10px; border-radius: 10px; background: rgba(255,255,255,.03); border: 1px solid rgba(255,255,255,.1); }
	.sctog { display: inline-flex; align-items: center; gap: 6px; padding: 4px 12px 4px 5px; border-radius: 999px; cursor: pointer; font-size: .76rem; font-weight: 700;
		color: #94a3b8; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.14); transition: background .12s, color .12s, box-shadow .12s; }
	.sctog img { width: 1.25rem; height: 1.25rem; object-fit: contain; border-radius: 50%; filter: grayscale(1) opacity(.6); }
	.sctog:hover { background: rgba(255,255,255,.1); color: #e5e7eb; }
	.sctog.on img { filter: none; }
	.sctog.pois.on { color: #c8f5cf; background: rgba(65,174,89,.24); border-color: rgba(65,174,89,.6); box-shadow: 0 0 10px rgba(65,174,89,.35); }
	.sctog.bnty.on { color: #ffe6a6; background: rgba(232,182,74,.22); border-color: rgba(232,182,74,.6); box-shadow: 0 0 10px rgba(232,182,74,.35); }
	.statusctl .sclbl { font-size: .58rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 800; color: #93a3b8; }
	.phero { font-family: 'Modesto Poster', serif; font-size: .64rem; letter-spacing: .02em; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.dslot { width: 1.7rem; flex: none; }
	/* gold coin chip */
	.coin { display: inline-flex; align-items: center; justify-content: center; width: 1.15rem; height: 1.15rem; padding: 0;
		background: var(--coin-plain) center / contain no-repeat; color: #3a2a10; font-size: .5rem; font-variant-numeric: tabular-nums; }
	.coin.lg { width: 1.8rem; height: 1.8rem; font-size: .72rem; }
	/* ready light — red until committed, then green (right-aligned, tiny) */
	.rdot { flex: none; width: .7rem; height: .7rem; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #ff8a8a, #d13a3a); box-shadow: 0 0 5px rgba(209,58,58,.7); }
	.rdot.on { background: radial-gradient(circle at 35% 30%, #a6f5b6, #35c257); box-shadow: 0 0 6px rgba(53,194,87,.8); }
	.skiptag { flex: none; font-size: .5rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: #8b9bb0; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.14); border-radius: 5px; padding: 1px 5px; }
	.pstats { display: grid; grid-template-columns: repeat(6, 1fr); gap: 3px; }
	.pstat { position: relative; display: flex; flex-direction: column; align-items: center; gap: 0; padding: 2px 0 1px; border-radius: 5px; background: rgba(255,255,255,.03); border: 1px solid rgba(255,255,255,.06); }
	.pstat img { height: .74rem; filter: brightness(0) invert(1); opacity: .55; }
	.pstat b { font-size: .64rem; font-weight: 800; color: #b9c4d2; font-variant-numeric: tabular-nums; }
	.pstat .stripes { position: absolute; top: 1px; left: 0; right: 0; display: flex; justify-content: center; gap: 1.5px; height: 3px; }
	.pstat .stripe { width: 4px; height: 2px; transform: skewX(-24deg); background: rgb(var(--tcl, 255 183 116)); border-radius: 1px; }
	.pstat.up { background: rgb(var(--tcr, 239 125 34) / .18); border-color: rgb(var(--tcr, 239 125 34) / .5); padding-top: 5px; }
	.pstat.up img { opacity: 1; } .pstat.up b { color: rgb(var(--tcl, 255 207 163)); }
	.pturns { display: grid; grid-template-columns: repeat(5, 36px); gap: 4px; justify-content: center; }
	.pdisc { position: relative; display: block; aspect-ratio: 3 / 4; border-left: 1px solid rgba(255,255,255,.1); margin-left: 2px; padding-left: 3px; }
	.trashw { position: absolute; inset: 18% 14% 18% 22%; color: rgba(255,255,255,.08); pointer-events: none; }
	.trashw :global(svg) { width: 100%; height: 100%; }
	.pdcard { position: relative; display: block; border-radius: 6%; overflow: hidden; box-shadow: 2px 2px 0 rgba(255,255,255,.18), 0 3px 8px rgba(0,0,0,.5); }
	.pdcard :global(.cardface) { display: block; width: 100%; }
	.pdct { position: absolute; left: 50%; bottom: -7px; transform: translateX(-50%); min-width: 1rem; height: .95rem; padding: 0 4px; border-radius: 999px; display: grid; place-items: center;
		background: linear-gradient(#2b3444, #171d27); border: 1px solid rgba(199,154,78,.6); color: #f0dcae; font-size: .55rem; font-weight: 900; font-variant-numeric: tabular-nums; }
	/* initiative this turn (card + upgrades) */
	.initb { flex: none; margin-left: auto; display: inline-flex; align-items: center; gap: 3px; padding: 2px 7px 2px 5px; border-radius: 8px;
		background: rgb(var(--tcr, 239 125 34) / .2); border: 1px solid rgb(var(--tcl, 255 196 140) / .55); color: #fff; }
	.initb .inicon { display: grid; place-items: center; width: .9rem; height: .9rem; flex: none; }
	.initb .inicon :global(svg) { width: 100%; height: 100%; }
	.initb { width: 46px; box-sizing: border-box; justify-content: center; } /* fixed: '–' and '12' take the same room */
	.initb b { font-family: 'Modesto Poster', serif; font-size: .95rem; line-height: 1; font-variant-numeric: tabular-nums; }
	.initb.off { opacity: .35; background: rgba(255,255,255,.04); border-color: rgba(255,255,255,.12); }
	/* the ♛ badge on a level-8 player's icon */
	.crown { position: absolute; z-index: 2; top: -10px; right: -8px; font-size: .9rem; color: #d9b6ff; text-shadow: 0 1px 3px #000; }
	.ppanel.dense .prow { gap: 4px; padding: 5px 6px; }
	.ppanel.dense .pname { font-size: .78rem; }
	.ppanel.dense .phero { font-size: .56rem; }
	.ppanel.dense .pstat b { font-size: .62rem; }
	.ppanel.dense .pstat img { height: .72rem; }

	/* overlay */
	.scrim { position: fixed; inset: 0; z-index: 20; display: grid; place-items: center; background: rgba(3,6,12,.62); }
	.modal.board { width: min(1040px, 96vw); background: linear-gradient(180deg, rgba(11,16,26,.8), rgba(11,16,26,.9) 55%, rgba(11,16,26,.95)), var(--bgimg) center 22% / cover no-repeat, #0b101a; }
	.modal { zoom: var(--uis, 1); width: min(780px, 94vw); max-height: 90vh; overflow-y: auto; padding: 16px 18px; color: #e5e7eb; background: rgba(11,16,26,.94); border: 1px solid rgba(199,154,78,.5); border-radius: 16px; box-shadow: 0 24px 70px rgba(0,0,0,.7); }
	.mhead { display: flex; align-items: center; gap: 11px; margin-bottom: 12px; }
	.mav { position: relative; width: 3rem; height: 3rem; border-radius: 50%; overflow: hidden; border: 2px solid var(--tint); flex: none; }
	.mav img { width: 100%; height: 100%; object-fit: cover; }
	.mnm { font-family: 'Modesto Poster', serif; font-size: 1.25rem; color: #f6ead2; }
	.mnm.hero { color: #fff; }
	.mtt { font-family: 'Modesto Poster', serif; font-size: .72rem; letter-spacing: .03em; color: #b8a06a; }
	/* opponent overlay: compact ultimate chip next to the name (only once unlocked) */
	.ultchip { display: flex; align-items: center; gap: 8px; padding: 4px 10px 4px 4px; border-radius: 10px; cursor: zoom-in;
		background: linear-gradient(90deg, rgba(139,79,214,.34), rgba(139,79,214,.14)); border: 1px solid rgba(180,130,240,.55); }
	.ultchip:hover { background: linear-gradient(90deg, rgba(139,79,214,.5), rgba(139,79,214,.22)); }
	.ultchip-card { width: 34px; border-radius: 4px; overflow: hidden; flex: none; box-shadow: 0 0 0 1.5px #b482f0, 0 2px 6px rgba(0,0,0,.5); }
	.ultchip-card :global(.cardface) { display: block; width: 100%; border-radius: 4px; }
	.ultchip-tx { display: flex; flex-direction: column; line-height: 1.05; text-align: left; }
	.ultchip-tx b { font-size: .6rem; letter-spacing: .06em; text-transform: uppercase; color: #cbb0f0; }
	.ultchip-tx em { font-family: 'Modesto Poster', serif; font-style: normal; font-size: .82rem; color: #efe0ff; }
	.ix { margin-left: auto; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.16); color: #cbd5e1; border-radius: 7px; width: 1.9rem; height: 1.9rem; cursor: pointer; flex: none; }
	.ilabel { font-size: .64rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 700; color: #93a3b8; display: flex; align-items: center; gap: 6px; margin: 10px 0 6px; }
	.ilabel .ct { color: #f1f5f9; background: rgba(255,255,255,.08); border-radius: 5px; padding: 0 6px; }
	.stats6 { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; }
	.stat6 { position: relative; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 12px 4px 7px; border-radius: 12px; background: rgba(12,18,32,.5); border: 1px solid rgba(255,255,255,.1); }
	.stat6 .si { width: 1.9rem; height: 1.9rem; object-fit: contain; opacity: .6; }
	.stat6 .sv { font-size: 1.1rem; font-weight: 800; color: #c3ccd8; font-variant-numeric: tabular-nums; display: flex; align-items: baseline; gap: 3px; }
	.stat6 .slbl { font-size: .5rem; letter-spacing: .08em; text-transform: uppercase; color: #6b7a8d; }
	.stat6 .stripes { position: absolute; top: 5px; left: 0; right: 0; display: flex; justify-content: center; gap: 3px; height: 5px; }
	.stat6 .stripe { width: 9px; height: 3px; transform: skewX(-24deg); border-radius: 1px; background: linear-gradient(90deg, rgb(var(--tcl, 239 180 106)), var(--tc, #ef7d22)); box-shadow: 0 0 5px rgb(var(--tcr, 239 125 34) / .6); }
	.stat6.up { background: linear-gradient(180deg, rgb(var(--tcr, 239 125 34) / .24), rgb(var(--tcr, 239 125 34) / .06)); border-color: rgb(var(--tcr, 239 125 34) / .55); box-shadow: 0 0 0 1px rgb(var(--tcr, 239 125 34) / .15), 0 6px 18px rgb(var(--tcr, 239 125 34) / .14); }
	.stat6.up .si { opacity: 1; } .stat6.up .sv { color: rgb(var(--tcl, 255 215 173)); } .stat6.up .slbl { color: rgb(var(--tcl, 216 168 120) / .85); }
	.turns { display: flex; align-items: stretch; gap: 10px; margin-top: 10px; }
	.tbox { flex: 1; display: flex; flex-direction: column; gap: 7px; padding: 9px 8px 10px; border-radius: 16px; background: rgba(12,18,32,.46); border: 1px solid rgba(255,255,255,.12); border-bottom: 3px solid var(--tint); box-shadow: 0 12px 30px rgba(0,0,0,.4); }
	.tbox.current { border-color: rgba(199,154,78,.5); border-bottom-color: #efb46a; box-shadow: 0 0 0 1px rgba(199,154,78,.3), 0 12px 34px rgba(199,154,78,.18); }
	.tlabel { text-align: center; font-family: 'Modesto Poster', serif; font-size: .78rem; letter-spacing: .04em; color: #f6ead2; }
	.tslot { position: relative; }
	.tbroman { position: absolute; inset: 0; display: grid; place-items: center; font-family: 'Modesto Poster', serif; font-size: 3.4rem; line-height: 1; color: rgba(255,255,255,.07); pointer-events: none; z-index: 0; }
	/* Snorri's rune for that turn, after 'Turn n' (pulled into the line so the label row keeps its height) */
	.tlrune { display: inline-grid; vertical-align: middle; margin: -6px 0 -6px 6px; pointer-events: none; }
	.tlrune.sp { pointer-events: auto; }
	.tbroman.trash { padding: 22%; color: rgba(255,255,255,.08); }
	.tbroman.trash :global(svg) { width: 100%; height: 100%; }
	.tslot :global(.slot) { position: relative; z-index: 1; }
	.tbox.disc .tlabel .ct { margin-left: 5px; font-size: .62rem; font-weight: 800; color: #f1f5f9; background: rgba(255,255,255,.1); border-radius: 5px; padding: 0 5px; }
	/* discard: the same footprint as a turn slot; a slightly fanned stack */
	.discwrap { position: relative; }
	.tbox.disc .discwrap { aspect-ratio: 3 / 4; }
	.dstack { position: absolute; inset: 0; z-index: 1; padding: 0; background: none; border: none; cursor: pointer; }
	.dsk { position: absolute; top: 0; left: 0; width: 100%; border-radius: 6%; overflow: hidden; box-shadow: 0 3px 8px rgba(0,0,0,.55);
		transform: translateX(calc((var(--i) - var(--n) + 1) * 6%)) rotate(calc((var(--i) - var(--n) + 1) * 3deg)); transform-origin: bottom left; z-index: var(--i); }
	.dsk :global(.cardface) { display: block; width: 100%; }
	.dstack:hover .dsk { filter: brightness(1.08); }
	/* fanned-out discard (hover / tap) — click a card to preview it */
	.discpop { position: absolute; z-index: 30; right: 0; bottom: calc(100% + 10px); display: flex; gap: 6px; padding: 8px; max-width: min(760px, 92vw); overflow-x: auto;
		border-radius: 12px; background: rgba(9,13,22,.95); border: 1px solid rgba(199,154,78,.5); box-shadow: 0 14px 36px rgba(0,0,0,.6); animation: popin .16s ease; }
	.discpop.up { right: auto; left: 50%; transform: translateX(-50%); animation: popinc .16s ease; }
	@keyframes popin { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
	@keyframes popinc { from { opacity: 0; transform: translate(-50%, 6px); } to { opacity: 1; transform: translateX(-50%); } }
	.dpc { flex: none; width: 76px; padding: 0; background: none; border: none; cursor: zoom-in; border-radius: 6%; overflow: hidden; box-shadow: 0 3px 8px rgba(0,0,0,.55); transition: transform .12s; }
	.dpc :global(.cardface) { display: block; width: 100%; }
	.dpc:hover { transform: translateY(-4px); }
	.removedrow { margin-top: 10px; padding: 7px 10px 9px; border-radius: 12px; background: rgba(12,18,32,.4); border: 1px solid rgba(255,255,255,.08); }
	.removedrow .ilabel { margin: 0 0 6px; }
	.rrow { display: flex; flex-wrap: wrap; gap: 6px; min-height: 30px; align-items: center; }
	.rmini { width: 44px; padding: 0; background: none; border: none; cursor: zoom-in; border-radius: 4px; overflow: hidden; opacity: .85; box-shadow: 0 2px 5px rgba(0,0,0,.5); }
	.rmini :global(.cardface) { display: block; width: 100%; }
	.rmini:hover { opacity: 1; outline: 2px solid rgba(199,154,78,.6); }
	.empty-note { color: #55637a; font-size: .8rem; padding: 4px; }

	/* deck view (manage cards across zones) */
	.deckmodal { width: min(880px, 95vw); max-height: 92vh; overflow-y: auto; scrollbar-gutter: stable; padding: 16px 18px 12px; color: #e5e7eb; background: rgba(11,16,26,.96); border: 1px solid rgba(199,154,78,.5); border-radius: 16px; box-shadow: 0 24px 70px rgba(0,0,0,.7); }
	.deckmodal .lvtag { font-style: normal; font-size: .62rem; font-weight: 800; letter-spacing: .04em; color: #f0dcae; background: rgba(199,154,78,.2); border: 1px solid rgba(199,154,78,.45); border-radius: 6px; padding: 1px 7px; margin-left: 9px; vertical-align: middle; }
	.deckmodal .mav { overflow: visible; border-color: rgba(199,154,78,.6); display: grid; place-items: center; }
	.deckmodal .mav img { width: 76%; height: 76%; object-fit: contain; border-radius: 0; }
	.dklabel { font-size: .62rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; color: #93a3b8; display: flex; align-items: center; gap: 6px; margin: 12px 0 7px; flex-wrap: wrap; }
	.dklabel .ct { color: #f1f5f9; background: rgba(255,255,255,.08); border-radius: 5px; padding: 0 6px; text-transform: none; letter-spacing: normal; }
	.zhint { text-transform: none; letter-spacing: normal; font-weight: 600; color: #6b7a8d; font-size: .62rem; }
	.zgrow { display: inline-flex; gap: 5px; margin-left: auto; }
	.growchip { display: inline-flex; align-items: center; gap: 2px; font-size: .64rem; font-weight: 800; color: #ffcfa3; background: rgba(239,125,34,.16); border: 1px solid rgba(239,125,34,.4); border-radius: 6px; padding: 1px 5px; text-transform: none; }
	.growchip img { height: .74rem; filter: brightness(0) invert(1); }
	.dkhand { display: flex; flex-wrap: wrap; gap: 8px; padding: 8px; border-radius: 12px; background: rgba(239,125,34,.08); border: 1px solid rgba(239,125,34,.25); min-height: 40px; align-items: center; }
	.dkgrid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; }
	.dkcard { position: relative; width: 100%; padding: 0; background: none; border: none; cursor: pointer; border-radius: 6px; overflow: hidden; box-shadow: 0 3px 8px rgba(0,0,0,.5); transition: transform .12s; }
	.dkcard.sm { width: 58px; }
	.dkcard:hover { transform: translateY(-4px); z-index: 2; }
	.dkcard :global(.cardface) { display: block; width: 100%; border-radius: 6px; }
	.dkcard.sel { outline: 3px solid #efb46a; box-shadow: 0 0 0 3px rgba(239,180,106,.4), 0 6px 16px rgba(0,0,0,.6); }
	.dkcard.empty { cursor: default; box-shadow: none; aspect-ratio: 1192 / 1664; border: 1px dashed rgba(255,255,255,.1); background: rgba(255,255,255,.02); }
	.dkcard.empty:hover { transform: none; }
	.dkcard.basic { cursor: zoom-in; }
	.dkcard.basic:hover { transform: none; }
	.dklock { position: absolute; top: 3px; right: 4px; font-size: .7rem; filter: drop-shadow(0 1px 2px #000); }
	.dkpart { width: 1px; align-self: stretch; margin: 2px 4px; background: linear-gradient(180deg, transparent, rgba(199,154,78,.6), transparent); }
	.dkpart.tall { margin: 2px 8px; background: linear-gradient(180deg, transparent, rgba(165,110,230,.7), transparent); width: 2px; }
	/* ultimate slot in the deck view: never in hand, locked until level 8 */
	.ultslot { display: flex; flex-direction: column; align-items: center; gap: 5px; }
	.dkcard.ult { width: 72px; box-shadow: 0 0 0 2px rgba(165,110,230,.7), 0 6px 16px rgba(0,0,0,.55); cursor: zoom-in; }
	.dkcard.ult.locked { filter: grayscale(.85) brightness(.5); }
	.dkcard.ult.locked:hover { transform: none; }
	.ultlock { position: absolute; inset: 0; display: grid; place-items: center; font-size: .6rem; font-weight: 800; letter-spacing: .04em; color: #e9dcff; background: rgba(20,10,35,.5); }
	.ultbtn { background: linear-gradient(180deg, rgba(165,110,230,.3), rgba(165,110,230,.16)); border-color: rgba(180,130,240,.6); color: #efe0ff; }
	/* grid card status: available = bright, placed elsewhere = tinted + dim */
	/* the deck grid shows what's still available: cards in the deck are bright; ones already moved out dim, with a badge saying where */
	.dkgrid .dkcard.zhand { outline: 2px solid var(--tc, #ef7d22); }
	.dkgrid .dkcard.zupg { outline: 2px solid #3f7fe0; }
	.dkgrid .dkcard.zrem { outline: 2px solid rgba(150,160,175,.6); }
	.dkgrid .dkcard.zhand :global(.cardface), .dkgrid .dkcard.zupg :global(.cardface) { filter: grayscale(.55) brightness(.5); }
	.dkgrid .dkcard.zrem :global(.cardface) { filter: grayscale(.9) brightness(.42); }
	.dkgrid .dkcard.sel :global(.cardface) { filter: none; }
	.dkbadge { position: absolute; left: 3px; bottom: 3px; right: 3px; font-size: .54rem; font-weight: 800; letter-spacing: .02em; text-align: center; padding: 2px 0; border-radius: 5px; }
	.dkbadge.hand { background: var(--tc, #ef7d22); color: #fff; }
	.dkbadge.upg { background: rgba(63,127,224,.92); color: #04122b; }
	.dkbadge.rem { background: rgba(150,160,175,.9); color: #10151d; }
	.dkitem { position: absolute; bottom: 3px; right: 3px; display: inline-flex; align-items: center; gap: 1px; font-size: .56rem; font-weight: 900; color: #ffcfa3; background: rgba(20,14,6,.85); border: 1px solid rgba(239,125,34,.5); border-radius: 5px; padding: 0 3px; }
	.dkitem img { height: .66rem; filter: brightness(0) invert(1); }
	.dkzones { display: grid; grid-template-columns: 1.3fr 1fr; gap: 14px; margin-top: 4px; }
	.dkzone { padding: 8px; border-radius: 12px; }
	.dkzone.upg { background: rgba(63,127,224,.08); border: 1px solid rgba(63,127,224,.28); }
	.dkzone.rem { background: rgba(150,160,175,.06); border: 1px solid rgba(150,160,175,.22); }
	.dkrow { display: flex; flex-wrap: wrap; gap: 6px; min-height: 42px; align-items: center; }
	/* action bar for the selected card */
	.dkbar { position: sticky; bottom: 0; margin: 12px -18px -12px; padding: 10px 18px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
		background: linear-gradient(0deg, rgba(11,16,26,.99), rgba(11,16,26,.9)); border-top: 1px solid rgba(199,154,78,.4); }
	.dksel { font-size: .74rem; font-weight: 700; color: #f0dcae; margin-right: auto; }
	.dkacts { display: flex; gap: 8px; flex-wrap: wrap; }
	/* sending to hand = your team colour; back to deck = the deck's brass */
	.act.tohand { background: var(--tc, #ef7d22); color: #fff; border-color: transparent; box-shadow: 0 3px 0 rgb(var(--tcr, 239 125 34) / .55); text-shadow: 0 1px 1px rgba(0,0,0,.35); }
	.act.todeck { background: rgba(199,154,78,.2); border-color: rgba(199,154,78,.65); color: #f0dcae; }
	/* ── phone deck: full-screen sheet, tabs, big tap targets, sticky actions ── */
	.deckmodal.mob { position: fixed; inset: 0; width: 100vw; height: 100vh; height: 100dvh; max-height: none; border-radius: 0; border: none; padding: 10px 12px 0;
		display: flex; flex-direction: column; scrollbar-gutter: auto; }
	.deckmodal.mob .mhead { flex: none; }
	.dktabs { position: sticky; top: -10px; z-index: 3; flex: none; display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; margin: 8px -12px 0; padding: 8px 12px;
		background: rgba(11,16,26,.98); border-bottom: 1px solid rgba(255,255,255,.08); }
	.dktab { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 7px 2px; border-radius: 10px; cursor: pointer; font-size: .7rem; letter-spacing: .03em; color: #93a3b8;
		background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1); }
	.dktab b { font-weight: normal; font-size: .95rem; color: #f1f5f9; font-variant-numeric: tabular-nums; }
	.dktab.on { color: #fff; }
	.dktab.hand.on { background: rgba(239,125,34,.22); border-color: #ef7d22; }
	.dktab.deck.on { background: rgba(199,154,78,.2); border-color: #c79a4e; }
	.dktab.upgrade.on { background: rgba(63,127,224,.22); border-color: #3f7fe0; }
	.dktab.removed.on { background: rgba(150,160,175,.18); border-color: rgba(150,160,175,.7); }
	.mob .zhint { display: none; }
	.mob .dkcard:hover { transform: none; }
	.mob .dkhand { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; align-items: start; }
	.mob .dkcard.ult, .mob .dkcard.sm { width: 100%; }
	.mob .dkpart { display: none; }
	.mob .ultslot { grid-column: span 1; }
	.mob .dkgrid { grid-template-columns: repeat(3, 1fr); }
	.mob .dkzones { grid-template-columns: 1fr; }
	.mob .dkrow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
	.mob .empty-note { grid-column: 1 / -1; padding: 16px 0; text-align: center; }
	.mob .dkbadge { font-size: .6rem; }
	.mob .dkbar { margin: auto -12px 0; padding: 10px 12px calc(10px + env(safe-area-inset-bottom)); gap: 6px; }
	.mob .dkbar .dksel { flex: 1 1 100%; margin: 0; }
	.mob .dkacts { flex: 1 1 100%; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 5px; }
	/* one fixed height for every button, icons sized to the text, so nothing grows or shrinks */
	.mob .dkbar .act { min-width: 0; height: 40px; box-sizing: border-box; padding: 0 .1rem; display: inline-flex; align-items: center; justify-content: center; gap: 3px; line-height: 1; font-size: clamp(.6rem, 2.9vw, .76rem); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	/* phone Hand tab: shelves */
	.hshelves { flex: 1 0 auto; display: flex; flex-direction: column; gap: 12px; padding-top: 12px; }
	.hshelf { padding: 10px; border-radius: 14px; background: rgba(255,255,255,.03); border: 1px solid rgba(255,255,255,.08); }
	.hs-h { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 9px; font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; color: #cbd5e1; }
	.hs-h em { font-style: normal; font-size: .6rem; letter-spacing: .04em; text-transform: none; color: #7c8aa0; }
	.hs-card { position: relative; display: block; width: 100%; padding: 0; background: none; border: none; cursor: pointer; border-radius: 6px; }
	.hs-card :global(.cardface) { display: block; width: 100%; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,.55); }
	.hs-pair { display: flex; justify-content: center; gap: 14px; }
	.hs-pair .hs-card { width: min(112px, 29vw); cursor: zoom-in; }
	.hs-card.basic.g :global(.cardface) { box-shadow: 0 0 0 2px #e8b64a, 0 4px 12px rgba(0,0,0,.55); }
	.hs-card.basic.s :global(.cardface) { box-shadow: 0 0 0 2px #c6d0db, 0 4px 12px rgba(0,0,0,.55); }
	.hs-tri { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; }
	.hs-col { display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0; }
	.hs-pill { font-size: .62rem; padding: 2px 8px; border-radius: 999px; white-space: nowrap; background: color-mix(in srgb, var(--c) 25%, transparent); border: 1px solid var(--c); color: #fff; }
	.hs-card.col :global(.cardface) { box-shadow: 0 0 0 2px var(--c), 0 4px 12px rgba(0,0,0,.55); }
	.hs-card.sel :global(.cardface) { box-shadow: 0 0 0 3px #efb46a, 0 0 14px rgba(239,180,106,.6); }
	.hs-empty { width: 100%; aspect-ratio: 1192 / 1664; display: grid; place-items: center; border-radius: 6px; border: 1px dashed color-mix(in srgb, var(--c) 50%, transparent); color: #55637a; }
	.hs-extra { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }
	.hs-ult { margin-top: auto; margin-bottom: 12px; display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-radius: 14px;
		background: linear-gradient(90deg, rgba(120,60,190,.28), rgba(40,20,70,.4)); border: 1px solid rgba(165,110,230,.45); }
	.hs-ult.on { border-color: rgba(200,160,255,.8); box-shadow: 0 0 18px rgba(165,110,230,.4); }
	.hs-ultthumb { width: 58px; flex: none; padding: 0; background: none; border: none; cursor: zoom-in; border-radius: 5px; }
	.hs-ultthumb :global(.cardface) { display: block; width: 100%; border-radius: 5px; filter: grayscale(.8) brightness(.55); }
	.hs-ult.on .hs-ultthumb :global(.cardface) { filter: none; box-shadow: 0 0 0 2px #b482f0, 0 0 12px rgba(165,110,230,.7); }
	.hs-ultinfo { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; font-size: .62rem; color: #b9a7d6; }
	.hs-ultinfo b { font-weight: normal; font-size: .82rem; color: #efe0ff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.hs-lv { display: flex; gap: 3px; }
	.hs-lv i { flex: 1; height: 6px; border-radius: 3px; background: rgba(255,255,255,.12); }
	.hs-lv i.on { background: #b482f0; box-shadow: 0 0 5px rgba(180,130,240,.7); }
	.hs-lv i.rdy { animation: hsrdy 1.2s ease-in-out infinite; }
	@keyframes hsrdy { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.hs-seal { font-size: 1.1rem; }
	/* level-up phase */
	.dklv { display: flex; align-items: center; gap: 6px; margin: 0 0 8px; padding: 6px 10px; border-radius: 9px; font-size: .74rem; color: #93a3b8; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.08); }
	.dklv .coin { flex: none; margin-right: 4px; }
	.dklv.hot { color: #1a1206; background: linear-gradient(180deg, #f0c060, #c98a26); border-color: #fbe7b0; }
	.dklv.hot .coin { border-color: #6b4a10; }
	.dkcard.zpick { box-shadow: 0 0 0 2px #f0c060, 0 0 14px rgba(240,192,96,.7); }
	.lvtake { flex: 2 1 auto; white-space: nowrap; }
	.lvtake img { height: 1.1em; width: auto; max-width: 1.5em; flex: none; object-fit: contain; }
	.lvwrap { position: fixed; inset: 0; z-index: 45; }
	.runefix { position: fixed; left: 0; right: 0; top: 18%; z-index: 26; display: flex; justify-content: center; pointer-events: none; }
	.runefix.dk { zoom: var(--uis, 1); }
	.mdoubt { position: absolute; right: -4px; bottom: -3px; z-index: 1; display: grid; }
	.mrune { position: absolute; left: -4px; bottom: -3px; z-index: 1; display: grid; pointer-events: none; }
	.lvwrap.dk { zoom: var(--uis, 1); } /* desktop: in design px, like the rest of the HUD */
	/* Gydion's spellbook window: above the dash (desktop, in design px) / a sheet over the phone dash */
	.spvwrap.dk { zoom: var(--uis, 1); }
	.gywrap { position: fixed; left: 0; right: 0; z-index: 27; display: flex; justify-content: center; pointer-events: none; }
	.gywrap.dk { zoom: var(--uis, 1); bottom: 134px; }
	.gywrap.ph { bottom: calc(100px + env(safe-area-inset-bottom, 0px)); }
	.gywrap.ph > :global(*) { width: 100%; }
	/* upgrades lie upside down, like on the table (item symbol upright) */
	.dkcard :global(.cardface) { transition: transform .5s cubic-bezier(.3,.7,.2,1); }
	.dkcard.zupg :global(.cardface), .dkzone.upg .dkcard :global(.cardface) { transform: rotate(180deg); }
	.deckstack.lvup, .mdeck.lvup { animation: deckpulse 1.4s ease-in-out infinite; border-radius: 6px; }
	@keyframes deckpulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	/* keep the bottom of the last row reachable above the sticky bar */
	.mob .dkzones, .mob .dkgrid, .mob .dkhand { margin-bottom: 12px; }

	/* synced pre-reveal countdown — big number, doesn't block the hand/take-back */
	.countdown { position: fixed; inset: 0; z-index: 57; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; pointer-events: none; }
	.cd-num { font-family: 'Modesto Poster', serif; font-size: 9rem; line-height: .9; color: #f6ead2;
		text-shadow: 0 4px 24px rgba(0,0,0,.85), 0 0 46px rgba(239,180,106,.55); animation: cdpop .9s ease forwards; }
	@keyframes cdpop { 0% { opacity: 0; transform: scale(1.5); } 22% { opacity: 1; transform: scale(1); } 100% { opacity: .5; transform: scale(.9); } }
	.countdown::before { content: ''; position: absolute; left: 50%; top: 50%; width: 560px; height: 420px; transform: translate(-50%, -50%); z-index: -1;
		background: radial-gradient(closest-side, rgba(4,6,12,.62), rgba(4,6,12,0)); pointer-events: none; }
	.cd-num.go { font-size: 5.5rem; color: #ffe2a8; text-shadow: 0 4px 24px rgba(0,0,0,.85), 0 0 50px rgba(255,190,90,.7); }
	.cd-sub { font-size: .85rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 700; color: #f0dcae; padding: 4px 14px; border-radius: 999px; background: rgba(6,9,16,.72); text-shadow: 0 2px 8px rgba(0,0,0,.8); }
	.phasetag.counting { color: #ffcf9b; }

	/* a nudge that landed on you: drops in under the top bar, gives two small shakes, fades (transform / opacity only) */
	.nudge { position: fixed; left: 50%; top: calc(var(--uis, 1) * 150px); z-index: 57; display: flex; align-items: center; gap: 10px; padding: 9px 18px; border-radius: 999px; pointer-events: none;
		font-size: calc(var(--uis, 1) * 17px); color: #f5f1e8; background: rgba(6, 18, 32, 0.95); box-shadow: 0 0 0 2px var(--nc), 0 10px 26px rgba(0, 0, 0, 0.55); white-space: nowrap;
		animation: nudgeIn 3.6s ease both; }
	.nudge.ph { top: 104px; font-size: 14px; padding: 7px 14px; }
	.nudge b { font-weight: 400; color: #f4dfa8; }
	.nudge .ng { display: inline-block; animation: ngShake 0.9s ease 0.3s 2; }
	@keyframes nudgeIn { 0% { transform: translate(-50%, -24px); opacity: 0; } 8%, 85% { transform: translate(-50%, 0); opacity: 1; } 100% { transform: translate(-50%, -10px); opacity: 0; } }
	@keyframes ngShake { 0%, 100% { transform: rotate(0); } 20% { transform: rotate(-22deg); } 45% { transform: rotate(18deg); } 70% { transform: rotate(-10deg); } }
	@media (prefers-reduced-motion: reduce) { .nudge { animation: none; transform: translateX(-50%); } .nudge .ng { animation: none; } }
	/* dramatic reveal curtain */
	/* round-start banner */

	/* Alternative Timelines: the two cards side by side over the board (the dash and its ring stay free below) */
	.tlpick { position: fixed; left: 50%; top: 45%; transform: translate(-50%, -50%); z-index: 45; pointer-events: auto; display: flex; flex-direction: column; align-items: center; gap: 12px;
		padding: 16px 18px 14px; border-radius: 16px; background: rgba(6, 21, 38, 0.97); border: 1px solid rgba(65, 174, 89, 0.6); box-shadow: 0 18px 44px rgba(0, 0, 0, 0.6); color: #e8eef5; }
	.tlh { display: flex; flex-direction: column; align-items: center; gap: 2px; }
	.tlh b { font-weight: 400; font-size: 20px; color: #9ff0b4; letter-spacing: .03em; }
	.tlh span { font-size: 13px; color: #9fb0c2; }
	.tlcards { display: flex; gap: 18px; }
	.tlc { position: relative; width: min(21vw, 27vh, 260px); aspect-ratio: 1192 / 1664; padding: 0; border: 0; border-radius: 5%; background: none; cursor: pointer; transition: transform .18s, opacity .18s; }
	.tlc :global(.cardface) { display: block; width: 100%; height: 100%; border-radius: 5%; box-shadow: 0 0 0 2px rgba(255,255,255,.18); }
	.tlc:hover { transform: translateY(-4px); }
	.tlc.ret { opacity: .55; transform: translateY(10px) scale(.94); }
	.tlc.ret :global(.cardface) { box-shadow: 0 0 0 3px #e5484d; }
	.tlc.keep :global(.cardface) { box-shadow: 0 0 0 3px #41ae59, 0 0 18px rgba(65,174,89,.55); }
	.tlt { position: absolute; left: 50%; bottom: -12px; transform: translateX(-50%); white-space: nowrap; font-style: normal; font-size: 13px; padding: 2px 10px; border-radius: 999px; background: rgba(6, 21, 38, 0.95); }
	.tlt:empty { display: none; }
	.tlc.ret .tlt { color: #ffc9c2; border: 1px solid #e5484d; } .tlc.keep .tlt { color: #bff5cc; border: 1px solid #41ae59; }
	.tlpick.ph { top: 42%; width: calc(100vw - 16px); padding: 12px 10px; }
	.tlpick.ph .tlc { width: min(42vw, 30vh); }
	/* examine */
	.scrim2 { position: fixed; inset: 0; z-index: 40; display: grid; place-items: center; background: rgba(2,4,9,.8); }
	.bigcard { width: min(400px, 62vw); filter: drop-shadow(0 20px 50px rgba(0,0,0,.7)); }
	.exrow { display: flex; align-items: center; justify-content: center; }
	.exrow.multi .bigcard { touch-action: pan-y; }
	.exdots { display: flex; justify-content: center; gap: 6px; margin-top: 10px; }
	.exdots i { width: 7px; height: 7px; border-radius: 50%; background: rgba(255,255,255,.25); }
	.exdots i.on { background: #f0dcae; box-shadow: 0 0 6px rgba(240,220,174,.8); }
	.bigwrap { display: flex; flex-direction: column; align-items: center; gap: 12px; zoom: var(--uis, 1); }
	.bigcard.fxon { filter: drop-shadow(0 0 3px var(--fxc)) drop-shadow(0 0 16px var(--fxc)) drop-shadow(0 20px 50px rgba(0,0,0,.7)); }
	/* lingering-effect controls under a played card */
	.fxctl { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; justify-content: center; padding: 8px 10px; border-radius: 12px;
		background: rgba(11,16,26,.94); border: 1px solid rgba(199,154,78,.5); box-shadow: 0 12px 30px rgba(0,0,0,.5); max-width: min(560px, 92vw); }
	.fxstate { font-size: .78rem; color: #f0dcae; letter-spacing: .03em; }
	.fxstate b { color: #fff; }
	.fxdurs { display: flex; gap: 4px; }
	.fxdur { position: relative; padding: 5px 10px; border-radius: 8px; cursor: pointer; font-size: .72rem; color: #e5e7eb; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.16); }
	.fxdur i { font-style: normal; margin-left: 4px; color: #e8c173; }
	.fxdur.on { background: rgba(199,154,78,.32); border-color: rgba(230,190,110,.85); color: #fff; }
	.fxgo { padding: 5px 14px; border-radius: 8px; cursor: pointer; font-size: .78rem; color: #1a0f06; background: linear-gradient(180deg, #f3d08a, #d4a64a); border: 1px solid #fbe7b0; }
	.fxret { padding: 5px 16px; border-radius: 8px; cursor: pointer; font-size: .78rem; color: #eaf7ee; background: linear-gradient(180deg, #2a9d5c, #17663a); border: 1px solid rgba(160,240,190,.6); }
	.fxdisc { padding: 5px 16px; border-radius: 8px; cursor: pointer; font-size: .78rem; color: #fff; background: linear-gradient(180deg, #e0463c, #a82620); border: 1px solid rgba(255,170,160,.7); }
	/* the very first step of the game: impossible to miss */
	.act.spawnglow { animation: spawnglow 1.4s ease-in-out infinite; position: relative; }
	@keyframes spawnglow { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.act.discard { color: #fff; background: linear-gradient(180deg, #e0463c, #a82620); border-color: rgba(255,170,160,.7); box-shadow: 0 3px 0 #6e1812; }
	.fxend { padding: 5px 12px; border-radius: 8px; cursor: pointer; font-size: .74rem; color: #ffc9c2; background: rgba(220,60,60,.2); border: 1px solid rgba(239,68,68,.5); }
	/* a played card with a live effect: glows in its player's colour + duration badge */
	.fxwrap { position: relative; display: block; }
	/* live effect: the card glows in its player's colour */
	/* drop-shadow on the wrapper follows the card's shape and isn't clipped by the flip face's overflow */
	.fxwrap.fx { filter: drop-shadow(0 0 1.5px var(--fxc)) drop-shadow(0 0 4px var(--fxc)) drop-shadow(0 0 9px color-mix(in srgb, var(--fxc) 70%, transparent)); }
	/* activate-effect prompt in the dash action slot */
	.fxq { font-size: .7rem; color: #f0dcae; letter-spacing: .03em; white-space: nowrap; }
	.fxrow2 { display: flex; gap: 3px; }
	.fxb { height: 24px; padding: 0 8px; border-radius: 7px; cursor: pointer; font-size: .7rem; color: #e5e7eb; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.2); white-space: nowrap; }
	.fxb.yes { color: #1a0f06; background: linear-gradient(180deg, #f3d08a, #d4a64a); border-color: #fbe7b0; }
	.fxb.dur { padding: 0 4px; font-size: .62rem; }
	.fxb.dur.on { background: rgba(199,154,78,.34); border-color: rgba(230,190,110,.9); color: #fff; }
	.fxb.x { padding: 0 6px; }
	.bigcard :global(.cardface) { border-radius: 4%; }

	/* centered preview of a picked hand card */
	.pvscrim { position: fixed; inset: 0; z-index: 30; background: rgba(3,6,12,.55); }
	.pvwrap { position: fixed; inset: 0 0 calc(var(--db, 12px) + var(--dh, 70px) + 14px * var(--uis, 1)) 0; z-index: 31; display: flex; align-items: center; justify-content: center; pointer-events: none; }
	/* as large as the deck's preview: 400 design px, or whatever fits between the top and the dash */
	.pvcard { width: min(400px * var(--uis, 1), 62vw, calc((100vh - var(--db, 12px) - var(--dh, 70px) - 150px * var(--uis, 1)) / 1.396)); border-radius: 5%; pointer-events: auto; perspective: 1400px; }
	.pvflip { position: relative; width: 100%; aspect-ratio: 1192 / 1664; transform-style: preserve-3d; transition: transform .46s cubic-bezier(.4,.15,.2,1); }
	.pvflip.up { transform: rotateY(180deg); }
	.pvface { position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden; border-radius: 3%; overflow: hidden; }
	.pvface.front :global(.cardface) { display: block; width: 100%; border-radius: 3%; }
	.pvcard { box-shadow: 0 0 0 3px var(--glow), 0 0 44px var(--glow), 0 24px 60px rgba(0,0,0,.7); }
	.pvface.back { transform: rotateY(180deg); } /* the drawing is CardBack */
	.pvbar { position: fixed; left: 224px; right: 260px; bottom: calc((var(--db, 12px) + var(--dh, 70px)) / var(--uis, 1) - 8px); zoom: var(--uis, 1); z-index: 32; pointer-events: none; display: flex; gap: 8px; justify-content: center; }
	.pvbar .act { pointer-events: auto; }
	.pvcard { touch-action: pan-y; }
	.pvnav { pointer-events: auto; flex: none; width: 40px; height: 64px; margin: 0 10px; border-radius: 12px; cursor: pointer; font-size: 30px; line-height: 1; color: #f0dcae;
		background: rgba(11,16,26,.7); border: 1px solid rgba(199,154,78,.45); }
	.pvnav:hover { background: rgba(199,154,78,.25); }
	.pvdots { position: absolute; left: 0; right: 0; top: -16px; display: flex; justify-content: center; gap: 5px; pointer-events: none; }
	.pvdots i { width: 6px; height: 6px; border-radius: 50%; background: rgba(255,255,255,.25); }
	.pvdots i.on { background: #f0dcae; box-shadow: 0 0 6px rgba(240,220,174,.8); }

	/* bottom dashboard */
	.dash { position: absolute; left: var(--dx, 224px); bottom: var(--db, 12px); width: 1180px; height: 78px; box-sizing: border-box; transform: scale(var(--ds, 1)); transform-origin: bottom left;
		z-index: 11; display: flex; align-items: center; gap: 18px; padding: 0 14px; border-radius: 13px; color: #e5e7eb;
		background: linear-gradient(90deg, rgb(var(--tcr) / .2), rgba(9,13,22,.84) 26%, rgba(9,13,22,.84) 74%, rgb(var(--tcr) / .16)); border: 1px solid rgb(var(--tcr) / .55); box-shadow: 0 12px 34px rgba(0,0,0,.5), inset 0 1px 0 rgb(var(--tcl) / .14); }
	.dleft { flex: none; display: flex; align-items: center; gap: 10px; }
	.dright { flex: 1; min-width: 0; align-self: stretch; display: flex; align-items: center; gap: 12px; }
	.dact { flex: none; width: 132px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; }
	.dact .act { white-space: nowrap; max-width: 100%; overflow: hidden; text-overflow: ellipsis; padding-left: 10px; padding-right: 10px; }
	.act.takeback { padding: 7px 14px; font-size: .86rem; color: #fff; background: linear-gradient(180deg, #e0463c, #a82620); border-color: rgba(255,170,160,.7); box-shadow: 0 3px 0 #6e1812, 0 0 12px rgba(239,68,68,.45); }
	.act.takeback:hover { filter: brightness(1.1); }
	/* level-8 aura on your own dash — present but not blinding */
	.dash.ultdash { border-color: rgba(165,110,230,.6); box-shadow: 0 12px 34px rgba(0,0,0,.5), 0 0 22px rgba(165,110,230,.28); animation: ultpulse 3.4s ease-in-out infinite; }
	@keyframes ultpulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	/* single-row profile: avatar · name/hero · stats (to cut dashboard height) */
	.dself { display: flex; align-items: center; gap: 10px; flex: none; }
	.dsopen { padding: 0; background: none; border: none; cursor: pointer; color: inherit; text-align: left; font: inherit; }
	.dsnmbtn { flex: none; min-width: 0; max-width: 84px; display: flex; align-items: baseline; gap: 5px; }
	.dsnmbtn:hover .dsnm { color: #fff; }
	.dsbody { display: flex; flex-direction: column; gap: 1px; }
	/* your hero token: team disc + hero symbol + your colour as the ring (matches the board piece) */
	.dsmid { width: 210px; display: flex; flex-direction: column; gap: 1px; line-height: 1.02; }
	.dsname { font-family: 'Modesto Poster', serif; font-size: .92rem; color: #f6ead2; display: flex; align-items: baseline; gap: 5px; min-width: 0; }
	.dsnm { flex: 0 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.dsname em { flex: none; min-width: 2.3em; font-variant-numeric: tabular-nums; font-style: normal; font-size: .56rem; font-weight: 700; color: #9aa8bc; }
	/* initiative: pinned to the right edge at a fixed width ('–' and '12' take the same room) */
	.dsname .initb { align-self: center; padding: 1px 5px 1px 4px; }
	.dsname .initb b { font-size: .82rem; min-width: 1.15em; text-align: center; }
	.dshero { font-size: .58rem; color: #93a3b8; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	/* poison / bounty badges on the portrait's lower corners */
	/* status markers on the name line, pinned just left of the initiative */
	.dsmk { flex: none; margin-left: auto; align-self: center; display: flex; gap: 2px; }
	.dsmk img { width: 15px; height: 15px; object-fit: contain; border-radius: 50%; }
	.dsmk img.pois { box-shadow: 0 0 0 1.5px rgba(65,174,89,.85); }
	.dsmk img.bnty { box-shadow: 0 0 0 1.5px rgba(232,182,74,.9); }
	/* initiative + radius: gold, like the hand buttons, so they read apart from the stats */
	.dsname .initb, .radbtn { width: 46px; height: 20px; box-sizing: border-box; flex: none; }
	.dsname .initb { margin-left: 0; justify-content: center; background: rgba(199,154,78,.2); border-color: rgba(214,170,92,.6); color: #f6e3b4; }
	.dsname .initb.off { opacity: .5; background: rgba(199,154,78,.08); border-color: rgba(199,154,78,.3); }
	.radwrap { position: relative; flex: none; align-self: center; display: flex; }
	.radbtn { display: inline-flex; align-items: center; justify-content: center; gap: 2px; padding: 0 4px; border-radius: 8px; cursor: pointer;
		color: #d8bf8a; background: rgba(199,154,78,.1); border: 1px solid rgba(199,154,78,.4); }
	.radbtn svg { width: 14px; height: 14px; flex: none; }
	.radbtn b { min-width: .6em; font-size: .76rem; line-height: 1; font-variant-numeric: tabular-nums; }
	.radbtn:hover { background: rgba(199,154,78,.24); color: #f6e3b4; }
	.radbtn.on { background: rgba(199,154,78,.3); border-color: rgba(230,190,110,.8); color: #fff3d6; }
	.radbtn.pingbtn { width: 24px; padding: 0; align-self: center; }
	.radbtn.pingbtn.on { animation: pingarm 1s ease-in-out infinite; }
	@keyframes pingarm { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	.radpop { position: absolute; left: 0; bottom: calc(100% + 10px); z-index: 14; width: 196px; padding: 9px; border-radius: 12px;
		background: rgba(11,16,26,.96); border: 1px solid rgba(199,154,78,.5); box-shadow: 0 16px 40px rgba(0,0,0,.6); }
	.radvis { display: flex; gap: 0; margin: 0 0 7px; border-radius: 999px; overflow: hidden; border: 1px solid rgba(216, 179, 106, 0.45); }
	.radvis button { flex: 1; height: 26px; padding: 0; border: 0; font: inherit; font-size: 12px; cursor: pointer; color: #bccbd9; background: rgba(6, 21, 38, 0.9); }
	.radvis button.on { color: #2a1c06; background: linear-gradient(180deg, #f6e2ad, #d8b36a); }
	.radgrid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }
	.radn { padding: 5px 0; border-radius: 8px; cursor: pointer; font-size: .9rem; color: #f0dcae; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.14); }
	.radn:hover { background: rgba(199,154,78,.2); border-color: rgba(199,154,78,.5); }
	.radn.on { background: rgba(199,154,78,.36); border-color: rgba(230,190,110,.85); color: #fff; }
	.tokbtn:disabled { cursor: not-allowed; opacity: .45; }
	.tokglyph { width: 1.4rem; height: 1.4rem; display: grid; place-items: center; font-size: 1.1rem; line-height: 1; color: #d8b56a; }
	.dstats { display: grid; grid-template-columns: repeat(6, 1fr); gap: 3px; margin-top: 3px; }

	/* hand floats above the dashboard, with a clear gap */
	/* --cw = hand card width; scales with the viewport so the fan still fits on a tablet */
	.tray { --cw: calc(150px * var(--uis, 1)); position: absolute; left: calc(224px * var(--uis, 1)); right: calc(260px * var(--uis, 1)); bottom: calc(var(--db, 12px) + var(--dh, 70px) + 36px * var(--uis, 1)); z-index: 10; display: flex; align-items: flex-end; justify-content: center; pointer-events: none;
		clip-path: inset(-800px -800px -60px -800px);
		transition: transform .3s cubic-bezier(.3,.7,.2,1), clip-path .3s cubic-bezier(.3,.7,.2,1); }
	/* auto-hide: sink the hand behind the dash (z 11) so only ~30px of card tips peek
	   out; the clip keeps the sunk part from showing in the gap under the dash */
	.tray.retracted { transform: translateY(calc(var(--cw) * 1.396 + 6px * var(--uis, 1))); clip-path: inset(-800px -800px calc(var(--cw) * 1.396 - 30px * var(--uis, 1) - var(--dh, 70px)) -800px); }
	.hc { width: var(--cw); margin: 0 calc(var(--cw) * -0.11); padding: 0; background: none; border: none; cursor: pointer; pointer-events: auto; transform-origin: bottom center; transform: translateY(var(--y)) rotate(var(--rot)); transition: transform .16s; }
	.hc :global(.cardface) { display: block; width: 100%; border-radius: 6%; box-shadow: 0 8px 18px rgba(0,0,0,.55); }
	/* hovered / tapped card straightens and magnifies so its text is readable */
	.hc:hover { transform: translateY(calc(var(--y) - 36px * var(--uis, 1))) rotate(0deg) scale(1.45); z-index: 5; }
	.hc:hover :global(.cardface) { box-shadow: 0 14px 34px rgba(0,0,0,.7); }
	.tray.retracted .hc:hover { transform: translateY(var(--y)) rotate(var(--rot)); } /* the whole hand rises first */
	/* spread layout: side by side, no overlap; shrink evenly if the hand is wide */
	.tray.spread .hc { flex: 0 1 var(--cw); width: auto; min-width: 0; margin: 0 4px; }

	/* hand display toggles on the dash */
	.handopts { flex: none; display: grid; grid-template-columns: auto auto; grid-template-rows: auto auto; gap: 4px; }
	.hopt.dock { grid-column: 2; grid-row: 1 / 3; height: auto; }
	.hopt.dock svg { width: 1.3rem; height: 1.3rem; }
	.hopt:disabled { opacity: .35; cursor: not-allowed; }
	.hopt { width: 1.95rem; height: 1.6rem; display: grid; place-items: center; padding: 0; border-radius: 7px; cursor: pointer; color: #b9a67c;
		background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.14); transition: background .12s, color .12s; }
	.hopt svg { width: 1.15rem; height: 1.15rem; }
	.hopt:hover { background: rgba(199,154,78,.18); color: #f0dcae; }
	.hopt.on { background: rgba(199,154,78,.26); border-color: rgba(199,154,78,.6); color: #f6ead2; }
	.waithost { max-width: 5.6rem; font-size: .72rem; line-height: 1.15; text-align: center; font-weight: 700; letter-spacing: .02em; color: #b8a06a; font-style: italic; }
	/* persistent ultimate access on the dash (once unlocked) */
	.ultmini { position: relative; width: 40px; padding: 0; background: none; border: none; cursor: zoom-in; border-radius: 5px; overflow: visible; flex: none;
		box-shadow: 0 0 0 2px #b482f0, 0 0 12px rgba(165,110,230,.6), 0 3px 8px rgba(0,0,0,.55); transition: transform .12s; }
	.ultmini :global(.cardface) { display: block; width: 100%; border-radius: 5px; }
	.ultmini:hover { transform: translateY(-3px); }
	.ultmini.locked { aspect-ratio: 1192 / 1664; display: grid; place-items: center; cursor: default; box-shadow: none; border: 1px dashed rgba(180,130,240,.28);
		font-size: .5rem; font-weight: 900; letter-spacing: .08em; color: rgba(200,170,240,.3); }
	.ultmini.locked:hover { transform: none; }
	.ultmini-tag { position: absolute; bottom: -6px; left: 50%; transform: translateX(-50%); font-size: .5rem; font-weight: 900; letter-spacing: .08em; color: #efe0ff;
		background: linear-gradient(180deg, #7a49c4, #5a2f9c); border: 1px solid rgba(180,130,240,.7); border-radius: 5px; padding: 0 5px; }
	/* face-down deck stack on the dash (opens the deck view) */
	.deckstack { position: relative; width: 40px; height: 54px; background: none; border: none; padding: 0; cursor: pointer; flex: none; }
	.deckstack:hover .ds1 { transform: translateY(-3px); }
	.ds-card { position: absolute; inset: 0; border-radius: 5px; overflow: hidden; box-shadow: 0 3px 8px rgba(0,0,0,.55); outline: 1px solid rgba(120,95,55,.5); outline-offset: -1px; }
	.ds3 { transform: translate(5px, 5px); opacity: .7; }
	.ds2 { transform: translate(2.5px, 2.5px); opacity: .85; }
	.ds1 { transition: transform .14s; }
	.ds-count { position: absolute; bottom: -5px; right: -6px; z-index: 2; min-width: 1.05rem; height: 1.05rem; padding: 0 4px; border-radius: 999px;
		display: grid; place-items: center; background: linear-gradient(#2b3444, #171d27); border: 1px solid rgba(199,154,78,.6); color: #f0dcae;
		font-size: .6rem; font-weight: 900; font-variant-numeric: tabular-nums; box-shadow: 0 2px 5px rgba(0,0,0,.5); }
	.act { border: 1px solid rgba(255,255,255,.2); background: rgba(255,255,255,.08); color: #e5e7eb; border-radius: 8px; padding: 6px 14px; font-weight: 700; cursor: pointer; font-size: .82rem; }
	.act.sm { padding: 4px 10px; font-size: .76rem; }
	.act.primary { background: #ef7d22; color: #1a0f06; border-color: transparent; box-shadow: 0 3px 0 #a8560f; }
	.act.danger { background: rgba(220,60,60,.25); border-color: rgba(220,60,60,.5); color: #ffb4b4; }
	.act.ghost { background: transparent; }

	/* coin control (your dash) */
	.coinctl { flex: none; display: flex; align-items: center; gap: 4px; padding: 3px 5px; border-radius: 9px; background: rgba(199,154,78,.12); border: 1px solid rgba(199,154,78,.35); }
	.cbtn { width: 1.15rem; height: 1.15rem; border-radius: 6px; border: 1px solid rgba(255,255,255,.2); background: rgba(255,255,255,.08); color: #e5e7eb; font-weight: 800; cursor: pointer; line-height: 1; padding: 0; }
	.cbtn:hover { background: rgba(255,255,255,.16); }

	/* token tray */
	.tokwrap { position: relative; flex: none; }
	.tokbtn { display: flex; align-items: center; gap: 5px; padding: 5px 9px; border-radius: 9px; cursor: pointer; color: #e8dcc0; font-size: .74rem; font-weight: 700;
		background: rgba(199,154,78,.14); border: 1px solid rgba(199,154,78,.4); }
	.tokbtn.on { background: rgba(199,154,78,.28); }
	.tokbtn { position: relative; }
	.tokbtn img { width: 1.4rem; height: 1.4rem; object-fit: contain; }
	.tokct { position: absolute; top: -6px; right: -6px; min-width: .95rem; height: .95rem; padding: 0 3px; border-radius: 999px; display: grid; place-items: center;
		background: #0b101a; border: 1px solid rgba(199,154,78,.7); color: #f0dcae; font-size: .55rem; font-weight: 900; }
	/* companion (Turret / Pyro): a hex in your colour with its crest — like the board piece */
	.compico { width: 1.6rem; height: 1.6rem; display: block; }
	.mbtns .tokbtn .compico { width: 15px; height: 15px; }
	.tokdrawer { position: absolute; left: 0; bottom: calc(100% + 8px); z-index: 14; width: 232px; padding: 9px; border-radius: 12px;
		background: rgba(11,16,26,.96); border: 1px solid rgba(199,154,78,.5); box-shadow: 0 16px 40px rgba(0,0,0,.6); }
	.toklbl { font-size: .56rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 800; color: #b8a06a; margin: 2px 2px 5px; }
	.toklbl + .tokgrid { margin-bottom: 8px; }
	.tokgrid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }
	/* supply left: a small count on each token; empty = greyed out */
	.tok { position: relative; }
	.tokleft { position: absolute; right: 2px; bottom: 1px; min-width: 14px; height: 14px; padding: 0 3px; box-sizing: border-box; border-radius: 7px; font-size: 10px; line-height: 14px; text-align: center; color: #fff; background: rgba(0,0,0,.72); border: 1px solid rgba(255,255,255,.3); }
	.tok.out { opacity: .35; cursor: not-allowed; filter: grayscale(1); }
	.tok { padding: 4px; border-radius: 8px; cursor: pointer; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1); display: grid; place-items: center; }
	.tok:hover { background: rgba(199,154,78,.2); border-color: rgba(199,154,78,.5); }
	.tok img { width: 100%; aspect-ratio: 1; object-fit: contain; }
	.tokart { display: block; width: 100%; aspect-ratio: 1; }
	.tokart .compico { width: 100%; height: 100%; }
	.tok.emblem { background: rgba(199,154,78,.16); border-color: rgba(199,154,78,.45); }
	.tok.comp { position: relative; grid-column: span 2; display: flex; align-items: center; gap: 6px; padding: 5px 8px; }
	.tok.comp img { width: 1.5rem; height: 1.5rem; aspect-ratio: auto; }
	.tok.comp .toktag { font-size: .64rem; font-weight: 800; letter-spacing: .02em; color: #f0dcae; }
	.tok.marker img { border-radius: 50%; }
	.tokfoot { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 8px; }
	.tokclear { flex: none; padding: 2px 9px; border-radius: 6px; font-size: .62rem; letter-spacing: .04em; cursor: pointer; color: #ffc9c2;
		background: rgba(220,60,60,.18); border: 1px solid rgba(239,68,68,.45); }
	.tokclear:hover:not(:disabled) { background: rgba(220,60,60,.32); }
	.tokclear:disabled { cursor: default; opacity: .35; color: #9aa4b2; background: rgba(255,255,255,.04); border-color: rgba(255,255,255,.12); }
	.tokhint { min-width: 0; font-size: .58rem; color: #8b9bb0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

	.dmine { display: flex; align-items: center; justify-content: center; }
	.dm-slot { cursor: pointer; }
	.dm-slot:hover .roman { color: rgba(255,255,255,.16); }
	.dm-slot .roman.trash { padding: 9px 7px 9px 11px; }
	.dm-slot .roman.trash :global(svg) { width: 100%; height: 100%; }
	/* docked hand: small separate cards inside the dash, at the far right */
	.dockhand { flex: 1; min-width: 0; height: 58px; display: flex; align-items: flex-end; justify-content: center; gap: 4px; padding: 0 2px; border-radius: 9px; box-sizing: border-box; }
	.dockhand.empty { align-items: center; border: 1px dashed rgba(255,255,255,.07); }
	.dockhint { background: none; border: none; cursor: pointer; font-size: .62rem; letter-spacing: .08em; text-transform: uppercase; color: rgba(255,255,255,.16); }
	.dockhint:hover { color: rgba(240,220,174,.55); }
	.dm-turns { display: flex; gap: 5px; align-items: center; }
	/* each slot: a faint Roman numeral behind, the card (if any) on top */
	.dm-slot { position: relative; width: 42px; height: 56px; display: grid; place-items: center; }
	.dm-slot.disc { width: 50px; margin-left: 4px; padding-left: 8px; border-left: 1px solid rgba(255,255,255,.12); }
	.dm-slot .roman { position: absolute; inset: 0; display: grid; place-items: center; font-family: 'Modesto Poster', serif; font-size: 1.6rem; color: rgba(255,255,255,.09); pointer-events: none; }
	.dm-on { position: relative; z-index: 1; width: 100%; }
	/* face-up discard stack (mirrors the deck stack, but cards show face-up) + count */
	.discstack { position: relative; z-index: 1; width: 38px; height: 50px; padding: 0; background: none; border: none; cursor: pointer; }
	.discstack:hover .disc-card { filter: brightness(1.06); }
	.disc-card { position: absolute; left: 50%; top: 0; width: 38px; margin-left: -19px; border-radius: 4px; overflow: hidden;
		box-shadow: 0 2px 5px rgba(0,0,0,.6); transform: translate(calc(var(--i) * 2.5px), calc(var(--i) * 2.5px)); z-index: var(--i); }
	.disc-card :global(.cardface) { display: block; width: 100%; border-radius: 4px; }

	/* zoomed: its own insets are in design px, so the real-px dash height is divided back */
	.ppanel.withdash { bottom: calc(22px + var(--dh, 70px) / var(--uis, 1)); }

	/* ═══════════ phone layout (GameView sets `mobile` at ≤760px) ═══════════
	   top bar 44px (GameView) · player strip 72px · board · hand tips · dash 68px.
	   Every counter has a fixed width so 1- or 2-digit values never shift things. */
	.mstrip { position: absolute; top: 44px; left: 0; right: 0; height: 72px; z-index: 12; display: flex; gap: 6px; padding: 5px 8px;
		overflow-x: auto; overflow-y: hidden; scrollbar-width: none; background: rgba(9,13,22,.9); border-bottom: 1px solid rgba(255,255,255,.08); }
	.mstrip::-webkit-scrollbar { display: none; }
	/* the 2.0 phone (segment 9): the strip sits under the top bar's beam (44 + 10), on the Tide's navy with brass lines;
	   the hand rises from the 100 px bar */
	.mstrip.p2 { top: 54px; height: 70px; background: linear-gradient(180deg, rgba(10, 30, 52, 0.96), rgba(6, 21, 38, 0.94)); border-bottom: 1px solid rgba(216, 179, 106, 0.35); }
	.mstrip.p2 .mpc { background: linear-gradient(180deg, rgb(var(--tcr) / .14), rgba(6, 21, 38, .6)); border: 1px solid rgba(216, 179, 106, .3); box-shadow: inset 0 2px 0 var(--tc); }
	.mstrip.p2 .mpn b { color: #fff; }
	.mstrip.p2 .mpn small { color: rgb(var(--tcl)); }
	.mstrip.p2 .mpic { position: relative; width: 32px; height: 32px; place-items: center; }
	.lring { position: absolute; inset: 0; width: 100%; height: 100%; }
	.lring path { fill: none; stroke: rgba(255, 255, 255, .16); stroke-width: 4; stroke-linecap: round; }
	.lring path.on { stroke: #d8b36a; }
	.lring path.ult { stroke: rgba(138, 79, 209, .45); } .lring path.ult.on { stroke: #a46be8; }
	.mstrip.p2 .mpc { grid-template-columns: 32px 1fr 32px 40px; }
	.msb { grid-column: 1 / 4; grid-row: 2; align-self: end; }
	.tray.mob.p2 { bottom: calc(100px + env(safe-area-inset-bottom, 0px)); }
	/* ── a phone on its side (GameView `land`): Others | Board | You. The top bar stays (44 + the beam); the other players
	   stack in the LEFT column (enemies, then your team), your dash is the RIGHT column, the hand rises from the board's foot.
	   The column widths are GameView's --lw / --rw. */
	.mstrip.land { top: 54px; bottom: 0; left: 0; right: auto; width: var(--lwo); height: auto; transition: transform .25s ease; touch-action: pan-y; padding-left: calc(5px + var(--sl, env(safe-area-inset-left, 0px))) !important; flex-direction: column; gap: 5px; padding: 6px 5px calc(6px + env(safe-area-inset-bottom, 0px));
		overflow-x: hidden; overflow-y: auto; border-bottom: 0; border-right: 1px solid rgba(216, 179, 106, 0.35); box-sizing: border-box; }
	.mstrip.land .mpc { width: auto; flex: none; grid-template-columns: 32px minmax(0, 1fr) 34px; }
	.mstrip.land .mcard { grid-column: 3; width: 34px; }
	/* the initiative rides on the portrait's foot, so the name gets the middle */
	.mstrip.land .mlv { grid-column: 1; grid-row: 1; align-self: end; justify-self: end; z-index: 1; transform: translate(7px, 5px); }
	.mstrip.land .mini { width: auto; min-width: 20px; padding: 0 3px; height: 13px; background: #0a1a2c; }
	.mstrip.land .mini :global(svg) { display: none; }
	.mstrip.land .msb { grid-column: 1 / 3; }
	/* 3 v 3 and up: slimmer chips (no stat row — a tap opens the board) so everyone fits the column */
	.mstrip.land.dense .mpc { height: 46px; grid-template-rows: 36px; }
	.mstrip.land.dense .msb { display: none; }
	.mstrip.land.dense .mcard { grid-row: 1; width: 28px; }
	.mstrip.land .mpc.fally { margin-top: 6px; position: relative; }
	.mstrip.land .mpc.fally::before { content: ''; position: absolute; left: 10px; right: 10px; top: -7px; height: 1px; background: rgba(216, 179, 106, 0.45); }
	/* the hand stays clear of the action pill (it floats there when the dash is shelved); its tucked tips meet the
	   screen's very bottom (the old inset left a strip of board under the cut) */
	/* the hand follows the board column: centred between the columns, and the banners ride the right column's edge
	   (shelved: just above the action pill, which stays in the corner) */
	.tray.mob.land { left: var(--lw); right: var(--rw); bottom: 0; --cw: clamp(54px, 15vh, 66px); transition: left .25s ease, right .25s ease; }
	.bstack.p2.land { right: calc(var(--rw) + 6px); bottom: calc(60px + env(safe-area-inset-bottom, 0px)); overflow: hidden; --bw: min(300px, calc(100vw - var(--lw) - var(--rw) - 12px)); transition: right .25s ease, bottom .25s ease; }
	/* same height open or shelved (clear of the action pill); shelved, the same gap from the screen edge as from the column */
	:global(.gamewrap.rshut) .bstack.p2.land { right: calc(var(--sr, 0px) + 6px); }
	:global(.gamewrap.lshut) .mstrip.land { transform: translateX(-100%); pointer-events: none; }
	/* the grip tabs: drag or tap to shelve / bring back a column */
	/* both tabs at the top of their column, right under the top bar, clear of the hand and banners */
	.sgrip { position: absolute; z-index: 13; top: 62px; width: 22px; height: 52px; padding: 0; display: grid; place-items: center; cursor: pointer; touch-action: none;
		color: #f4dfa8; background: linear-gradient(180deg, rgba(16, 44, 72, 0.97), rgba(6, 21, 38, 0.97)); border: 1px solid rgba(216, 179, 106, 0.45); transition: left .25s ease, right .25s ease; }
	.sgrip svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
	/* both tabs sit at the same height on the column's inner edge; shelved, a tab rests against the screen edge and
	   grows by that side's gap so its arrow clears the notch */
	.sgrip.l { left: var(--lw); border-left: 0; border-radius: 0 12px 12px 0; }
	.sgrip.r { right: var(--rw); border-right: 0; border-radius: 12px 0 0 12px; }
	.sgrip.l.shut { width: calc(22px + var(--sl, 0px)); padding-left: var(--sl, 0px); }
	.sgrip.r.shut { width: calc(22px + var(--sr, 0px)); padding-right: var(--sr, 0px); }
	.bstack.p2 { bottom: calc(108px + env(safe-area-inset-bottom, 0px)); }
	.mpc { flex: none; width: 170px; height: 62px; display: grid; grid-template-columns: 30px 1fr 32px 40px; grid-template-rows: 32px 1fr; column-gap: 4px; row-gap: 2px;
		padding: 3px 5px 3px 7px; border-radius: 10px; cursor: pointer; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1); box-shadow: inset 3px 0 0 var(--tc); }
	.mpic { grid-column: 1; grid-row: 1; align-self: center; display: grid; }
	.mpn { grid-column: 2; grid-row: 1; min-width: 0; align-self: center; display: flex; flex-direction: column; line-height: 1.08; }
	.mpn b, .mdid b { font-weight: normal; font-size: 12px; color: #f6ead2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.mpn small { font-size: 9.5px; color: #93a3b8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.mlv { grid-column: 3; grid-row: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; }
	.mlv em { font-style: normal; font-size: 9px; color: #9aa8bc; white-space: nowrap; }
	.mini { width: 32px; height: 14px; box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 1px; font-style: normal; border-radius: 4px;
		font-size: 9.5px; color: #f6e3b4; background: rgba(199,154,78,.2); border: 1px solid rgba(214,170,92,.55); }
	.mini :global(svg) { width: 8px; height: 8px; flex: none; }
	.mini b { font-weight: normal; min-width: 1.2em; text-align: center; font-variant-numeric: tabular-nums; }
	.mini.off { opacity: .5; }
	.mcard { position: relative; grid-column: 4; grid-row: 1 / 3; align-self: center; width: 40px; }
	/* this player has a lingering effect running (maybe from an earlier turn's card): the whole card glows in their colour */
	.mpc.fxon { border-color: var(--fxc); animation: mpcfx 2.6s ease-in-out infinite; }
	@keyframes mpcfx { 0%, 100% { opacity: 1; } 50% { opacity: 0.72; } }
	/* stats with item-upgrade pips: detailed art, one same-size pip per upgrade (room for 3) */
	.msx { grid-column: 1 / 4; grid-row: 2; display: flex; gap: 2px; align-self: end; }
	.msx > span { position: relative; flex: 1; min-width: 0; height: 19px; display: grid; place-items: end center; padding-bottom: 1px; border-radius: 4px; background: rgba(255,255,255,.03); }
	.msx img { width: 12px; height: 12px; object-fit: contain; opacity: .38; filter: grayscale(.3); }
	.msx > span.up { background: rgba(199,154,78,.16); box-shadow: inset 0 0 0 1px rgba(214,170,92,.45); }
	.msx > span.up img { opacity: 1; filter: none; }
	.msx .pp { position: absolute; top: 2px; left: 0; right: 0; display: flex; justify-content: center; gap: 1.5px; }
	.msx .pp i { flex: none; width: 4px; height: 3px; border-radius: 1px; transform: skewX(-24deg); background: rgb(var(--tcl)); box-shadow: 0 0 3px rgb(var(--tcl)); }
	/* the compact dash */
	.mdash { position: absolute; left: 0; right: 0; bottom: 0; height: calc(72px + env(safe-area-inset-bottom, 0px)); box-sizing: border-box; z-index: 11; display: flex; align-items: center; gap: 4px; padding: 4px 5px calc(4px + env(safe-area-inset-bottom, 0px)); color: #e5e7eb;
		background: linear-gradient(90deg, rgb(var(--tcr) / .22), rgba(9,13,22,.96) 30%); border-top: 1px solid rgb(var(--tcr) / .55); }
	.mdash.ultdash { border-top-color: rgba(165,110,230,.7); }
	.mdl { flex: none; width: 116px; display: flex; flex-direction: column; gap: 3px; }
	.mdl .msx { width: 116px; }
	.mdtop { display: flex; align-items: center; gap: 4px; min-width: 0; }
	.mdme, .mdid { padding: 0; background: none; border: none; color: inherit; cursor: pointer; text-align: left; font: inherit; }
	.mdme { flex: none; display: grid; }
	.mdid { min-width: 0; display: flex; flex-direction: column; line-height: 1.08; }
	.mdid b { font-size: 13px; }
	.mdid small { font-size: 9.5px; color: #93a3b8; white-space: nowrap; }
	.mdid em { font-style: normal; margin-left: 3px; padding: 0 3px; border-radius: 4px; font-size: 8.5px; color: #f0dcae; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.15); }
	.mmid { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 3px; }
	.mslots { width: 100%; display: flex; gap: 2px; justify-content: center; align-items: center; }
	.msl { position: relative; flex: none; width: 27px; }
	.msep { flex: none; width: 1px; height: 30px; margin: 0 1px; background: rgba(255,255,255,.14); }
	.mdisc { height: 36px; display: grid; place-items: center; border: 1px dashed rgba(255,255,255,.2); border-radius: 4px; }
	.mdstack { position: relative; width: 100%; padding: 0; background: none; border: none; cursor: pointer; }
	.mdstack :global(.cardface) { display: block; width: 100%; border-radius: 4px; }
	.mtrash { width: 14px; color: rgba(255,255,255,.25); display: grid; }
	.mtrash :global(svg) { width: 100%; }
	.mdeck { height: 36px; padding: 0; border-radius: 4px; cursor: pointer; display: grid; border: 1px solid rgba(120,95,55,.6);
		background: #efe9db; box-shadow: 2px 2px 0 #cbbf9f, 3px 3px 0 #b9ad8c; }
	.mdeck { position: relative; overflow: visible; }
	.mdeck-card { display: block; width: 100%; height: 100%; border-radius: 3px; overflow: hidden; }
	.mdeck b { position: absolute; right: -5px; bottom: -5px; min-width: 15px; height: 15px; padding: 0 3px; box-sizing: border-box; border-radius: 8px; display: grid; place-items: center;
		font-weight: normal; font-size: 9px; line-height: 1; color: #fff; background: #1c140a; border: 1px solid #c79a4e; font-variant-numeric: tabular-nums; box-shadow: 0 1px 3px rgba(0,0,0,.6); }
	.mbtns { flex: none; display: grid; grid-template-columns: repeat(2, 36px); grid-template-rows: repeat(3, 18px); gap: 3px; }
	.mb, .mbtns .radbtn, .mbtns .tokbtn { width: 36px; height: 18px; box-sizing: border-box; padding: 0; border-radius: 5px; display: inline-flex; align-items: center; justify-content: center; gap: 1px;
		font-size: 9.5px; color: #f6e3b4; background: rgba(199,154,78,.16); border: 1px solid rgba(199,154,78,.45); cursor: pointer; }
	.mb b, .mbtns .radbtn b { font-weight: normal; min-width: 1.35em; font-size: 9.5px; text-align: center; font-variant-numeric: tabular-nums; }
	.mb :global(svg), .mbtns .radbtn svg { width: 12px; height: 12px; flex: none; }
	.mb .inicon { width: 9px; height: 9px; }
	.mbtns .tokbtn img, .mbtns .tokbtn .tokglyph { width: 13px; height: 13px; font-size: 10px; }
	.mbtns .tokwrap, .mbtns .radwrap { position: relative; display: flex; align-self: auto; }
	.mb.on { background: rgba(199,154,78,.32); border-color: rgba(230,190,110,.85); color: #fff3d6; }
	.mb.off { opacity: .5; }
	.mb.undo { font-size: 13px; color: #ffe3de; background: linear-gradient(180deg, rgba(224,70,60,.55), rgba(168,38,32,.55)); border-color: rgba(255,150,140,.65); }
	.mb.undo:disabled { opacity: .32; cursor: not-allowed; }
	.mbtns .radpop, .mbtns .tokdrawer { left: auto; right: 0; bottom: calc(100% + 8px); }
	.mdisc .discpop.up { left: 50%; transform: translateX(-50%); }
	/* the action row under the slots: fixed height, so nothing moves when it fills */
	.mact { height: 22px; display: flex; align-items: center; justify-content: center; gap: 4px; }
	.mact .act { padding: 0 11px; height: 22px; font-size: .72rem; white-space: nowrap; box-shadow: none; }
	.mact .act.primary { box-shadow: 0 2px 0 #a8560f; }
	.mact .fxq { font-size: .66rem; }
	.mact .fxb { height: 22px; font-size: .68rem; }
	.mact .fxb.dur { padding: 0 6px; }
	.mact .waithost { max-width: none; white-space: nowrap; font-size: .68rem; }
	/* hand tips: fixed card size; hidden = just the tops peek above the dash */
	/* phone banner hand: a stack on the right above the dash; tucked = slid right, only the markers peek out */
	.bstack { --bw: clamp(230px, 72vw, 320px); position: absolute; right: 6px; bottom: calc(80px + env(safe-area-inset-bottom, 0px)); z-index: 10; width: var(--bw); display: flex; flex-direction: column; gap: 3px;
		transition: transform .28s cubic-bezier(.2,.8,.2,1); filter: drop-shadow(0 6px 14px rgba(0,0,0,.6)); }
	.bstack :global(.bn) { --bh: clamp(34px, 5.2vh, 44px); }
	/* only the banners themselves take touches — the stack's box would otherwise swallow board pans/pinches */
	.bstack { pointer-events: none; }
	.bwrap { pointer-events: auto; transition: transform .26s cubic-bezier(.2,.8,.2,1); }
	.bwrap.tucked { transform: translateX(calc(var(--bw) - clamp(34px, 5.2vh, 44px) * 1.4 + 4px)); }
	.bsgap { height: 4px; }
	.tray.mob { --cw: 62px; left: 0; right: 0; bottom: calc(72px + env(safe-area-inset-bottom, 0px)); justify-content: center; }
	.tray.mob.retracted { transform: translateY(calc(var(--cw) * 1.396 - 30px)); clip-path: inset(-800px -800px calc(var(--cw) * 1.396 - 30px) -800px); }

	/* phone-size overlays: preview, boards, deck, reveal */
	@media (max-width: 760px) {
		.pvwrap { inset: 116px 0 150px 0 !important; }
		.pvcard { width: min(62vw, 250px); }
		.pvbar { left: 0 !important; right: 0 !important; bottom: 110px !important; zoom: 1; }
		.modal, .modal.board, .deckmodal { width: 97vw; max-height: 88vh; padding: 10px; }
		.turns { gap: 4px; }
		.tbox { padding: 5px 4px 6px; border-radius: 10px; }
		.dkgrid { grid-template-columns: repeat(3, 1fr); }
		.bigcard { width: min(78vw, 320px); }
		.exrow.multi .bigcard { width: min(68vw, 300px); }
		.exrow .pvnav { width: 30px; height: 56px; margin: 0 5px; font-size: 24px; }
	}
	/* a phone on its side: the preview sits over the board column, sized by the height */
	@media (orientation: landscape) and (max-height: 520px) {
		.pvwrap { inset: 54px var(--rw, 0px) 46px var(--lw, 0px) !important; }
		.pvcard { width: min(250px, calc((100dvh - 54px - 58px) / 1.396)); }
		.pvbar { left: var(--lw, 0px) !important; right: var(--rw, 0px) !important; bottom: 8px !important; zoom: 1; }
		.bigcard { width: min(320px, calc((100dvh - 96px) / 1.396)); }
		.exrow.multi .bigcard { width: min(300px, calc((100dvh - 96px) / 1.396)); }
	}
</style>

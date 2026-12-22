<script lang="ts">
	// A REPLAY, STRIPPED BACK (2026-12, the user: the game's HUD got in the way — "the UI is really getting in the way of
	// this being a REPLAY"; mock-up 'Simple replay'): the board fills the screen (GameView `bare`: board, sea and the big
	// moments' splashes only), and over it ONE score strip, the players' tally (left; phones: on top), this turn's cards
	// in the order they act with the one acting enlarged (right; phones: a row above the line), ONE line saying who does
	// what, and ONE bar. On the board: who did what (ActLayer: the actor's ring, arrows, swords, shields, skulls).
	// The states come from replayWatch.ts through a pretend session; playing forward one step at a time lets the game
	// play its own moments (a push, the minion battle, the victory); a jump is quiet.
	import { onDestroy, onMount } from 'svelte';
	import GameView from '$lib/GameView.svelte';
	import { stateAt, playersOf, VIEWER, type Watch } from '$lib/replayWatch';
	import { replaySession } from '$lib/replaySession';
	import type { Step } from '$lib/replay';
	import { hindsightOf } from '$lib/hindsight';
	import ActLayer from '$lib/rewatch/ActLayer.svelte';
	import ReplayIcons from '$lib/rewatch/ReplayIcons.svelte';
	import { ICON_CREDIT } from '$lib/rewatch/iconPaths';
	import { buildAt, picksOf, treeOf, type Moment } from '$lib/rewatch/build';
	import { cardsAt, type Cards } from '$lib/rewatch/hands';
	import type { GameEvent } from '$lib/recorder';
	import StatBubbles from '$lib/hud2/StatBubbles.svelte';
	import MiniTree from '$lib/rewatch/MiniTree.svelte';
	import Summary from '$lib/rewatch/Summary.svelte';
	import type { SumPlayer, SumMoment } from '$lib/rewatch/summary';
	import type { BuildStep } from '$lib/recorder';
	import type { PlayerCardState } from '$lib/cards/cardstate';
	import { zoneTable } from '$lib/zones';
	import { LANE } from '$lib/battle';
	import Card from '$lib/cards/Card.svelte';
	import { heroCards } from '$lib/cards/deck';
	import { heroById, portraitCss } from '$lib/heroes';
	import { LANE_WORD } from '$lib/hindsight';
	import { colorHex } from '$lib/match';
	import StatToken from '$lib/landing/StatToken.svelte';
	import WaveHex from '$lib/landing/WaveHex.svelte';
	import { emblemUrl } from '$lib/teamEmblem';

	export let w: Watch;
	export let onLeave: () => void = () => {};
	// whose side the board is seen from: the Titans' by default (their base at the bottom), or flipped to the
	// Atlanteans'. Remembered per browser.
	let side: 'blue' | 'orange' = 'blue';
	let tallyH = 0; // portrait phones: the flip button sits under the players' tally, at the board's top right
	try { if (typeof localStorage !== 'undefined' && localStorage.getItem('goa2-replay-side') === 'orange') side = 'orange'; } catch { /* default */ }
	function flipSide() {
		side = side === 'blue' ? 'orange' : 'blue';
		try { localStorage.setItem('goa2-replay-side', side); } catch { /* not kept */ }
	}
	/** the step to open on */
	export let start = 0;

	const steps = w.rp.steps;
	let at = Math.max(0, Math.min(steps.length - 1, start));
	const h = hindsightOf(w);
	/** the moment before a fight ends (its outcome isn't drawn yet) */
	let pre = false;
	// a number in the tally that just changed (stepping forward) flashes once
	let flash = new Set<string>();
	const session = replaySession(stateAt(w, at, null, Date.now()), playersOf(w));
	// each turn's reveal moment, kept while the turn lasts (the game screen shows no curtain here: `noCurtain`)
	let revealKey = '', revealT = 0;
	function show(n: number, prev: number | null) {
		at = Math.max(0, Math.min(steps.length - 1, n));
		pre = false;
		const s = steps[at], key = `${s.r}-${s.t}`, now = Date.now();
		if (s.kind === 'plan') revealKey = '';
		else if (key !== revealKey) { revealKey = key; revealT = now - 50; }
		// spartan: no attack / defeat banners and no minion-battle splash — the board's marks, the line and a small cue say it
		const st = stateAt(w, at, prev, now, revealT);
		const bn = st.battleNews;
		session.set({ ...st, lastDefeat: null, attacks: {}, battleNews: null, wonBy: null }); // the end is the replay's own summary
		flash = prev === at - 1 ? changed(prev, at) : new Set();
		// stepping onto the last card by hand opens the summary too (playing gets there through holdWin)
		if (at === steps.length - 1 && prev === at - 1 && !playing) { if (winT) clearTimeout(winT); winT = setTimeout(() => { winT = null; sumOpen = true; }, 2200); }
		if (at < steps.length - 1) sumOpen = false;
		// a small cue when a new turn or the minion battle starts (playing forward, or a jump to it)
		const before = prev != null ? steps[prev] : null;
		if (s.kind === 'battle' && before?.kind !== 'battle') {
			say('battle', `Round ${s.r} · Minion battle`, '', battleOf(at, bn));
		} else if (s.kind === 'level' && before?.kind !== 'level') say('level', `Round ${s.r} · Level up`, '');
		else if ((s.kind === 'plan' || s.kind === 'act') && (!before || before.r !== s.r || before.t !== s.t || before.kind === 'battle' || before.kind === 'level'))
			say(before && before.r !== s.r ? 'round' : 'turn', `Round ${s.r} · Turn ${['I', 'II', 'III', 'IV'][s.t - 1] ?? s.t}`, before && before.r !== s.r ? 'A new round' : '');
	}

	// the cue (a small pill under the score strip), gone after a moment
	type Side = { team: 'orange' | 'blue'; roles: string[]; n: number };
	type BattleCue = { left: Side; right: Side; loser: 'orange' | 'blue' | null; remove: number };
	let cue: { n: number; kind: string; t: string; sub: string; b?: BattleCue } | null = null, cueN = 0, cueT: ReturnType<typeof setTimeout> | null = null;
	function say(kind: string, t: string, sub: string, b?: BattleCue) {
		cue = { n: ++cueN, kind, t, sub, b };
		if (cueT) clearTimeout(cueT);
		cueT = setTimeout(() => (cue = null), (kind === 'battle' ? 3600 : 2000) / Math.min(speed, 2));
	}
	// who fought the minion battle: each team's minions in the battle zone as it began (heavy, melee, ranged)
	const zt = zoneTable(w.map);
	const ROLE_ORDER: Record<string, number> = { heavy: 0, melee: 1, ranged: 2 };
	function battleOf(n: number, bn: { orange: number; blue: number; loser: 'orange' | 'blue' | null; remove: number } | null | undefined): BattleCue {
		const before = steps[Math.max(0, n - 1)], zone = LANE[before.score.lane] ?? '';
		const roles = { orange: [] as string[], blue: [] as string[] };
		for (const [id, hex] of Object.entries(before.p)) {
			const t = pcs[id];
			if (t?.k !== 'minion' || zt[hex] !== zone) continue;
			(t.tm === 'blue' ? roles.blue : roles.orange).push(t.ro ?? 'melee');
		}
		for (const k of ['orange', 'blue'] as const) roles[k].sort((a, b) => (ROLE_ORDER[a] ?? 9) - (ROLE_ORDER[b] ?? 9));
		const side = (team: 'orange' | 'blue'): Side => ({ team, roles: roles[team], n: bn ? bn[team] : roles[team].length });
		return { left: side('orange'), right: side('blue'), loser: bn?.loser ?? null, remove: bn?.remove ?? 0 };
	}
	const TEAM_WORD = { orange: 'Atlanteans', blue: 'Titans' } as const;

	// ── playback: each step waits long enough for the moment the game plays on it ──
	let playing = false;
	let speed = 1;
	let timer: ReturnType<typeof setTimeout> | null = null;
	function holdFor(s: Step, prev: Step | null): number {
		let ms = s.kind === 'plan' ? 2200 : s.kind === 'battle' ? 3200 : s.kind === 'level' ? 2200 : 1900;
		if (s.fell.length) ms += 1600; // a hero fell: time to read the board
		if (prev && (s.score.lane !== prev.score.lane || s.score.waves < prev.score.waves)) ms += 4200; // the push splash
		return ms / speed;
	}
	// a fight first shows its attack (the game's attack splash), then how it ended
	let fightT: ReturnType<typeof setTimeout> | null = null;
	function next() {
		if (at >= steps.length - 1) { pause(); return; }
		const prev = at, nx = steps[at + 1];
		const fight = nx.kind === 'act' ? nx.clashes.find((c) => c.kind === 'attack') : null;
		if (fight && playing) {
			at = at + 1;
			pre = true;
			session.set({ ...stateAt(w, at, null, Date.now(), revealT, { by: fight.by, v: fight.v }), attacks: {}, wonBy: null });
			fightT = setTimeout(() => { fightT = null; show(prev + 1, prev); schedule(); }, 1500 / speed);
			return;
		}
		show(at + 1, prev);
		if (at === steps.length - 1 && w.winner) holdWin();
		schedule();
	}
	// the last step first plays its own moment (the deciding defeat or push), then the game's victory screen
	let winT: ReturnType<typeof setTimeout> | null = null;
	function holdWin() {
		if (winT) clearTimeout(winT);
		winT = setTimeout(() => { winT = null; pause(); sumOpen = true; }, 3800 / speed);
	}
	function schedule() {
		if (timer) clearTimeout(timer);
		timer = null;
		if (!playing) return;
		timer = setTimeout(next, holdFor(steps[at], at > 0 ? steps[at - 1] : null));
	}
	function play() { if (at >= steps.length - 1) show(0, null); playing = true; schedule(); }
	function pause() { playing = false; if (timer) clearTimeout(timer); timer = null; if (fightT) { clearTimeout(fightT); fightT = null; show(at, null); } }
	const toggle = () => (playing ? pause() : play());
	const setSpeed = (v: number) => { speed = v; if (playing) schedule(); };
	function stepBy(d: number) { pause(); const prev = at; show(at + d, d === 1 ? prev : null); }
	const seek = (n: number) => { const was = playing; pause(); show(n, null); if (was) play(); };
	const turnKey = (s: Step) => `${s.r}-${s.kind === 'battle' || s.kind === 'level' ? 9 : s.t}`;
	function turnJump(dir: 1 | -1) {
		let i = at;
		const here = turnKey(steps[at]);
		if (dir > 0) { while (i < steps.length - 1 && turnKey(steps[i]) === here) i++; }
		else { while (i > 0 && turnKey(steps[i]) === here) i--; const p = turnKey(steps[i]); while (i > 0 && turnKey(steps[i - 1]) === p) i--; }
		seek(i);
	}
	function onKey(e: KeyboardEvent) {
		if (!e.isTrusted || (e.target as HTMLElement)?.closest('input, textarea')) return;
		if (e.key === ' ') { toggle(); e.preventDefault(); }
		else if (e.key === 'ArrowRight') { stepBy(1); e.preventDefault(); }
		else if (e.key === 'ArrowLeft') { stepBy(-1); e.preventDefault(); }
		else if (e.key === 'ArrowDown') { turnJump(1); e.preventDefault(); }
		else if (e.key === 'ArrowUp') { turnJump(-1); e.preventDefault(); }
		else if (e.key === '+' || e.key === '=') nudgeSpeed(1);
		else if (e.key === '-' || e.key === '_') nudgeSpeed(-1);
	}
	onMount(() => show(at, null)); // paused until the viewer presses play (the user, 2026-12)
	onDestroy(() => { pause(); if (winT) clearTimeout(winT); if (cueT) clearTimeout(cueT); });


	// ── what the screen shows ──
	$: step = steps[at];
	const N = steps.length;
	const pct = (i: number) => (N > 1 ? (i / (N - 1)) * 100 : 0);
	const roundAt = steps.map((s, i) => (i === 0 || steps[i - 1].r !== s.r ? i : -1)).filter((i) => i >= 0);
	let bar: HTMLDivElement;
	// the timeline: click anywhere to go there, or drag the knob (the board follows while you drag)
	const stepAtX = (x: number) => { const r = bar.getBoundingClientRect(); return Math.max(0, Math.min(N - 1, Math.round(((x - r.left) / r.width) * (N - 1)))); };
	function trackDown(e: PointerEvent) {
		const was = playing;
		pause();
		show(stepAtX(e.clientX), null);
		bar.setPointerCapture(e.pointerId);
		const mv = (ev: PointerEvent) => { const n = stepAtX(ev.clientX); if (n !== at) show(n, null); };
		const up = () => { bar.removeEventListener('pointermove', mv); bar.removeEventListener('pointerup', up); bar.removeEventListener('pointercancel', up); if (was) play(); };
		bar.addEventListener('pointermove', mv); bar.addEventListener('pointerup', up); bar.addEventListener('pointercancel', up);
	}
	const SPEEDS = [0.5, 1, 1.5, 2, 3, 4];
	function nudgeSpeed(d: number) { const i = SPEEDS.indexOf(speed); setSpeed(SPEEDS[Math.max(0, Math.min(SPEEDS.length - 1, (i < 0 ? 1 : i) + d))]); }
	const P = w.rp.st.players;
	const pcolor = (pid: string) => colorHex((w.data.players?.[pid]?.color as string) ?? '');
	const teamHex = (pid: string) => (P[pid]?.team === 'blue' ? '#2f7fe6' : '#ef7d22');
	const heroName = (pid: string) => heroById(P[pid]?.hero ?? '')?.name ?? '';
	const pids = Object.keys(P).sort((a, b) => (P[a].seat ?? 0) - (P[b].seat ?? 0));
	const teamPids = { orange: pids.filter((p) => P[p].team !== 'blue'), blue: pids.filter((p) => P[p].team === 'blue') };
	/** a player's numbers after step n: level, defeats, falls, minions, coins */
	function tally(pid: string, n: number) {
		const s = steps[n];
		return {
			lv: s.score.lv[pid] ?? 1,
			k: h.kills.filter((x) => x.by === pid && x.step <= n).length,
			d: h.kills.filter((x) => x.v === pid && x.step <= n).length,
			m: h.minions[pid]?.[n] ?? 0,
			g: s.score.coins[pid] ?? 0
		};
	}
	function changed(a: number, b: number) {
		const out = new Set<string>();
		for (const pid of pids) {
			const x = tally(pid, a), y = tally(pid, b);
			for (const k of ['lv', 'k', 'd', 'm', 'g'] as const) if (x[k] !== y[k]) out.add(`${pid}:${k === 'd' ? 'k' : k}`);
		}
		return out;
	}
	$: rows = Object.fromEntries(pids.map((p) => [p, tally(p, at)]));
	// each hero's upgrade path as it stood at this step (the recorder's builds): a three-bar tree in their tally row,
	// and a tap opens their card — stat items, every Tier II / III pick in order (spoiler-free: only the picks made so far)
	const builds = (w.data.builds ?? {}) as Record<string, BuildStep[]>;
	const COLS = ['RED', 'BLUE', 'GREEN'] as const;
	$: mom = { r: step.r, t: step.t, kind: step.kind } as Moment;
	$: trees = Object.fromEntries(pids.map((p) => [p, treeOf(P[p].hero, buildAt(builds[p], mom))]));
	let open: string | null = null;
	$: openPicks = open ? picksOf(P[open].hero, builds[open], mom) : [];
	function csOf(pid: string): PlayerCardState {
		const b = buildAt(builds[pid], mom);
		return { hero: P[pid].hero, level: b?.lv ?? 1, coins: 0, hand: b?.keep ?? [], turns: [null, null, null, null], pending: null, discard: [], removed: [], upgrade: b?.up ?? [], items: {}, ultimate: !!b?.ult } as PlayerCardState;
	}
	const toggleOpen = (pid: string) => (open = open === pid ? null : pid);
	// each player's cards after the step (the hand, this round's turns, the discard pile): a count on their face in the
	// tally, the Cards tab of their card, and why a fallen hero didn't defend (a tester's ask: replays for analysis)
	let ptab: 'up' | 'cards' = 'up';
	const evBy: Record<string, GameEvent[]> = Object.fromEntries(pids.map((p) => [p, ((w.data.ev ?? []) as GameEvent[]).filter((e) => 'by' in e && e.by === p)]));
	const shotsD = (w.data.shots ?? []) as { h?: Record<string, number[]>; d?: Record<string, number[]> }[];
	const segAt = (s: Step) => (w.rp.st.acts[s.n]?.i ?? -1) as number;
	function handOf(pid: string, s: Step): Cards {
		const round = w.played[s.r] ?? {};
		const played = Object.fromEntries(Object.entries(round).map(([t, m]) => [t, m?.[pid] ?? null]));
		const sh = shotsD[s.n];
		return cardsAt({ hero: P[pid].hero, builds: builds[pid], ev: evBy[pid], played, r: s.r, t: s.t, kind: s.kind, seg: segAt(s),
			now: s.order.find((o) => o.pid === pid)?.card ?? round[s.t]?.[pid] ?? null, shotHand: sh?.h?.[pid] ?? null, shotDisc: sh?.d?.[pid] ?? null });
	}
	$: hands = Object.fromEntries(pids.map((p) => [p, handOf(p, step)])) as Record<string, Cards>;
	const WHY: Record<string, string> = { attack: 'Defence', force: 'Forced' };

	// ── the end: the summary (who won, everyone's numbers, the MVP, moments to jump back to) ──
	let sumOpen = false;
	const LAST = steps.length - 1, endS = steps[LAST];
	const endM = { r: endS.r, t: endS.t, kind: 'level' } as Moment;
	const sumPlayers: SumPlayer[] = pids.map((pid) => ({
		pid, name: P[pid].name, hero: P[pid].hero, team: P[pid].team === 'blue' ? 'blue' : 'orange', color: pcolor(pid),
		lv: endS.score.lv[pid] ?? 1, k: h.final[pid]?.k ?? 0, d: h.final[pid]?.d ?? 0, a: h.final[pid]?.a ?? 0,
		m: h.minions[pid]?.[LAST] ?? 0, gold: h.final[pid]?.gold ?? 0, tree: treeOf(P[pid].hero, buildAt(builds[pid], endM))
	}));
	// MVP: the most to the team's cause — takedowns first, then minions and gold, falls count against
	const mvpScore = (p: SumPlayer) => p.k * 3 + p.m * 0.5 + p.gold * 0.1 - p.d;
	const mvp = sumPlayers.length ? sumPlayers.reduce((a, b) => (mvpScore(b) > mvpScore(a) ? b : a)).pid : null;
	const at3 = (n: number) => { const s = steps[n]; return `R${s.r}${s.kind === 'battle' ? ' · Battle' : s.kind === 'level' ? '' : ` · Turn ${['I', 'II', 'III', 'IV'][s.t - 1]}`}`; };
	const who = (pid: string) => `${P[pid]?.name ?? ''} (${heroName(pid)})`;
	const sumMoments: SumMoment[] = [
		...(h.kills[0] ? [{ step: h.kills[0].step, label: `First blood · ${at3(h.kills[0].step)}`, text: `${who(h.kills[0].by)} defeats ${who(h.kills[0].v)}`, kind: 'kill' as const }] : []),
		...h.pushes.slice(0, 3).map((pu) => ({ step: pu.step, label: `Push · ${at3(pu.step)}`, text: `The ${TEAM_WORD[pu.winner]} push to ${LANE_WORD[pu.to] ?? 'the throne'}`, kind: 'push' as const })),
		...(h.turning != null && w.winner ? [{ step: h.turning, label: `Turning point · ${at3(h.turning)}`, text: `The ${TEAM_WORD[w.winner as 'orange' | 'blue']} take the lead for good`, kind: 'turn' as const }] : []),
		...(endS.card ? [{ step: LAST, label: `The end · ${at3(LAST)}`, text: `${who(endS.card.pid)} — ${endS.card.name}`, kind: 'end' as const }] : [])
	].sort((a, b) => a.step - b.step);
	// the turn's cards in the order they act; the one acting now is enlarged
	$: order = step.kind === 'battle' || step.kind === 'level' ? [] : step.order;
	$: nowPos = step.kind === 'act' ? step.pos : -1;
	const cardFor = (pid: string, idx: number | null) => (idx == null ? null : heroCards(P[pid]?.hero ?? '')[idx] ?? null);
	const TURN = ['I', 'II', 'III', 'IV'];
	$: turnWord = step.kind === 'battle' ? 'Minion battle' : step.kind === 'level' ? 'Level up' : `Turn ${TURN[step.t - 1] ?? step.t}`;
	$: nowCard = step.card ? cardFor(step.card.pid, step.card.card) : null;
	$: actor = step.card?.pid ?? null;
	// the line: who did what this step, shortest first-said
	$: what = whatOf(at);
	function whatOf(n: number): { text: string; kind: '' | 'kill' | 'push' | 'block'; icon?: string; wave?: 'orange' | 'blue'; why?: string } {
		const s = steps[n];
		const k = h.kills.find((x) => x.step === n);
		if (k) return { text: `Defeats ${P[k.v]?.name ?? ''} (${heroName(k.v)})${h.kills[0] === k ? ' · first blood' : ''}`, kind: 'kill', icon: 'skull', why: fallWhy(k.v, s) };
		const pu = h.pushes.find((x) => x.step === n);
		if (pu) return { text: `The ${pu.winner === 'orange' ? 'Atlanteans' : 'Titans'} push to ${LANE_WORD[pu.to] ?? 'the throne'}`, kind: 'push', wave: pu.winner };
		if (s.kind === 'plan') return { text: 'Everyone chooses a card', kind: '' };
		if (s.kind === 'battle') return { text: 'The minions in the battle zone fight', kind: '' };
		if (s.kind === 'level') return { text: 'Heroes level up', kind: '' };
		const c = s.clashes.find((x) => x.by === s.pid && x.kind === 'attack');
		if (c) return { text: c.out === 'defended' ? `Attacks ${P[c.v]?.name ?? ''} — blocked` : `Attacks ${P[c.v]?.name ?? ''}`, kind: c.out === 'defended' ? 'block' : '', icon: c.out === 'defended' ? 'shield' : 'swords' };
		const f = s.clashes.find((x) => x.by === s.pid && x.kind !== 'attack');
		if (f) return { text: `Makes ${P[f.v]?.name ?? ''} discard`, kind: '' };
		const pid = s.pid ?? '';
		const mk = n > 0 ? (h.minions[pid]?.[n] ?? 0) - (h.minions[pid]?.[n - 1] ?? 0) : 0;
		if (mk > 0) return { text: `Defeats ${mk === 1 ? 'a minion' : `${mk} minions`}`, kind: '' };
		if (s.moved.some((m) => m.id === pid)) return { text: 'Moves', kind: '' };
		return { text: 'Plays the card', kind: '' };
	}
	/** why a fallen hero didn't hold: defended and still fell, chose not to, or had nothing to defend with */
	function fallWhy(v: string, s: Step): string {
		const cl = s.clashes.find((c) => c.v === v && c.out === 'died');
		if (!cl) return '';
		const seg = segAt(s);
		const dc = evBy[v]?.find((e) => e.k === 'disc' && e.r === s.r && e.t === s.t && e.i === seg && e.why !== '') as { card: number } | undefined;
		const word = cl.kind === 'force' ? 'discard' : 'defend';
		if (dc) return `${P[v]?.name ?? ''} defended with ${cardFor(v, dc.card)?.name ?? 'a card'} — and still fell`;
		if (cl.disc) return `${P[v]?.name ?? ''} defended — and still fell`;
		const left = handOf(v, s).hand.length;
		return left ? `${P[v]?.name ?? ''} chose not to ${word} · ${left} card${left === 1 ? '' : 's'} in hand` : `${P[v]?.name ?? ''} had no cards in hand to ${word} with`;
	}
	let big: { hero: string; card: NonNullable<ReturnType<typeof cardFor>> } | null = null;
	function read(pid: string, idx: number | null) { const c = cardFor(pid, idx); if (c) { pause(); big = { hero: P[pid].hero, card: c }; } }
	const pcs = (w.data.pcs ?? {}) as Record<string, { k: string; tm: string; o?: string; ro?: string }>;
	const colorOf = (id: string) => { const t = pcs[id]; if (!t) return '#fff'; if (t.k === 'hero') return pcolor(t.o ?? id); return t.tm === 'blue' ? '#2f7fe6' : t.tm === 'orange' ? '#ef7d22' : '#d6b26a'; };
	const kindOf = (id: string) => pcs[id]?.k ?? 'token';
	// the room the overlays take (px), so the island rests clear of them
	let vw = 1440, vh = 900;
	// a phone on its side: the tally down the left, the turn's cards down the right, the line and the bar along the foot
	$: land = vw > vh && vh <= 520;
	let orderW = 0;
	$: phone = vw <= 760 && !land;
	$: inset = land ? { t: 44, b: 120, l: 196, r: 8 } : phone ? { t: 52 + 30 * Math.max(teamPids.orange.length, teamPids.blue.length) + 14, b: 236, l: 0, r: 0 } : { t: 64, b: 130, l: 296, r: 232 };
	const laneWord = (l: number) => (LANE_WORD[l] ?? '').replace(/^the /, '').replace(/^./, (c) => c.toUpperCase());
</script>

<svelte:window on:keydown={onKey} bind:innerWidth={vw} bind:innerHeight={vh} />

<div class="rpw" class:phone class:land>
	<ReplayIcons />
	<GameView {session} ms={session.state} players={session.players} clientId={VIEWER} room="" {onLeave} noCurtain bare bareInset={inset} viewAs={side}>
		{#snippet boardOver(c)}
			<ActLayer {step} {pre} at={c.at} size={c.size} rot={c.rot} {colorOf} {kindOf} />
		{/snippet}
	</GameView>

	<button class="back" on:click={onLeave} aria-label="Leave the replay" title="Leave">←</button>
	<button class="flip" class:o={side === 'orange'} on:click={flipSide} style:top={phone && !land && tallyH ? `calc(${60 + tallyH}px + env(safe-area-inset-top, 0px))` : null} aria-label="Flip the board"
		title={side === 'blue' ? 'Watching from the Titan side · tap for the Atlantean side' : 'Watching from the Atlantean side · tap for the Titan side'}>
		<img src={emblemUrl(side)} alt="" /><span>⇅</span>
	</button>

	<div class="score" aria-label="Score">
		<span class="t"><img class="em" src={emblemUrl('orange')} alt="Atlanteans" /><span class="hrt">♥</span>{step.score.life.orange}</span>
		<span class="sep"></span>
		<span class="mid"><b>Round {step.r}</b>
			<span class="pips" aria-label={turnWord}>
				{#each [1, 2, 3, 4] as t}<i class:done={step.kind === 'battle' || step.kind === 'level' || t < step.t} class:now={(step.kind === 'plan' || step.kind === 'act') && t === step.t}>{['I', 'II', 'III', 'IV'][t - 1]}</i>{/each}
				<i class="sw" class:now={step.kind === 'battle'} class:done={step.kind === 'level'} title="Minion battle">⚔</i>
			</span>
		</span>
		<span class="sep zone"></span>
		<span class="sub zone">{laneWord(step.score.lane)} · {step.score.waves} {step.score.waves === 1 ? 'wave' : 'waves'}</span>
		<span class="sep"></span>
		<span class="t">{step.score.life.blue}<span class="hrt">♥</span><img class="em" src={emblemUrl('blue')} alt="Titans" /></span>
	</div>

	{#if cue}
		{#key cue.n}
			<div class="cue {cue.kind}" style:top={phone ? `${inset.t - 4}px` : null} role="status"><b>{#if cue.kind === 'battle'}<svg class="ic" viewBox="-50 -50 100 100"><use href="#rw-swords" x="-50" y="-50" width="100" height="100" /></svg>{/if}{cue.t}</b>
				{#if cue.b}
					{@const B = cue.b}
					<div class="bt">
						{#each [B.left, B.right] as sd, k (sd.team)}
							<div class="bs {sd.team}" class:lost={B.loser === sd.team} class:won={B.loser != null && B.loser !== sd.team}>
								<span class="bn">{TEAM_WORD[sd.team]}</span>
								<span class="brow" class:rev={k === 1}>
									<span class="mins">{#each sd.roles as ro, j (j)}<svg viewBox="-115 -115 230 230" class="mn"><use href="#mn-token-{sd.team}-{ro}" /></svg>{/each}</span>
									<span class="cnt">{sd.n}</span>
								</span>
							</div>
							{#if k === 0}<span class="vs">vs</span>{/if}
						{/each}
					</div>
					<span class="res">{#if B.loser}<em class={B.loser === 'orange' ? 'tb' : 'to'}>{TEAM_WORD[B.loser === 'orange' ? 'blue' : 'orange']} win</em> · <em class={B.loser === 'orange' ? 'to' : 'tb'}>{TEAM_WORD[B.loser]}</em> remove {B.remove} minion{B.remove === 1 ? '' : 's'}{:else}Deadlock · nobody removes a minion{/if}</span>
				{:else if cue.sub}<span>{cue.sub}</span>{/if}
			</div>
		{/key}
	{/if}

	<div class="tally" bind:clientHeight={tallyH}>
		{#each [['orange', 'Atlanteans'], ['blue', 'Titans']] as [tm, label] (tm)}
			<div class="tm" style:--tc={tm === 'blue' ? '#2f7fe6' : '#ef7d22'}>
				<div class="hd"><span></span><b>{label}</b><span></span><span>Lv</span><span>K/D</span><span>Min</span><span>Gold</span></div>
				{#each teamPids[tm as 'orange' | 'blue'] as pid (pid)}
					{@const r = rows[pid]}
					<div class="r" class:on={pid === actor} class:sel={open === pid} role="button" tabindex="0" title="{P[pid].name}'s upgrades" on:click={() => toggleOpen(pid)} on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && toggleOpen(pid)}>
						<span class="fc" style="{portraitCss(P[pid].hero)}; --pc:{pcolor(pid)}"><span class="hn" class:z={!hands[pid]?.hand.length} title="Cards in hand">{hands[pid]?.hand.length ?? 0}</span></span>
						<span class="nm">{P[pid].name}</span>
						<span class="tree"><MiniTree tree={trees[pid] ?? null} h={20} /></span>
						<span class="x lv" class:chg={flash.has(`${pid}:lv`)}>{r.lv}</span>
						<span class="x" class:chg={flash.has(`${pid}:k`)}>{r.k}<span class="dd">/{r.d}</span></span>
						<span class="x" class:chg={flash.has(`${pid}:m`)}>{r.m}</span>
						<span class="x gd" class:chg={flash.has(`${pid}:g`)}>{r.g}</span>
						<span class="pk">Lv<i>{r.lv}</i> · {r.k}<span class="dd">/{r.d}</span> · <i>{r.m}</i>m · <span class="gd">{r.g}g</span></span>
					</div>
				{/each}
			</div>
		{/each}
	</div>

	{#if open && P[open]}
		{@const pid = open}
		{@const tr = trees[pid]}
		<div class="pc" style:--tc={teamHex(pid)} style:top={phone ? `${inset.t - 2}px` : null} style:max-height={phone ? `calc(100dvh - ${inset.t + 100}px)` : null}>
			<div class="pch">
				<span class="fc" style="{portraitCss(P[pid].hero)}; --pc:{pcolor(pid)}"></span>
				<span class="pcn"><b>{P[pid].name}</b><em>{heroName(pid)} · Level {tr?.lv ?? 1}</em></span>
				<button class="pcx" on:click={() => (open = null)} aria-label="Close">×</button>
			</div>
			<div class="ptabs" role="tablist">
				<button role="tab" aria-selected={ptab === 'up'} class:on={ptab === 'up'} on:click={() => (ptab = 'up')}>Upgrades</button>
				<button role="tab" aria-selected={ptab === 'cards'} class:on={ptab === 'cards'} on:click={() => (ptab = 'cards')}>Cards</button>
			</div>
			{#if ptab === 'cards'}
				{@const cs = hands[pid]}
				{#if cs}
					<div class="cds">
						<div class="cl"><b>Hand</b> · {cs.hand.length}{#if cs.back}<span class="cn">all back in hand</span>{:else if !cs.exact}<span class="cn" title="Rebuilt from the cards played and discarded: a card an effect brought back to the hand isn't in this game's record">rebuilt</span>{/if}</div>
						<div class="cg">
							{#each cs.hand as c (c)}{@const cd = cardFor(pid, c)}<button class="cc" on:click={() => read(pid, c)} title={cd?.name}>{#if cd}<Card heroId={P[pid].hero} card={cd} />{/if}</button>{/each}
							{#if !cs.hand.length}<p class="none">No cards in hand</p>{/if}
						</div>
						<div class="cl"><b>Played</b> · round {step.r}</div>
						<div class="cg">
							{#each [0, 1, 2, 3] as k}
								{@const c = cs.turns[k] ?? (!cs.back && k === step.t - 1 ? cs.now : null)}
								{@const cd = cardFor(pid, c)}
								<button class="cc slot" class:now={!cs.back && k === step.t - 1} disabled={!cd} on:click={() => read(pid, c)} title={cd?.name ?? `Turn ${TURN[k]}`}>{#if cd}<Card heroId={P[pid].hero} card={cd} />{/if}<i class="tn">{TURN[k]}</i></button>
							{/each}
						</div>
						<div class="cl"><b>Discard</b> · {cs.disc.length}</div>
						<div class="cg">
							{#each cs.disc as dc, i (i)}{@const cd = cardFor(pid, dc.card)}<button class="cc" on:click={() => read(pid, dc.card)} title={cd?.name}>{#if cd}<Card heroId={P[pid].hero} card={cd} />{/if}{#if WHY[dc.why]}<i class="dw">{WHY[dc.why]}</i>{/if}</button>{/each}
							{#if !cs.disc.length}<p class="none">Empty</p>{/if}
						</div>
					</div>
				{/if}
			{:else}
			<div class="pcb"><StatBubbles cs={csOf(pid)} size={phone ? 24 : 28} /></div>
			<div class="ups">
				{#each openPicks as pk, i (i)}
					<button class="up" on:click={() => read(pid, pk.card)} title="Read {pk.name}">
						<i class="tier {pk.colour}">{pk.tier === 2 ? 'II' : 'III'}</i>
						<span class="un">{pk.name} <em class="path {pk.path}">{pk.path === 'alt' ? 'Alt' : 'Main'}</em></span>
						{#if pk.stat}<span class="us">+1 {pk.stat}</span>{/if}
					</button>
				{/each}
				{#if tr?.ult}<div class="up ultr"><i class="tier ULT">★</i><span class="un">Ultimate</span></div>{/if}
				{#if !openPicks.length && !tr?.ult}<p class="none">No upgrades yet</p>{/if}
			</div>
			{/if}
		</div>
	{/if}

	{#if order.length}
		<div class="order" bind:clientWidth={orderW} aria-label="This turn's cards in order of play">
			<div class="oh">{turnWord} · order of play</div>
			{#each order as c, k (c.pid + ':' + k)}
				{@const cd = cardFor(c.pid, c.card)}
				<button class="oc" class:done={nowPos >= 0 && k < nowPos} class:now={k === nowPos} style:--tc={teamHex(c.pid)} on:click={() => (k === nowPos ? read(c.pid, c.card) : seek(at + (k - Math.max(0, nowPos)) + (nowPos < 0 ? 1 : 0)))} aria-label="{P[c.pid]?.name}, {c.name}">
					<span class="cimg">{#if cd}<Card heroId={P[c.pid].hero} card={cd} />{/if}</span>
					<span class="on2"><b>{c.name || 'No card'}</b><span><i class="pd" style:background={pcolor(c.pid)}></i>{P[c.pid]?.name} · {heroName(c.pid)}</span></span>
				</button>
			{/each}
		</div>
	{/if}

	<div class="line" style:--ow={land && order.length ? `${orderW + 8}px` : land ? '0px' : null}>
		{#if nowCard && actor}
			<button class="thumb" on:click={() => read(actor ?? '', step.card?.card ?? null)} aria-label="Read {step.card?.name}"><Card heroId={P[actor].hero} card={nowCard} /></button>
		{/if}
		<div class="txt">
			{#if actor}
				<div class="who" style:--tc={teamHex(actor)}><span class="dot" style:background={pcolor(actor)}></span>{P[actor].name} <span class="hero">· {heroName(actor)}</span> — <span class="card">{step.card?.name ?? ''}</span></div>
			{:else}
				<div class="who"><span class="card">Round {step.r} · {turnWord}</span></div>
			{/if}
			<div class="what {what.kind}">{#if what.icon === 'skull'}<span class="ic tok"><StatToken kind="death" size={18} /></span>{:else if what.wave}<span class="ic tok"><WaveHex team={what.wave} size={17} /></span>{:else if what.icon}<svg class="ic" viewBox="-50 -50 100 100"><use href="#rw-{what.icon}" x="-50" y="-50" width="100" height="100" /></svg>{/if}{what.text}</div>
			{#if what.why}<div class="why">{what.why}</div>{/if}
		</div>
	</div>

	<div class="bar" role="group" aria-label="Replay" title={ICON_CREDIT}>
		<button class="skip" on:click={() => turnJump(-1)} aria-label="Back a turn" title="Back a turn (↑)">⏮</button>
		<button class="stp" on:click={() => stepBy(-1)} aria-label="Back a card" title="Back a card (←)">‹</button>
		<button class="play" on:click={toggle} aria-label={playing ? 'Pause' : 'Play'} title={playing ? 'Pause (space)' : 'Play (space)'}>{playing ? '❚❚' : '▶'}</button>
		<button class="stp" on:click={() => stepBy(1)} aria-label="Next card" title="Next card (→)">›</button>
		<button class="skip" on:click={() => turnJump(1)} aria-label="Next turn" title="Next turn (↓)">⏭</button>
		<!-- svelte-ignore a11y-click-events-have-key-events -->
		<div class="track" bind:this={bar} on:pointerdown={trackDown} role="slider" tabindex="-1" aria-valuemin={1} aria-valuemax={N} aria-valuenow={at + 1} aria-label="Timeline">
			<i class="rail"></i><i class="fill" style:width="{pct(at)}%"></i>
			{#each roundAt as i}<i class="rd" style:left="{pct(i)}%"></i><em class="rl" style:left="{pct(i)}%">R{steps[i].r}</em>{/each}
			{#each h.kills as k}<span class="k" style:left="{pct(k.step)}%" title="A hero fell"><StatToken kind="death" size={16} /></span>{/each}
			{#each h.pushes as pu}<span class="ps" style:left="{pct(pu.step)}%" title="The {pu.winner === 'orange' ? 'Atlanteans' : 'Titans'} won a wave"><WaveHex team={pu.winner} size={15} /></span>{/each}
			<i class="knob" style:left="{pct(at)}%"></i>
		</div>
		{#if at === steps.length - 1}<button class="sumb" on:click={() => { pause(); sumOpen = true; }} title="The game's summary">Summary</button>{/if}
		<div class="speed" role="group" aria-label="Speed">
			<button on:click={() => nudgeSpeed(-1)} disabled={speed <= SPEEDS[0]} aria-label="Slower" title="Slower (-)">−</button>
			<span class="sv">{speed}×</span>
			<button on:click={() => nudgeSpeed(1)} disabled={speed >= SPEEDS[SPEEDS.length - 1]} aria-label="Faster" title="Faster (+)">+</button>
		</div>
	</div>

	{#if sumOpen}
		<Summary {land} winner={(w.winner as 'orange' | 'blue' | null) ?? null} reason={w.reason} rounds={endS.r} players={sumPlayers} {mvp} moments={sumMoments} {phone}
			onClose={() => (sumOpen = false)} onJump={(n) => { sumOpen = false; seek(n); }} onAgain={() => { sumOpen = false; show(0, null); play(); }} />
	{/if}

	{#if big}
		<!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions -->
		<div class="big" on:click={() => (big = null)}><div class="bigcard"><Card heroId={big.hero} card={big.card} /></div></div>
	{/if}
</div>

<style>
	.rpw { position: fixed; inset: 0; color: #eef2f8; --glass: rgba(12, 18, 32, 0.86); --line: rgba(216, 179, 106, 0.32); --brass: #d8b36a; --brass2: #f4dfa8; --dim: #9fb0c8; --red: #ff6b5c; }
	.rpw :global(.card) { padding: 0; border: 0; background: none; }
	.back { position: fixed; z-index: 55; top: calc(12px + env(safe-area-inset-top, 0px)); left: calc(12px + env(safe-area-inset-left, 0px)); width: 36px; height: 36px; border-radius: 50%; border: 1px solid var(--line); background: var(--glass); color: var(--brass2); font: inherit; font-size: 18px; cursor: pointer; display: grid; place-items: center; }
	.score { position: fixed; z-index: 55; top: calc(12px + env(safe-area-inset-top, 0px)); left: 50%; transform: translateX(-50%); display: flex; align-items: center; gap: 12px;
		background: var(--glass); border: 1px solid var(--line); border-radius: 999px; padding: 6px 16px; white-space: nowrap; font-size: 15px; }
	.score .t { display: inline-flex; align-items: center; gap: 6px; }
	.score .t .em { width: 20px; height: 20px; display: block; }
	.score .hrt { font-size: 13px; }
	.score .mid { color: var(--brass2); display: inline-flex; align-items: center; gap: 10px; }
	.score .mid b { font-weight: 400; }
	.pips { display: inline-flex; gap: 3px; }
	.pips i { font-style: normal; min-width: 24px; height: 20px; padding: 0 4px; border-radius: 5px; display: grid; place-items: center; font-size: 11px; color: var(--dim);
		border: 1px solid rgba(255, 255, 255, 0.1); background: rgba(255, 255, 255, 0.03); }
	.pips i.done { color: rgba(244, 223, 168, 0.55); border-color: rgba(216, 179, 106, 0.3); }
	.pips i.now { color: #1b1408; background: var(--brass2); border-color: var(--brass2); box-shadow: 0 0 10px rgba(244, 223, 168, 0.45); }
	.pips i.sw { font-size: 11px; }
	.pips i.sw.now { background: #ff8a7a; border-color: #ff8a7a; color: #2a0a06; box-shadow: 0 0 10px rgba(255, 107, 92, 0.45); }
	.cue { position: fixed; z-index: 56; top: calc(58px + env(safe-area-inset-top, 0px)); left: 50%; transform: translateX(-50%); display: flex; flex-direction: column; align-items: center; gap: 1px;
		padding: 6px 18px; border-radius: 12px; background: var(--glass); border: 1px solid var(--brass); box-shadow: 0 6px 20px rgba(0, 0, 0, 0.5); white-space: nowrap; pointer-events: none;
		animation: cuein 0.3s ease-out both; }
	.cue b { font-weight: 400; font-size: 17px; color: var(--brass2); letter-spacing: 0.03em; }
	.cue span { font-size: 12px; color: var(--dim); }
	.cue.battle { border-color: #ff8a7a; padding: 8px 16px 8px; gap: 5px; } .cue.battle b { color: #ffb4a8; }
	.bt { display: flex; align-items: center; gap: 10px; }
	.bs { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 4px 10px 5px; border-radius: 10px; border: 1px solid; }
	.brow { display: flex; align-items: center; gap: 6px; } .brow.rev { flex-direction: row-reverse; }
	.bs.orange { border-color: #ef7d22; background: linear-gradient(180deg, rgba(239, 125, 34, 0.42), rgba(239, 125, 34, 0.22)); }
	.bs.blue { border-color: #2f7fe6; background: linear-gradient(180deg, rgba(47, 127, 230, 0.45), rgba(47, 127, 230, 0.24)); }
	.bs.won { box-shadow: 0 0 0 2px rgba(244, 223, 168, 0.5), 0 0 14px rgba(244, 223, 168, 0.25); }
	.bs.lost { filter: saturate(0.6) brightness(0.85); }
	.bn { font-size: 13px; letter-spacing: 0.05em; text-transform: uppercase; }
	.bs.orange .bn { color: #ffd2ad; } .bs.blue .bn { color: #cfe2ff; } .to { color: #ffab66; } .tb { color: #8fbfff; }
	.res em { font-style: normal; }
	.mins { display: flex; gap: 1px; }
	.mn { display: block; width: 28px; height: 28px; filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.6)); }
	.cnt { font-size: 22px; min-width: 16px; text-align: center; color: #fff; text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7); }
	.vs { font-size: 12px; color: var(--dim); text-transform: uppercase; }
	.res { font-size: 13px; color: #e6ebf2; }
	.cue.round b { font-size: 19px; }
	@keyframes cuein { from { opacity: 0; transform: translate(-50%, -6px); } }
	.score .sep { width: 1px; height: 16px; background: var(--line); }
	.score .sub { color: var(--dim); }

	.tally { position: fixed; z-index: 54; left: calc(12px + env(safe-area-inset-left, 0px)); top: calc(60px + env(safe-area-inset-top, 0px)); width: 272px; display: grid; gap: 8px; }
	.tm { background: var(--glass); border: 1px solid var(--line); border-left: 3px solid var(--tc); border-radius: 12px; padding: 6px 8px 4px; }
	.hd, .r { display: grid; grid-template-columns: 26px minmax(0, 1fr) 20px 22px 36px 28px 32px; gap: 4px; align-items: center; }
	.r { cursor: pointer; }
	.r:hover { background: rgba(255, 255, 255, 0.05); border-radius: 6px; }
	.r.sel { background: rgba(244, 223, 168, 0.16); border-radius: 6px; box-shadow: inset 0 0 0 1px rgba(216, 179, 106, 0.5); }
	.tree { display: inline-flex; justify-self: center; }
	.pc { position: fixed; z-index: 55; left: calc(290px + env(safe-area-inset-left, 0px)); top: calc(60px + env(safe-area-inset-top, 0px)); width: 300px; padding: 8px 10px 10px;
		background: var(--glass); border: 1px solid var(--line); border-left: 3px solid var(--tc); border-radius: 12px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5); display: grid; gap: 8px; }
	.pch { display: grid; grid-template-columns: 30px minmax(0, 1fr) auto; gap: 8px; align-items: center; }
	.pch .fc { width: 30px; height: 30px; }
	.pcn { min-width: 0; display: grid; line-height: 1.15; }
	.pcn b { font-weight: 400; font-size: 16px; } .pcn em { font-style: normal; font-size: 12px; color: var(--dim); }
	.pcx { font: inherit; border: 0; background: none; color: var(--dim); font-size: 20px; width: 28px; height: 28px; cursor: pointer; border-radius: 50%; }
	.pcx:hover { background: rgba(255, 255, 255, 0.08); color: #fff; }
	.pcb { display: flex; justify-content: center; }
	.ups { display: grid; gap: 3px; }
	.up { font: inherit; color: inherit; text-align: left; display: grid; grid-template-columns: 26px minmax(0, 1fr) auto; gap: 6px; align-items: center; padding: 3px 6px 3px 3px;
		border: 0; border-radius: 6px; background: rgba(255, 255, 255, 0.04); cursor: pointer; font-size: 13px; }
	.up:hover { background: rgba(255, 255, 255, 0.09); }
	.ultr { cursor: default; grid-template-columns: 26px minmax(0, 1fr); }
	.tier { font-style: normal; height: 18px; border-radius: 4px; display: grid; place-items: center; font-size: 10px; color: #fff; text-shadow: 0 1px 1px rgba(0, 0, 0, 0.6); }
	.tier.RED { background: #c8402f; } .tier.BLUE { background: #2f6bc8; } .tier.GREEN { background: #2f9a50; } .tier.ULT { background: #7a3fb0; }
	.un { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.us { font-size: 11px; color: var(--brass2); white-space: nowrap; }
	.path { font-style: normal; font-size: 10px; padding: 0 5px; border-radius: 999px; margin-left: 4px; vertical-align: 1px; border: 1px solid rgba(255, 255, 255, 0.25); color: var(--dim); }
	.path.alt { border-color: rgba(197, 140, 255, 0.6); color: #d9b8ff; }
	.none { margin: 0; font-size: 12px; color: var(--dim); text-align: center; }
	.hd { font-size: 11px; color: var(--dim); padding: 0 2px 3px; }
	.hd b { font-weight: 400; color: var(--tc); letter-spacing: 0.06em; text-transform: uppercase; }
	.hd span:nth-child(n + 3), .r .x { text-align: right; }
	.r { font-size: 13px; padding: 3px 2px; border-top: 1px solid rgba(255, 255, 255, 0.06); font-variant-numeric: tabular-nums; }
	.r.on { background: rgba(244, 223, 168, 0.1); border-radius: 6px; }
	.fc { width: 26px; height: 26px; border-radius: 50%; background-color: #223; box-shadow: 0 0 0 2px var(--pc), 0 0 0 3.5px var(--tc); }
	.nm { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.dd { color: var(--red); } .gd { color: #f2c64d; } .lv { color: var(--brass2); }
	.x { display: inline-block; }
	.chg { animation: chg 1s ease-out; }
	@keyframes chg { from { transform: scale(1.5); opacity: 0.4; } }
	.pk { display: none; color: var(--dim); white-space: nowrap; }
	/* cards in hand: a small count on the face */
	.r .fc { position: relative; }
	.hn { position: absolute; right: -6px; bottom: -5px; min-width: 14px; height: 15px; padding: 0 2px; border-radius: 3px; background: #f1e6c8; color: #1a2233; font-size: 10px; line-height: 15px;
		text-align: center; box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.6), 1px 1px 0 1px rgba(241, 230, 200, 0.35); font-variant-numeric: tabular-nums; }
	.hn.z { background: #ff6b5c; color: #fff; }
	.ptabs { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; background: rgba(255, 255, 255, 0.04); border-radius: 8px; padding: 3px; }
	.ptabs button { font: inherit; font-size: 13px; color: var(--dim); background: none; border: 0; border-radius: 6px; padding: 4px; cursor: pointer; }
	.ptabs button.on { background: rgba(244, 223, 168, 0.16); color: var(--brass2); box-shadow: inset 0 0 0 1px rgba(216, 179, 106, 0.45); }
	.cds { display: grid; gap: 5px; }
	.cl { font-size: 12px; color: var(--dim); display: flex; gap: 6px; align-items: baseline; }
	.cl b { font-weight: 400; color: #eef2f8; }
	.cn { margin-left: auto; font-size: 11px; color: var(--dim); border: 1px dashed rgba(255, 255, 255, 0.22); border-radius: 999px; padding: 0 6px; }
	.cg { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 5px; min-height: 20px; }
	.cg .none { grid-column: 1 / -1; text-align: left; }
	.cc { position: relative; font: inherit; padding: 0; border: 0; background: none; cursor: pointer; display: block; width: 100%; aspect-ratio: 1192 / 1664; border-radius: 4px; }
	.cc:hover { filter: brightness(1.12); }
	.cc.slot { border: 1px dashed rgba(255, 255, 255, 0.2); }
	.cc.slot:has(:global(.cardface)) { border: 0; }
	.cc.slot:disabled { cursor: default; }
	.cc.now { box-shadow: 0 0 0 2px var(--brass); }
	.tn, .dw { position: absolute; left: 50%; transform: translateX(-50%); font-style: normal; font-size: 10px; line-height: 14px; padding: 0 5px; border-radius: 999px; white-space: nowrap; }
	.tn { top: 50%; margin-top: -7px; color: var(--dim); }
	.cc.slot:has(:global(.cardface)) .tn { top: auto; bottom: -6px; margin: 0; background: #1a2233; color: var(--brass2); border: 1px solid var(--line); }
	.dw { bottom: -6px; background: #4a1f1c; color: #ffd0c8; border: 1px solid rgba(255, 107, 92, 0.55); }
	.why { font-size: 12px; color: #ffb4a8; margin-top: 1px; }
	.pk i { font-style: normal; color: #eef2f8; }

	.order { position: fixed; z-index: 54; right: calc(12px + env(safe-area-inset-right, 0px)); top: 60px; bottom: 140px; width: 206px; display: flex; flex-direction: column; justify-content: center; gap: 6px; }
	.oh { font-size: 11px; color: var(--dim); letter-spacing: 0.06em; text-transform: uppercase; padding-left: 4px; }
	.oc { font: inherit; color: inherit; text-align: left; cursor: pointer; display: grid; grid-template-columns: 34px minmax(0, 1fr); align-items: center; gap: 8px; padding: 4px 8px 4px 4px;
		background: var(--glass); border: 1px solid var(--line); border-left: 3px solid var(--tc); border-radius: 10px; transition: opacity 0.3s; }
	.cimg { display: block; width: 100%; }
	.on2 { min-width: 0; display: grid; font-size: 13px; line-height: 1.2; }
	.on2 b { font-weight: 400; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.on2 > span { color: var(--dim); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.pd { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 5px; }
	.oc.done { opacity: 0.45; }
	.oc.done .on2 b::after { content: ' ✓'; color: #8be0a4; }
	.oc.now { grid-template-columns: minmax(0, 1fr); justify-items: center; padding: 8px; border: 1px solid var(--brass); background: rgba(26, 34, 51, 0.95); box-shadow: 0 0 0 2px rgba(216, 179, 106, 0.4), 0 6px 24px rgba(0, 0, 0, 0.6); }
	.oc.now .cimg { width: 136px; }
	.oc.now .on2 { text-align: center; font-size: 15px; }
	.oc.now .on2 b { color: var(--brass2); }

	.line { position: fixed; z-index: 54; left: calc(12px + env(safe-area-inset-left, 0px)); bottom: calc(66px + env(safe-area-inset-bottom, 0px)); max-width: min(460px, calc(100vw - 24px)); display: flex; align-items: center; gap: 12px;
		background: var(--glass); border: 1px solid var(--line); border-radius: 14px; padding: 8px 16px 8px 8px; }
	.thumb { flex: none; width: 46px; padding: 0; border: 0; background: none; cursor: zoom-in; border-radius: 4px; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.5); }
	.txt { min-width: 0; display: grid; gap: 2px; }
	.who { font-size: 17px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.who .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: 1px; box-shadow: 0 0 0 2px var(--tc); }
	.who .hero { color: var(--dim); } .who .card { color: var(--brass2); }
	.what { font-size: 14px; color: var(--dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.what.kill { color: var(--red); } .what.push { color: var(--brass2); } .what.block { color: #8be0a4; }

	.bar { position: fixed; z-index: 55; left: calc(12px + env(safe-area-inset-left, 0px)); right: calc(12px + env(safe-area-inset-right, 0px)); bottom: calc(12px + env(safe-area-inset-bottom, 0px)); height: 44px; display: flex; align-items: center; gap: 10px;
		background: var(--glass); border: 1px solid var(--line); border-radius: 12px; padding: 0 10px; }
	.bar button { font: inherit; border: 0; background: none; color: var(--brass2); width: 30px; height: 30px; display: grid; place-items: center; border-radius: 6px; font-size: 15px; cursor: pointer; flex: none; }
	@media (hover: hover) { .bar button:hover { background: rgba(255, 255, 255, 0.06); } }
	.bar .play { background: var(--brass); color: #1b1408; border-radius: 50%; }
	@media (hover: hover) { .bar .play:hover { background: var(--brass2); } }
	.bar .stp { font-size: 22px; line-height: 1; }
	.bar .sumb { width: auto; padding: 0 10px; font-size: 13px; border: 1px solid rgba(216, 179, 106, 0.55); border-radius: 999px; background: rgba(216, 179, 106, 0.14); }
	.speed { display: flex; align-items: center; gap: 2px; flex: none; }
	.speed button { width: 26px; height: 26px; font-size: 17px; border: 1px solid rgba(216, 179, 106, 0.3); border-radius: 50%; }
	.speed button:disabled { opacity: 0.35; cursor: default; }
	.sv { min-width: 34px; text-align: center; font-size: 13px; color: var(--brass2); font-variant-numeric: tabular-nums; }
	.ic.tok { display: inline-grid; vertical-align: -0.25em; }
	.ic.tok :global(.stk), .ic.tok :global(.wh) { width: 100%; height: 100%; }
	.ic { display: inline-block; width: 1.3em; height: 1.3em; vertical-align: -0.3em; margin-right: 6px; overflow: visible; }
	.track { position: relative; flex: 1; min-width: 0; height: 30px; cursor: pointer; }
	.track i, .track em { position: absolute; font-style: normal; pointer-events: none; }
	.rail { left: 0; right: 0; top: 14px; height: 3px; border-radius: 2px; background: #2a3650; }
	.fill { left: 0; top: 14px; height: 3px; border-radius: 2px; background: var(--brass); }
	.rd { top: 9px; width: 1px; height: 12px; background: #4a5878; }
	.rl { top: -3px; font-size: 10px; color: var(--dim); transform: translateX(3px); }
	.track .k { position: absolute; top: 7px; width: 16px; height: 16px; transform: translateX(-50%); pointer-events: none; display: grid; }
	.track .k :global(.stk) { width: 100%; height: 100%; }
	.track .ps { position: absolute; top: 8px; transform: translateX(-50%); pointer-events: none; z-index: 1; }
	.knob { top: 8px; width: 15px; height: 15px; border-radius: 50%; background: var(--brass2); border: 2px solid #0c1220; transform: translateX(-50%); box-shadow: 0 0 0 3px rgba(216, 179, 106, 0.35); }

	.big { position: fixed; z-index: 60; inset: 0; background: rgba(5, 8, 15, 0.8); display: grid; place-items: center; cursor: zoom-out; }
	.bigcard { width: min(400px, 82vw, calc(78vh * 1192 / 1664)); }

	/* phones: the tally on top (two teams side by side), the turn's cards as a row above the line */
	/* centred on the screen when there's room beside ← Back, else just right of it (the strip is ~320 px wide) */
	.phone .score { left: max(calc(50px + env(safe-area-inset-left, 0px)), calc(50% - 160px)); right: auto; transform: none; top: calc(10px + env(safe-area-inset-top, 0px)); gap: 8px; padding: 5px 10px; font-size: 13px; }
	@media (max-width: 389px) { .phone .score { gap: 5px; padding: 5px 7px; font-size: 12px; } }
	.phone .score .zone { display: none; }
	.phone .pips i { min-width: 0; width: 20px; padding: 0; height: 18px; font-size: 9px; }
	.phone .score .mid { gap: 6px; }
	.phone .cue { max-width: calc(100vw - 20px); padding: 5px 12px; } .phone .cue b { font-size: 15px; } .phone .cue span { white-space: normal; text-align: center; }
	.flip { position: fixed; z-index: 55; top: calc(12px + env(safe-area-inset-top, 0px)); left: calc(56px + env(safe-area-inset-left, 0px)); height: 36px; padding: 0 10px 0 6px; border-radius: 18px; border: 1px solid var(--line); background: var(--glass); color: var(--brass2); font: inherit; font-size: 15px; cursor: pointer; display: flex; align-items: center; gap: 4px; }
	.flip img { width: 24px; height: 24px; display: block; }
	.flip.o { border-color: rgba(239, 125, 34, 0.6); }
	.flip.o span { color: #ff9a45; }
	.flip:not(.o) span { color: #5ea6ff; }
	.phone .flip { left: auto; right: calc(10px + env(safe-area-inset-right, 0px)); height: 32px; }
	.land .flip { top: 6px; left: 46px; right: auto; height: 30px; }
	.phone .back { top: calc(10px + env(safe-area-inset-top, 0px)); left: calc(10px + env(safe-area-inset-left, 0px)); width: 32px; height: 32px; }
	.phone .tally { left: 8px; right: 8px; top: calc(52px + env(safe-area-inset-top, 0px)); width: auto; grid-template-columns: 1fr 1fr; gap: 6px; }
	.phone .tm { padding: 4px 5px 3px; border-radius: 10px; }
	.phone .hd { display: none; }
	.phone .r { grid-template-columns: 22px minmax(0, 1fr) auto; gap: 5px; font-size: 11px; padding: 2px 1px; }
	.phone .r .tree { display: none; }
	.phone .pc { left: 8px; right: 8px; width: auto; top: auto; max-height: 50vh; overflow-y: auto; }
	.phone .fc { width: 22px; height: 22px; }
	.phone .r .x { display: none; }
	.phone .pk { display: inline; }
	.phone .order { top: auto; bottom: calc(178px + env(safe-area-inset-bottom, 0px)); left: 10px; right: 10px; width: auto; flex-direction: row; align-items: flex-end; justify-content: center; gap: 5px; }
	.phone .oh, .phone .on2 { display: none; }
	.phone .oc, .phone .oc.now { grid-template-columns: 1fr; padding: 3px; border-left-width: 1px; border-bottom: 3px solid var(--tc); }
	.phone .oc { width: 44px; } .phone .oc.now { width: 80px; }
	.phone .oc.now .cimg { width: 100%; }
	.phone .line { left: 10px; right: 10px; bottom: calc(104px + env(safe-area-inset-bottom, 0px)); max-width: none; }
	.phone .thumb { display: none; }
	.phone .who { font-size: 15px; } .phone .what { font-size: 13px; white-space: normal; }
	.phone .bar { left: 10px; right: 10px; bottom: calc(12px + env(safe-area-inset-bottom, 0px)); }
	.phone .skip { display: none !important; }
	/* portrait phones: two rows — the timeline across the whole bar, the buttons under it (the old single row
	   squeezed round labels, skulls and the knob into each other) */
	.phone .bar { height: auto; flex-wrap: wrap; gap: 2px 8px; padding: 6px 12px 6px; }
	.phone .track { order: -1; flex: 0 0 100%; height: 34px; margin: 0 4px; }
	.phone .rail, .phone .fill { top: 18px; }
	.phone .rd { top: 14px; height: 11px; }
	.phone .rl { top: 24px; font-size: 9px; transform: translateX(-50%); }
	.phone .track .k { top: 0; width: 15px; height: 15px; }
	.phone .track .ps { top: 11px; }
	.phone .knob { top: 12px; width: 14px; height: 14px; }
	.phone .bar button { width: 34px; height: 34px; }
	.phone .bar .play { width: 36px; height: 36px; }
	.phone .bar .sumb { width: auto; height: 28px; }
	.phone .speed { margin-left: auto; } .phone .speed button { width: 28px; height: 28px; } .phone .sv { min-width: 30px; }
	.phone .bt { gap: 5px; } .phone .bs { padding: 3px 5px; gap: 3px; } .phone .bn { font-size: 10px; } .phone .mn { width: 20px; height: 20px; } .phone .cnt { font-size: 16px; } .phone .cue.battle { padding: 6px 8px; }
	/* a phone on its side */
	.land .back { top: 6px; left: 8px; width: 30px; height: 30px; font-size: 16px; }
	.land .score { top: 6px; gap: 8px; padding: 3px 12px; font-size: 13px; }
	.land .score .zone { display: none; }
	.land .pips i { min-width: 0; width: 20px; padding: 0; height: 17px; font-size: 9px; }
	.land .tally { top: 42px; left: 8px; width: 184px; gap: 4px; }
	.land .tm { padding: 3px 5px 2px; border-radius: 9px; }
	.land .hd { display: none; }
	.land .r { grid-template-columns: 20px minmax(0, 1fr) auto; gap: 4px; font-size: 11px; padding: 1px; }
	.land .fc { width: 20px; height: 20px; }
	.land .r .x, .land .r .tree { display: none; }
	.land .pk { display: inline; }
	.land .order { top: auto; bottom: 52px; right: 8px; width: auto; flex-direction: row; align-items: flex-end; gap: 4px; }
	.land .oh, .land .on2 { display: none; }
	.land .oc, .land .oc.now { grid-template-columns: 1fr; padding: 2px; border-left-width: 1px; border-bottom: 3px solid var(--tc); }
	.land .oc { width: 30px; } .land .oc.now { width: 50px; }
	.land .oc .cimg, .land .oc.now .cimg { width: 100%; }
	.land .line { left: 196px; right: calc(8px + var(--ow, 230px)); bottom: 52px; max-width: none; padding: 4px 10px 4px 4px; gap: 8px; }
	.land .thumb { width: 26px; }
	.land .who { font-size: 13px; } .land .what { font-size: 12px; }
	.land .bar { left: 8px; right: 8px; bottom: 6px; height: 40px; gap: 4px; }
	.land .pc { left: 196px; top: 42px; width: 280px; max-height: calc(100dvh - 150px); }
	.land .cue { top: 42px; }
	@media (prefers-reduced-motion: reduce) { .chg, .cue { animation: none; } .oc { transition: none; } }
</style>

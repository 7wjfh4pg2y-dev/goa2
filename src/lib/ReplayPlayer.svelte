<script lang="ts">
	// WATCH A REPLAY on the game's own screen (2026-12, the user's pick A): GameView, as a watcher, fed one rebuilt state
	// per step (replayWatch.ts) through a pretend session (replaySession.ts), plus a playback bar in the HUD's look.
	// Playing forward one step at a time lets the game play its own moments (the turn splash, the card reveal, a defeat,
	// the minion battle, a push, the victory); a jump (timeline, ↑ ↓) is quiet.
	import { onDestroy, onMount } from 'svelte';
	import GameView from '$lib/GameView.svelte';
	import { stateAt, playersOf, VIEWER, type Watch } from '$lib/replayWatch';
	import { replaySession } from '$lib/replaySession';
	import { stepLabel, type Step } from '$lib/replay';

	export let w: Watch;
	export let onLeave: () => void = () => {};
	/** the step to open on */
	export let start = 0;

	const steps = w.rp.steps;
	let at = Math.max(0, Math.min(steps.length - 1, start));
	const session = replaySession(stateAt(w, at, null, Date.now()), playersOf(w));
	// each turn's reveal moment, kept while the turn lasts (a new one = the game's reveal curtain opens, and closes
	// itself after a few seconds — the game leaves it up until a click)
	let revealKey = '', revealT = 0, revealed = false;
	let curtainT: ReturnType<typeof setTimeout> | null = null;
	function show(n: number, prev: number | null) {
		at = Math.max(0, Math.min(steps.length - 1, n));
		const s = steps[at], key = `${s.r}-${s.t}`, now = Date.now();
		revealed = false;
		if (s.kind === 'plan') revealKey = '';
		else if (key !== revealKey) { revealKey = key; revealT = now - 50; revealed = s.kind === 'act'; }
		session.set(stateAt(w, at, prev, now, revealT));
		if (revealed) {
			if (curtainT) clearTimeout(curtainT);
			curtainT = setTimeout(() => window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })), 3000 / speed);
		}
	}

	// ── playback: each step waits long enough for the moment the game plays on it ──
	let playing = false;
	let speed = 1;
	let timer: ReturnType<typeof setTimeout> | null = null;
	function holdFor(s: Step, prev: Step | null): number {
		let ms = s.kind === 'plan' ? 2600 : s.kind === 'battle' ? 5200 : s.kind === 'level' ? 2200 : 1900;
		if (s.kind === 'plan' && prev && prev.r !== s.r) ms += 800; // a new round's splash runs longer
		if (revealed) ms += 3200; // the card reveal
		if (s.fell.length) ms += 3200; // the defeat splash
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
			session.set(stateAt(w, at, null, Date.now(), revealT, { by: fight.by, v: fight.v }));
			fightT = setTimeout(() => { fightT = null; show(prev + 1, prev); schedule(); }, 2200 / speed);
			return;
		}
		show(at + 1, prev);
		if (at === steps.length - 1 && w.winner) holdWin();
		schedule();
	}
	// the last step first plays its own moment (the deciding defeat or push), then the game's victory screen
	let winT: ReturnType<typeof setTimeout> | null = null;
	function holdWin() {
		const full = stateAt(w, at, at - 1, Date.now(), revealT);
		session.set({ ...full, wonBy: null });
		if (winT) clearTimeout(winT);
		winT = setTimeout(() => { winT = null; session.set({ ...full, lastDefeat: null, pushNews: null, battleNews: null }); }, 3800 / speed);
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
	}
	onMount(() => { show(at, null); play(); });
	onDestroy(() => { pause(); if (curtainT) clearTimeout(curtainT); if (winT) clearTimeout(winT); });

	// ── the timeline: one block per round, a notch per turn, a mark where a hero fell or a wave was pushed ──
	$: step = steps[at];
	const marks = steps.map((s, i) => ({ i, fell: s.fell.length > 0, push: i > 0 && (s.score.lane !== steps[i - 1].score.lane || s.score.waves < steps[i - 1].score.waves), round: i === 0 || steps[i - 1].r !== s.r, turn: i > 0 && steps[i - 1].t !== s.t && steps[i - 1].r === s.r }));
	const pct = (i: number) => (steps.length > 1 ? (i / (steps.length - 1)) * 100 : 0);
	let bar: HTMLDivElement;
	function trackClick(e: MouseEvent) {
		const r = bar.getBoundingClientRect();
		seek(Math.round(((e.clientX - r.left) / r.width) * (steps.length - 1)));
	}
	$: label = stepLabel(step);
	$: actor = step.card ? `${w.rp.st.players[step.card.pid]?.name ?? ''} · ${step.card.name}` : step.kind === 'battle' ? 'Minion battle' : step.kind === 'level' ? 'Level up' : 'Planning';
</script>

<svelte:window on:keydown={onKey} />

<div class="rpw">
	<GameView {session} ms={session.state} players={session.players} clientId={VIEWER} room="" {onLeave} />

	<div class="rbar tide" role="group" aria-label="Replay">
		<div class="btns">
			<button class="ib" title="Back a turn (↑)" on:click={() => turnJump(-1)} aria-label="Back a turn">⏮</button>
			<button class="ib" title="Back a step (←)" on:click={() => stepBy(-1)} aria-label="Back a step">‹</button>
			<button class="pp" class:on={playing} title={playing ? 'Pause (space)' : 'Play (space)'} on:click={toggle} aria-label={playing ? 'Pause' : 'Play'}>{playing ? '❚❚' : '▶'}</button>
			<button class="ib" title="Next step (→)" on:click={() => stepBy(1)} aria-label="Next step">›</button>
			<button class="ib" title="Next turn (↓)" on:click={() => turnJump(1)} aria-label="Next turn">⏭</button>
		</div>
		<div class="mid">
			<div class="lbl"><b>{label}</b><span>{actor}</span></div>
			<!-- svelte-ignore a11y-click-events-have-key-events -->
			<div class="track" bind:this={bar} on:click={trackClick} role="slider" tabindex="-1" aria-valuemin={1} aria-valuemax={steps.length} aria-valuenow={at + 1} aria-label="Timeline">
				<div class="fill" style:transform="scaleX({pct(at) / 100})"></div>
				{#each marks as m}
					{#if m.round}<i class="rd" style:left="{pct(m.i)}%"><em>R{steps[m.i].r}</em></i>{:else if m.turn}<i class="tn" style:left="{pct(m.i)}%"></i>{/if}
					{#if m.fell}<i class="ev k" style:left="{pct(m.i)}%" title="A hero fell"></i>{/if}
					{#if m.push}<i class="ev p" style:left="{pct(m.i)}%" title="A wave was pushed"></i>{/if}
				{/each}
				<i class="knob" style:left="{pct(at)}%"></i>
			</div>
		</div>
		<div class="spd" role="group" aria-label="Speed">
			{#each [1, 2, 4] as v}<button class:on={speed === v} on:click={() => setSpeed(v)}>{v}×</button>{/each}
		</div>
	</div>
</div>

<style>
	.rpw { position: fixed; inset: 0; }
	.rbar {
		position: fixed; z-index: 55; left: 50%; /* under the game's own overlays (splashes 57+, the victory screen 70) */ bottom: calc(12px + env(safe-area-inset-bottom, 0px)); transform: translateX(-50%);
		width: min(1060px, calc(100vw - 24px)); display: flex; align-items: center; gap: 16px; padding: 10px 16px;
		border-radius: 18px; border: 1px solid var(--brass-line, rgba(216, 179, 106, 0.38));
		background: linear-gradient(180deg, rgba(14, 40, 66, 0.95), rgba(6, 21, 38, 0.97)); box-shadow: 0 10px 34px rgba(0, 0, 0, 0.55);
		color: #f5f1e8;
	}
	.btns { display: flex; align-items: center; gap: 6px; }
	.ib, .pp { font: inherit; border: 1px solid rgba(255, 255, 255, 0.12); background: rgba(255, 255, 255, 0.05); color: #f5f1e8; border-radius: 50%; width: 34px; height: 34px; display: grid; place-items: center; cursor: pointer; font-size: 15px; }
	.pp { width: 46px; height: 46px; font-size: 16px; background: linear-gradient(180deg, #f4dfa8, #d8b36a); color: #1b1204; border-color: #f4dfa8; }
	.ib:hover { border-color: rgba(216, 179, 106, 0.6); }
	.mid { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
	.lbl { display: flex; align-items: baseline; gap: 12px; white-space: nowrap; overflow: hidden; }
	.lbl b { font-weight: 400; font-size: 16px; color: #f4dfa8; letter-spacing: 0.03em; }
	.lbl span { font-size: 14px; color: #aab6c6; overflow: hidden; text-overflow: ellipsis; }
	.track { position: relative; height: 14px; margin-top: 12px; border-radius: 999px; background: rgba(255, 255, 255, 0.08); cursor: pointer; }
	.fill { position: absolute; inset: 0; border-radius: inherit; background: linear-gradient(90deg, rgba(216, 179, 106, 0.55), rgba(244, 223, 168, 0.8)); transform-origin: left; }
	.track i { position: absolute; top: 50%; transform: translate(-50%, -50%); font-style: normal; pointer-events: none; }
	.rd { width: 2px; height: 22px; background: rgba(244, 223, 168, 0.75); }
	.rd em { position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); font-style: normal; font-size: 10px; letter-spacing: 0.06em; color: #aab6c6; margin-bottom: 1px; }
	.tn { width: 1px; height: 8px; background: rgba(255, 255, 255, 0.25); }
	.ev { width: 7px; height: 7px; border-radius: 50%; }
	.ev.k { background: #e2463a; box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.5); }
	.ev.p { background: #5fd3b0; box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.5); width: 9px; height: 9px; border-radius: 2px; transform: translate(-50%, -50%) rotate(45deg); }
	.knob { width: 16px; height: 16px; border-radius: 50%; background: #f4dfa8; box-shadow: 0 0 0 3px rgba(6, 21, 38, 0.9), 0 0 12px rgba(244, 223, 168, 0.6); }
	.spd { display: flex; gap: 4px; }
	.spd button { font: inherit; font-size: 13px; padding: 6px 10px; border-radius: 9px; border: 1px solid rgba(255, 255, 255, 0.12); background: none; color: #aab6c6; cursor: pointer; }
	.spd button.on { background: rgba(216, 179, 106, 0.18); border-color: #d8b36a; color: #f4dfa8; }
	@media (max-width: 760px) {
		.rbar { gap: 8px; padding: 8px 10px; bottom: calc(8px + env(safe-area-inset-bottom, 0px)); flex-wrap: wrap; }
		.mid { order: -1; flex-basis: 100%; }
		.btns { flex: 1; justify-content: center; }
		.ib { width: 30px; height: 30px; } .pp { width: 40px; height: 40px; }
		.lbl b { font-size: 13px; } .lbl span { font-size: 12px; }
	}
</style>

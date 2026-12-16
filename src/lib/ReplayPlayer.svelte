<script lang="ts">
	// REWATCHING (2026-12, the user: broadcast by default, with chapters, spoiler-free with a reveal switch, the tides
	// graphs, and each hero's path + cards when focused). On top of:
	// WATCH A REPLAY on the game's own screen (2026-12, the user's pick A): GameView, as a watcher, fed one rebuilt state
	// per step (replayWatch.ts) through a pretend session (replaySession.ts), plus a playback bar in the HUD's look.
	// Playing forward one step at a time lets the game play its own moments (the turn splash, the card reveal, a defeat,
	// the minion battle, a push, the victory); a jump (timeline, ↑ ↓) is quiet.
	import { onDestroy, onMount } from 'svelte';
	import GameView from '$lib/GameView.svelte';
	import { stateAt, playersOf, VIEWER, type Watch } from '$lib/replayWatch';
	import { replaySession } from '$lib/replaySession';
	import { stepLabel, type Step } from '$lib/replay';
	import { hindsightOf, captionAt, chapterAt, chapterNumeral, type Caption, type Chapter } from '$lib/hindsight';
	import PathLayer from '$lib/rewatch/PathLayer.svelte';
	import HeroFocus from '$lib/rewatch/HeroFocus.svelte';
	import { heroAvatar, heroSplash } from '$lib/heroes';
	import { colorHex } from '$lib/match';

	export let w: Watch;
	export let onLeave: () => void = () => {};
	/** the step to open on */
	export let start = 0;

	const steps = w.rp.steps;
	let at = Math.max(0, Math.min(steps.length - 1, start));
	const h = hindsightOf(w);
	/** spoilers: off = only what has happened by `at` (the graph, the marks, the chapters, the captions' lines) */
	let reveal = false;
	let focus: string | null = null;
	let chOpen = false;
	// the broadcast's lower third, and a chapter's title card
	let caption: Caption | null = null, captionT: ReturnType<typeof setTimeout> | null = null;
	let titleCard: Chapter | null = null, titleT: ReturnType<typeof setTimeout> | null = null, chapterStart = false;
	function moment(n: number) {
		const c = captionAt(w, h, n, reveal);
		if (c) { caption = c; if (captionT) clearTimeout(captionT); captionT = setTimeout(() => (caption = null), 5200 / speed); }
		const ch = chapterAt(h, n);
		chapterStart = n > 0 && ch.from === n;
		if (chapterStart) { titleCard = ch; if (titleT) clearTimeout(titleT); titleT = setTimeout(() => (titleCard = null), 2600 / speed); }
	}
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
		chapterStart = false;
		if (prev === at - 1) moment(at);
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
		if (chapterStart) ms += 2400; // a chapter's title card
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
	onDestroy(() => { pause(); for (const t of [curtainT, winT, captionT, titleT]) if (t) clearTimeout(t); });

	// ── the timeline is the TIDE of the game: the Atlanteans' lead above the line, the Titans' below; moments marked;
	// spoiler-free, nothing past the step being watched is drawn ──
	$: step = steps[at];
	const N = steps.length;
	const pct = (i: number) => (N > 1 ? (i / (N - 1)) * 100 : 0);
	const X = (i: number) => (N > 1 ? (i / (N - 1)) * 1000 : 0);
	$: upto = reveal ? N - 1 : at;
	$: amp = Math.max(8, ...h.tide.slice(0, upto + 1).map(Math.abs));
	const Y = (v: number, a: number) => 30 - (v / a) * 26;
	function area(sign: 1 | -1, to: number, a: number) {
		let d = `M0,30`;
		for (let i = 0; i <= to; i++) d += ` L${X(i).toFixed(1)},${Y(sign > 0 ? Math.max(0, h.tide[i]) : Math.min(0, h.tide[i]), a).toFixed(1)}`;
		return d + ` L${X(to).toFixed(1)},30 Z`;
	}
	$: rounds = steps.map((s, i) => (i === 0 || steps[i - 1].r !== s.r ? i : -1)).filter((i) => i >= 0);
	let bar: HTMLDivElement;
	function trackClick(e: MouseEvent) {
		const r = bar.getBoundingClientRect();
		seek(Math.round(((e.clientX - r.left) / r.width) * (N - 1)));
	}
	$: chapter = chapterAt(h, at);
	$: chaptersShown = h.chapters.map((c) => ({ c, open: reveal || c.from <= at }));
	// the focused hero's route on the board (so far, or the whole game with the reveal)
	$: fj = focus ? h.heroes[focus] : null;
	$: fPath = fj ? fj.path.filter((p) => p.step <= upto) : [];
	$: fStrikes = fj ? h.kills.filter((k) => k.by === focus && k.step <= upto).map((k) => steps[k.step - 1]?.p[k.v] ?? steps[k.step].p[focus ?? ''] ?? '').filter(Boolean) : [];
	$: fFalls = fj ? fj.falls.filter((s) => s <= upto).map((s) => steps[s - 1]?.p[focus ?? ''] ?? '').filter(Boolean) : [];
	$: fColor = focus ? colorHex((w.data.players?.[focus]?.color as string) ?? '') : '#fff';
	const pids = Object.keys(w.rp.st.players).sort((a, b) => Number(w.data.players?.[a]?.seat ?? 0) - Number(w.data.players?.[b]?.seat ?? 0));
</script>

<svelte:window on:keydown={onKey} />

<div class="rpw">
	<GameView {session} ms={session.state} players={session.players} clientId={VIEWER} room="" {onLeave}>
		{#snippet boardOver(c)}{#if focus}<PathLayer at={c.at} size={c.size} path={fPath} strikes={fStrikes} falls={fFalls} color={fColor} />{/if}{/snippet}
	</GameView>

	{#if caption}
		<div class="lower {caption.kind}" role="status"><span class="tag">{caption.tag}</span><span class="txt"><b>{caption.t1}</b><span>{caption.t2}</span></span></div>
	{/if}
	{#if titleCard}
		<div class="title" aria-hidden="true">
			{#if titleCard.star}<div class="art" style:background-image="url({heroSplash(w.rp.st.players[titleCard.star]?.hero ?? '')})"></div>{/if}
			<div class="tx"><div class="kick">Chapter {chapterNumeral(titleCard)} · {titleCard.kick}</div><h2>{titleCard.title}</h2></div>
		</div>
	{/if}
	{#if focus}
		<div class="focusbox"><HeroFocus {w} {h} pid={focus} {at} {reveal} onClose={() => (focus = null)} onSeek={seek} /></div>
	{/if}

	<div class="rbar tide" role="group" aria-label="Replay">
		<div class="btns">
			<button class="ib" title="Back a turn (↑)" on:click={() => turnJump(-1)} aria-label="Back a turn">⏮</button>
			<button class="ib" title="Back a step (←)" on:click={() => stepBy(-1)} aria-label="Back a step">‹</button>
			<button class="pp" class:on={playing} title={playing ? 'Pause (space)' : 'Play (space)'} on:click={toggle} aria-label={playing ? 'Pause' : 'Play'}>{playing ? '❚❚' : '▶'}</button>
			<button class="ib" title="Next step (→)" on:click={() => stepBy(1)} aria-label="Next step">›</button>
			<button class="ib" title="Next turn (↓)" on:click={() => turnJump(1)} aria-label="Next turn">⏭</button>
		</div>
		<div class="mid">
			<div class="lbl">
				<button class="chap" class:on={chOpen} on:click={() => (chOpen = !chOpen)} title="Chapters">{chapterNumeral(chapter)} · {chapter.title} ▾</button>
				<b>{stepLabel(step)}</b>
			</div>
			<!-- svelte-ignore a11y-click-events-have-key-events -->
			<div class="track" bind:this={bar} on:click={trackClick} role="slider" tabindex="-1" aria-valuemin={1} aria-valuemax={N} aria-valuenow={at + 1} aria-label="Timeline: the tide of the game">
				<svg viewBox="0 0 1000 60" preserveAspectRatio="none">
					<line x1="0" x2="1000" y1="30" y2="30" stroke="rgba(255,255,255,0.18)" vector-effect="non-scaling-stroke" />
					<path d={area(1, upto, amp)} fill="rgba(239,125,34,0.55)" />
					<path d={area(-1, upto, amp)} fill="rgba(47,127,230,0.55)" />
					{#if !reveal && at < N - 1}<rect x={X(at)} y="0" width={1000 - X(at)} height="60" fill="rgba(255,255,255,0.03)" />{/if}
				</svg>
				{#each rounds as i}<i class="rd" style:left="{pct(i)}%"><em>R{steps[i].r}</em></i>{/each}
				{#each h.chapters as c}{#if c.from > 0 && (reveal || c.from <= at)}<i class="cb" style:left="{pct(c.from)}%"></i>{/if}{/each}
				{#each h.kills as k}{#if reveal || k.step <= at}<i class="ev k" style:left="{pct(k.step)}%" title="A hero fell"></i>{/if}{/each}
				{#each h.pushes as p}{#if reveal || p.step <= at}<i class="ev p" style:left="{pct(p.step)}%" title="A wave was pushed"></i>{/if}{/each}
				{#if reveal && h.turning != null}<i class="ev tp" style:left="{pct(h.turning)}%" title="The turning point">★</i>{/if}
				<i class="cur" style:left="{pct(at)}%"></i>
			</div>
		</div>
		<div class="right">
			<div class="faces" role="group" aria-label="Follow a hero">
				{#each pids as id}
					{@const pl = w.rp.st.players[id]}
					<button class="face" class:on={focus === id} style:--c={colorHex((w.data.players?.[id]?.color as string) ?? '')} style:--t={pl.team === 'blue' ? '#2f7fe6' : '#ef7d22'} title="Follow {pl.name}" on:click={() => (focus = focus === id ? null : id)}><img src={heroAvatar(pl.hero)} alt={pl.name} /></button>
				{/each}
			</div>
			<div class="row2">
				<button class="spoil" class:on={reveal} on:click={() => (reveal = !reveal)} title={reveal ? 'Hide what happens later' : 'Show what happens later: the whole graph, every moment, the final numbers'}>{reveal ? '◉ Spoilers on' : '○ Spoiler-free'}</button>
				<div class="spd" role="group" aria-label="Speed">{#each [1, 2, 4] as v}<button class:on={speed === v} on:click={() => setSpeed(v)}>{v}×</button>{/each}</div>
			</div>
		</div>
		{#if chOpen}
			<div class="chlist" role="menu">
				{#each chaptersShown as { c, open }}
					<button class="chi" class:now={c === chapter} disabled={!open} on:click={() => { chOpen = false; seek(c.from); }}>
						<span class="n">{chapterNumeral(c)}</span>
						<span class="t"><b>{open ? c.title : 'Still to come'}</b><span>{open ? `${c.kick}${reveal || c.to < at ? ' · ' + c.line : ''}` : 'Turn on spoilers to see every chapter'}</span></span>
					</button>
				{/each}
			</div>
		{/if}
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
	.track { position: relative; height: 46px; margin-top: 12px; border-radius: 10px; background: rgba(255, 255, 255, 0.04); cursor: pointer; }
	.track svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
	.track i { position: absolute; top: 50%; transform: translate(-50%, -50%); font-style: normal; pointer-events: none; }
	.rd { top: 0 !important; transform: translateX(-50%) !important; width: 1px; height: 100%; background: rgba(255, 255, 255, 0.14); }
	.rd em { position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); font-style: normal; font-size: 10px; letter-spacing: 0.06em; color: #aab6c6; margin-bottom: 1px; }
	.cb { top: 0 !important; transform: translateX(-50%) !important; width: 2px; height: 100%; background: rgba(244, 223, 168, 0.55); }
	.ev { width: 8px; height: 8px; border-radius: 50%; }
	.ev.k { background: #e2463a; box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.55); top: 82% !important; }
	.ev.p { background: #5fd3b0; box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.55); width: 9px; height: 9px; border-radius: 2px; transform: translate(-50%, -50%) rotate(45deg) !important; top: 18% !important; }
	.ev.tp { width: auto; height: auto; color: #fff; font-size: 13px; text-shadow: 0 0 6px #000; top: 50% !important; }
	.cur { top: 0 !important; transform: translateX(-50%) !important; width: 2px; height: 100%; background: #f4dfa8; box-shadow: 0 0 10px rgba(244, 223, 168, 0.8); }
	.chap { font: inherit; font-size: 13px; padding: 3px 10px; border-radius: 999px; border: 1px solid rgba(216, 179, 106, 0.55); background: rgba(216, 179, 106, 0.12); color: #f4dfa8; cursor: pointer; white-space: nowrap; }
	.chap.on { background: rgba(216, 179, 106, 0.3); }
	.right { display: flex; flex-direction: column; gap: 8px; align-items: flex-end; }
	.faces { display: flex; gap: 4px; }
	.face { padding: 0; border: 0; background: none; border-radius: 50%; cursor: pointer; }
	.face img { width: 30px; height: 30px; border-radius: 50%; object-fit: cover; display: block; box-shadow: 0 0 0 2px var(--c), 0 0 0 3.5px var(--t); opacity: 0.7; }
	.face.on img, .face:hover img { opacity: 1; box-shadow: 0 0 0 2px var(--c), 0 0 0 3.5px var(--t), 0 0 0 6px #f4dfa8; }
	.row2 { display: flex; gap: 8px; align-items: center; }
	.spoil { font: inherit; font-size: 12px; padding: 5px 10px; border-radius: 9px; border: 1px solid rgba(255, 255, 255, 0.14); background: none; color: #aab6c6; cursor: pointer; white-space: nowrap; }
	.spoil.on { border-color: #e2463a; color: #ffb4ab; background: rgba(226, 70, 58, 0.12); }
	.chlist { position: absolute; left: 16px; bottom: calc(100% + 8px); width: min(420px, calc(100vw - 48px)); max-height: 52vh; overflow-y: auto; display: flex; flex-direction: column; gap: 6px; padding: 10px; border-radius: 14px; border: 1px solid rgba(216, 179, 106, 0.38); background: linear-gradient(180deg, rgba(14, 40, 66, 0.98), rgba(6, 21, 38, 0.99)); box-shadow: 0 12px 34px rgba(0, 0, 0, 0.55); }
	.chi { font: inherit; text-align: left; display: grid; grid-template-columns: 38px minmax(0, 1fr); gap: 10px; align-items: center; padding: 8px 10px; border-radius: 10px; border: 1px solid rgba(255, 255, 255, 0.08); background: rgba(255, 255, 255, 0.03); color: #f5f1e8; cursor: pointer; }
	.chi.now { border-color: #d8b36a; background: rgba(216, 179, 106, 0.12); }
	.chi:disabled { opacity: 0.45; cursor: default; }
	.chi .n { width: 38px; height: 38px; border-radius: 9px; display: grid; place-items: center; background: #0a1626; border: 1px solid rgba(216, 179, 106, 0.35); color: #f4dfa8; }
	.chi b { display: block; font-weight: 400; font-size: 15px; } .chi .t span { font-size: 12px; color: #aab6c6; }
	.lower { position: fixed; z-index: 56; left: 16px; bottom: calc(150px + env(safe-area-inset-bottom, 0px)); display: flex; max-width: min(640px, calc(100vw - 32px)); filter: drop-shadow(0 8px 20px rgba(0, 0, 0, 0.5)); animation: lin 0.35s cubic-bezier(0.2, 0.8, 0.2, 1); }
	@keyframes lin { from { opacity: 0; transform: translateY(14px); } }
	.lower .tag { background: #e2463a; color: #fff; padding: 8px 14px; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; display: flex; align-items: center; border-radius: 10px 0 0 10px; white-space: nowrap; }
	.lower.push .tag { background: #138a6c; } .lower.turn .tag { background: #8a6a2a; }
	.lower .txt { background: rgba(5, 13, 24, 0.95); border: 1px solid rgba(216, 179, 106, 0.38); border-left: 0; border-radius: 0 10px 10px 0; padding: 7px 14px; min-width: 0; }
	.lower .txt b { display: block; font-weight: 400; font-size: 17px; color: #f5f1e8; } .lower .txt span { font-size: 13px; color: #f4dfa8; }
	.title { position: fixed; inset: 0; z-index: 58; display: grid; place-items: center; text-align: center; pointer-events: none; background: rgba(3, 8, 16, 0.72); animation: tin 2.6s ease both; }
	@keyframes tin { 0% { opacity: 0; } 15%, 80% { opacity: 1; } 100% { opacity: 0; } }
	.title .art { position: absolute; inset: 0; background-size: cover; background-position: center 30%; opacity: 0.3; }
	.title .tx { position: relative; color: #f5f1e8; }
	.title .kick { font-size: 14px; letter-spacing: 0.32em; text-transform: uppercase; color: #f4dfa8; }
	.title h2 { margin: 10px 0 0; font-weight: 400; font-size: clamp(36px, 6vw, 72px); letter-spacing: 0.04em; text-shadow: 0 4px 18px rgba(0, 0, 0, 0.6); }
	.focusbox { position: fixed; z-index: 54; right: 12px; top: 78px; bottom: calc(150px + env(safe-area-inset-bottom, 0px)); display: flex; align-items: flex-start; }
	.spd { display: flex; gap: 4px; }
	.spd button { font: inherit; font-size: 13px; padding: 6px 10px; border-radius: 9px; border: 1px solid rgba(255, 255, 255, 0.12); background: none; color: #aab6c6; cursor: pointer; }
	.spd button.on { background: rgba(216, 179, 106, 0.18); border-color: #d8b36a; color: #f4dfa8; }
	@media (max-width: 760px) {
		.rbar { gap: 8px; padding: 8px 10px; bottom: calc(8px + env(safe-area-inset-bottom, 0px)); flex-wrap: wrap; }
		.mid { order: -1; flex-basis: 100%; }
		.right { flex-direction: row; flex-wrap: wrap; justify-content: center; flex-basis: 100%; order: 2; }
		.face img { width: 26px; height: 26px; }
		.lower { top: 132px; bottom: auto; left: 8px; right: 8px; } .lower .txt b { font-size: 14px; }
		.focusbox { left: 8px; right: 8px; top: auto; bottom: calc(196px + env(safe-area-inset-bottom, 0px)); max-height: 46vh; }
		.btns { flex: 1; justify-content: center; }
		.ib { width: 30px; height: 30px; } .pp { width: 40px; height: 40px; }
		.lbl b { font-size: 13px; } .lbl span { font-size: 12px; }
	}
</style>

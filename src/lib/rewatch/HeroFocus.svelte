<script lang="ts">
	// HERO FOCUS (replay): one player's game so far — their numbers, their gold against everyone's, and every card they
	// played (round × turn; tap one to jump there). With the reveal switch on: the whole game, and the final numbers.
	// Their path is drawn on the board by PathLayer (ReplayPlayer passes it in).
	import { heroAvatar, heroById } from '$lib/heroes';
	import { colorHex } from '$lib/match';
	import { teamWord, type Hindsight } from '$lib/hindsight';
	import type { Watch } from '$lib/replayWatch';

	export let w: Watch;
	export let h: Hindsight;
	export let pid: string;
	export let at = 0;
	export let reveal = false;
	export let onClose: () => void = () => {};
	export let onSeek: (step: number) => void = () => {};

	const CC: Record<string, string> = { RED: '#e2463a', BLUE: '#3d8bff', GREEN: '#3fbf63', GOLD: '#f2c14e', SILVER: '#d9dee6', PURPLE: '#a46bff' };
	$: p = w.rp.st.players[pid];
	$: team = (p?.team === 'blue' ? 'blue' : 'orange') as 'orange' | 'blue';
	$: color = colorHex((w.data.players?.[pid]?.color as string) ?? '');
	$: j = h.heroes[pid];
	$: upto = reveal ? Number.POSITIVE_INFINITY : at;
	$: k = j.kills.filter((s) => s <= upto).length;
	$: d = j.falls.filter((s) => s <= upto).length;
	$: a = h.kills.filter((x) => x.step <= upto && x.a.includes(pid)).length;
	$: g = j.gold[Math.min(at, j.gold.length - 1)] ?? 0;
	// spoiler-free: only the rounds played so far (empty rows ahead would tell how long the game lasts)
	$: rounds = [...new Set(w.rp.steps.map((s) => s.r))].filter((r) => reveal || r <= (w.rp.steps[at]?.r ?? 1));
	$: cell = (r: number, t: number) => j.cards.find((c) => c.r === r && c.t === t) ?? null;
	// the gold chart: this hero bright, the others faint; cut at `at` unless revealed
	$: N = w.rp.steps.length;
	$: last = reveal ? N - 1 : at;
	$: maxG = Math.max(1, ...Object.values(h.heroes).map((x) => x.gold[N - 1] ?? 0));
	const X = (i: number) => 4 + (i / Math.max(1, N - 1)) * 292, Y = (v: number) => 56 - (v / maxG) * 50;
	$: line = (gs: number[]) => gs.slice(0, last + 1).map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(' ');
</script>

<aside class="hf" style:--c={color} style:--t={team === 'orange' ? '#ef7d22' : '#2f7fe6'}>
	<header>
		<img src={heroAvatar(p.hero)} alt="" />
		<div class="nm"><b>{p.name}</b><span>{heroById(p.hero)?.name ?? p.hero} · {teamWord(team)}</span></div>
		<button class="x" on:click={onClose} aria-label="Stop following">✕</button>
	</header>
	<div class="kpi">
		<div><b>{k}</b><span>Defeats{#if reveal}<em> / {h.final[pid].k}</em>{/if}</span></div>
		<div><b>{d}</b><span>Falls</span></div>
		<div><b>{a}</b><span>Assists</span></div>
		<div><b>{g}</b><span>Gold{#if reveal}<em> / {h.final[pid].gold}</em>{/if}</span></div>
	</div>
	<div class="sec">Gold</div>
	<svg viewBox="0 0 300 60" preserveAspectRatio="none" class="gold">
		{#each Object.keys(h.heroes) as q}{#if q !== pid}<path d={line(h.heroes[q].gold)} fill="none" stroke="rgba(255,255,255,0.16)" stroke-width="1" vector-effect="non-scaling-stroke" />{/if}{/each}
		<path d={line(j.gold)} fill="none" stroke={color} stroke-width="2.4" vector-effect="non-scaling-stroke" />
		{#each j.kills.filter((s) => s <= last) as s}<circle cx={X(s)} cy={Y(j.gold[s])} r="2.6" fill="#e2463a" />{/each}
		{#if reveal}<line x1={X(at)} x2={X(at)} y1="0" y2="60" stroke="#f4dfa8" stroke-width="1" vector-effect="non-scaling-stroke" />{/if}
	</svg>
	<div class="sec">Cards played</div>
	<div class="grid">
		<span></span>{#each ['I', 'II', 'III', 'IV'] as t}<span class="th">{t}</span>{/each}
		{#each rounds as r}
			<span class="rh">R{r}</span>
			{#each [1, 2, 3, 4] as t}
				{@const c = cell(r, t)}
				{#if c && (reveal || c.step <= at)}
					<button class="c" class:k={j.kills.includes(c.step)} class:now={c.step === at} style:--cc={CC[c.color] ?? '#667'} title={c.card} on:click={() => onSeek(c.step)}>{c.card}</button>
				{:else}<span class="c none">{c ? '·' : '—'}</span>{/if}
			{/each}
		{/each}
	</div>
</aside>

<style>
	.hf { width: 320px; max-height: 100%; overflow-y: auto; scrollbar-width: thin; padding: 12px 14px 14px; border-radius: 16px; border: 1px solid rgba(216, 179, 106, 0.38); border-top: 3px solid var(--t); background: linear-gradient(180deg, rgba(14, 40, 66, 0.96), rgba(6, 21, 38, 0.98)); box-shadow: 0 12px 34px rgba(0, 0, 0, 0.5); color: #f5f1e8; }
	header { display: flex; align-items: center; gap: 10px; }
	header img { width: 46px; height: 46px; border-radius: 50%; object-fit: cover; box-shadow: 0 0 0 3px var(--c), 0 0 0 5px var(--t); }
	.nm { flex: 1; min-width: 0; } .nm b { display: block; font-weight: 400; font-size: 20px; } .nm span { font-size: 12px; color: #aab6c6; }
	.x { font: inherit; border: 0; background: rgba(255, 255, 255, 0.06); color: #aab6c6; width: 28px; height: 28px; border-radius: 50%; cursor: pointer; }
	.kpi { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; margin: 12px 0 8px; }
	.kpi div { text-align: center; padding: 6px 2px; border-radius: 10px; background: rgba(255, 255, 255, 0.04); }
	.kpi b { display: block; font-weight: 400; font-size: 22px; } .kpi span { font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: #74839a; }
	.kpi em { font-style: normal; color: #f4dfa8; }
	.sec { font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: #74839a; margin: 8px 0 4px; }
	.gold { width: 100%; height: 60px; display: block; }
	.grid { display: grid; grid-template-columns: 28px repeat(4, minmax(0, 1fr)); gap: 4px; font-size: 11px; }
	.th, .rh { color: #74839a; text-align: center; font-size: 10px; letter-spacing: 0.08em; align-self: center; }
	.c { font: inherit; font-size: 10.5px; text-align: left; padding: 5px 5px 5px 7px; border-radius: 6px; border: 0; border-left: 3px solid var(--cc); background: rgba(255, 255, 255, 0.05); color: #f5f1e8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }
	.c.k { box-shadow: inset 0 0 0 1px rgba(226, 70, 58, 0.9); }
	.c.now { background: rgba(244, 223, 168, 0.2); }
	.c.none { border-left-color: transparent; color: #4a5568; text-align: center; cursor: default; }
	@media (max-width: 760px) { .hf { width: auto; } }
</style>

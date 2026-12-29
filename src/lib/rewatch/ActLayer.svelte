<svelte:options namespace="svg" />
<script lang="ts">
	// (the sword / shield / skull drawings: ReplayIcons.svelte, mounted once by the player). Sized so each drawing —
	// which reaches ~0.69 of its box from the centre, shadow and outline included — stays inside its bubble.
	// WHO DID WHAT, on the board (replay; BoardCanvas `over`, board units, never hit-tested): the acting hero ringed in
	// brass, where each piece came from (a faint ring + an arrow in its colour), each attack as a line from the attacker
	// to the target with a SWORD (red: it landed) or a SHIELD (green: defended), a skull where a hero fell, a ✕ where a
	// minion or token went, a green ring on a hero who came back. `pre` = the moment before a fight ends (the outcome
	// is not drawn yet). Spartan on purpose: one short fade-in, nothing else moves.
	import type { Step } from '$lib/replay';
	import { STAT_ART } from '$lib/landing/StatToken.svelte';

	export let step: Step;
	export let size = 60;
	export let at: (hex: string) => { x: number; y: number } = () => ({ x: 0, y: 0 });
	export let rot = 0;
	export let pre = false;
	/** the colour of a piece id (heroes: the player's, minions / tokens: the team's) */
	export let colorOf: (id: string) => string = () => '#fff';
	export let kindOf: (id: string) => string = () => 'token';

	function arrow(from: string, to: string, inset = 0.62) {
		const a = at(from), b = at(to);
		const dx = b.x - a.x, dy = b.y - a.y, L = Math.hypot(dx, dy) || 1;
		const k0 = Math.min(0.45, (size * 0.42) / L), k1 = Math.max(0.55, 1 - (size * inset) / L);
		return { x1: a.x + dx * k0, y1: a.y + dy * k0, x2: a.x + dx * k1, y2: a.y + dy * k1, mx: a.x + dx / 2, my: a.y + dy / 2 };
	}
	$: hexOf = (id: string) => step.p[id] ?? step.prev[id] ?? '';
	$: fights = step.clashes.map((c) => ({ ...c, a: hexOf(c.by), b: step.prev[c.v] ?? step.p[c.v] ?? '' })).filter((c) => c.a && c.b && c.a !== c.b);
	// a fight's badge sits beside its target — upper right first, screen-up whatever the board's turn — and moves to the
	// next free side (then further out) so no two badges, nor a badge and a fallen hero's skull, cover each other:
	// every action of the step stays readable (the user, 2026-12)
	const BADGE = 0.82, SKULL = 1.0, GAP = 0.08;
	const SIDES = [-45, -135, 0, 180, 45, 135, -90, 90].map((d) => (d * Math.PI) / 180);
	function place(fs: { b: string }[], falls: { hex: string }[]) {
		const taken = falls.map((f) => ({ ...at(f.hex), r: SKULL * size }));
		const r = (-rot * Math.PI) / 180, cr = Math.cos(r), sr = Math.sin(r);
		return fs.map((c) => {
			const o = at(c.b);
			const spot = (d: number, a: number) => { const sx = Math.cos(a) * d * size, sy = Math.sin(a) * d * size; return { x: o.x + sx * cr - sy * sr, y: o.y + sx * sr + sy * cr }; };
			for (const d of [1.34, 1.95, 2.6]) for (const a of SIDES) {
				const p = spot(d, a);
				if (taken.every((t) => Math.hypot(p.x - t.x, p.y - t.y) >= t.r + (BADGE + GAP) * size)) { taken.push({ ...p, r: BADGE * size }); return p; }
			}
			const p = spot(1.34, SIDES[0]);
			taken.push({ ...p, r: BADGE * size });
			return p;
		});
	}
	$: spots = place(fights, pre ? [] : step.fell);
	$: fellIds = new Set(step.fell.map((f) => f.id));
	$: actor = step.pid && step.p[step.pid] ? at(step.p[step.pid]) : null;
	const RED = '#ff6b5c', GREEN = '#8be0a4', BRASS = '#f4dfa8';
	$: tone = (out: string) => (pre ? BRASS : out === 'defended' ? GREEN : RED);
</script>

<defs>
	<marker id="rw-arw" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10z" fill="context-stroke" /></marker>
</defs>
{#key `${step.n}-${pre}`}
	<g class="fx">
		{#if actor}
			<circle cx={actor.x} cy={actor.y} r={size * 1.05} fill="rgba(244,223,168,0.16)" stroke={BRASS} stroke-width={size * 0.11} />
			<circle cx={actor.x} cy={actor.y} r={size * 1.28} fill="none" stroke={BRASS} stroke-width={size * 0.04} opacity=".7" />
		{/if}
		{#if !pre}
			{#each step.gone as g (g.id)}
				{#if !fellIds.has(g.id) && kindOf(g.id) !== 'hero'}
					{@const c = at(g.hex)}
					<circle cx={c.x} cy={c.y} r={size * 0.62} fill={colorOf(g.id)} opacity=".22" stroke="#f1d9a0" stroke-width={size * 0.04} stroke-dasharray="{size * 0.08} {size * 0.06}" />
					<path d="M{c.x - size * 0.24},{c.y - size * 0.24}L{c.x + size * 0.24},{c.y + size * 0.24}M{c.x + size * 0.24},{c.y - size * 0.24}L{c.x - size * 0.24},{c.y + size * 0.24}" stroke="#f1d9a0" stroke-width={size * 0.06} stroke-linecap="round" />
				{/if}
			{/each}
		{/if}
		{#each step.moved as m (m.id)}
			{@const a = arrow(m.from, m.to)}
			{@const f = at(m.from)}
			<circle cx={f.x} cy={f.y} r={size * 0.5} fill="none" stroke={colorOf(m.id)} stroke-width={size * 0.08} opacity=".9" stroke-dasharray="{size * 0.14} {size * 0.09}" />
			<line x1={a.x1} y1={a.y1} x2={a.x2} y2={a.y2} stroke="#0b111d" stroke-width={size * 0.24} stroke-linecap="round" opacity=".55" />
			<line x1={a.x1} y1={a.y1} x2={a.x2} y2={a.y2} stroke={colorOf(m.id)} stroke-width={size * 0.14} stroke-linecap="round" marker-end="url(#rw-arw)" />
		{/each}
		{#each fights as c, i (i)}
			{@const a = arrow(c.a, c.b, 0.55)}
			{@const t = tone(c.out)}
			<line x1={a.x1} y1={a.y1} x2={a.x2} y2={a.y2} stroke="#0b111d" stroke-width={size * 0.34} stroke-linecap="round" opacity=".6" />
			<line x1={a.x1} y1={a.y1} x2={a.x2} y2={a.y2} stroke={t} stroke-width={size * 0.2} stroke-linecap="round" marker-end="url(#rw-arw)" />
			{@const b = spots[i]}
			<circle cx={b.x} cy={b.y} r={size * 0.82} fill="#0b111d" stroke={t} stroke-width={size * 0.1} />
			<circle cx={b.x} cy={b.y} r={size * 0.66} fill="none" stroke={t} stroke-width={size * 0.03} opacity=".5" />
			<g transform="translate({b.x} {b.y}) rotate({-rot})"><use href={!pre && c.out === 'defended' ? '#rw-shield' : '#rw-swords'} x={-size * 0.52} y={-size * 0.52} width={size * 1.04} height={size * 1.04} /></g>
		{/each}
		{#if !pre}
			{#each step.fell as f (f.id)}
				{@const c = at(f.hex)}
				<!-- the same death token as the Matches cards and the replay's timeline -->
				<g transform="translate({c.x} {c.y}) rotate({-rot}) translate({-size * 1.05} {-size * 1.05})"><image href={STAT_ART.death} width={size * 2.1} height={size * 2.1} /></g>
			{/each}
			{#each step.came as id (id)}
				{#if kindOf(id) === 'hero'}
					{@const c = at(step.p[id])}
					<circle cx={c.x} cy={c.y} r={size * 0.66} fill="none" stroke={GREEN} stroke-width={size * 0.07} />
				{/if}
			{/each}
		{/if}
	</g>
{/key}

<style>
	.fx { animation: rwin 0.3s ease-out both; }
	@keyframes rwin { from { opacity: 0; } }
	@media (prefers-reduced-motion: reduce) { .fx { animation: none; } }
</style>

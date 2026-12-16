<svelte:options namespace="svg" />
<script lang="ts">
	// WHO DID WHAT, on the board (replay; BoardCanvas `over`, board units, never hit-tested): the acting hero ringed in
	// brass, where each piece came from (a faint ring + an arrow in its colour), each attack as a line from the attacker
	// to the target with a SWORD (red: it landed) or a SHIELD (green: defended), a skull where a hero fell, a ✕ where a
	// minion or token went, a green ring on a hero who came back. `pre` = the moment before a fight ends (the outcome
	// is not drawn yet). Spartan on purpose: one short fade-in, nothing else moves.
	import type { Step } from '$lib/replay';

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
	// a fight's badge sits at the upper right of its target, screen-up whatever the board's turn
	function badgeAt(hex: string) {
		const c = at(hex), r = (-rot * Math.PI) / 180, ox = size * 0.95, oy = -size * 0.95;
		return { x: c.x + ox * Math.cos(r) - oy * Math.sin(r), y: c.y + ox * Math.sin(r) + oy * Math.cos(r) };
	}
	$: fellIds = new Set(step.fell.map((f) => f.id));
	$: actor = step.pid && step.p[step.pid] ? at(step.p[step.pid]) : null;
	const RED = '#ff6b5c', GREEN = '#8be0a4', BRASS = '#f4dfa8';
	$: tone = (out: string) => (pre ? BRASS : out === 'defended' ? GREEN : RED);
</script>

<defs>
	<marker id="rw-arw" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10z" fill="context-stroke" /></marker>
	<!-- a sword and a shield, 1 unit tall, centred on 0,0 -->
	<symbol id="rw-sword" viewBox="-50 -50 100 100"><path d="M0,-44 L7,-30 L7,16 L-7,16 L-7,-30 Z" fill="#e9eef5" /><path d="M-22,16 L22,16 L22,24 L-22,24 Z" fill="#d8b36a" /><path d="M-5,24 L5,24 L5,40 L-5,40 Z" fill="#7a4b26" /><circle cy="44" r="6" fill="#d8b36a" /></symbol>
	<symbol id="rw-shield" viewBox="-50 -50 100 100"><path d="M0,-42 L34,-30 L30,10 Q22,32 0,44 Q-22,32 -30,10 L-34,-30 Z" fill="#cfd8e3" stroke="#6b7a8f" stroke-width="6" /><path d="M0,-30 L0,32 M-22,-8 L22,-8" stroke="#6b7a8f" stroke-width="6" /></symbol>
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
			{@const b = badgeAt(c.b)}
			<circle cx={b.x} cy={b.y} r={size * 0.78} fill="#0b111d" stroke={t} stroke-width={size * 0.12} />
			<g transform="translate({b.x} {b.y}) rotate({-rot})"><use href={!pre && c.out === 'defended' ? '#rw-shield' : '#rw-sword'} x={-size * 0.62} y={-size * 0.62} width={size * 1.24} height={size * 1.24} /></g>
		{/each}
		{#if !pre}
			{#each step.fell as f (f.id)}
				{@const c = at(f.hex)}
				<circle cx={c.x} cy={c.y} r={size * 1.0} fill="rgba(226,70,58,.35)" stroke={RED} stroke-width={size * 0.13} />
				<g transform="translate({c.x} {c.y}) rotate({-rot}) scale(2.1)"><path d="M0,-{size * 0.3} C{size * 0.24},-{size * 0.3} {size * 0.28},-{size * 0.06} {size * 0.2},{size * 0.08} L{size * 0.14},{size * 0.24} L-{size * 0.14},{size * 0.24} L-{size * 0.2},{size * 0.08} C-{size * 0.28},-{size * 0.06} -{size * 0.24},-{size * 0.3} 0,-{size * 0.3} Z" fill="#f5f1e8" /><circle cx={-size * 0.09} cy={-size * 0.04} r={size * 0.06} fill="#111" /><circle cx={size * 0.09} cy={-size * 0.04} r={size * 0.06} fill="#111" /></g>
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

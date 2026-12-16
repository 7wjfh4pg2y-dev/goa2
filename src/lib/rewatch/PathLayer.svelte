<svelte:options namespace="svg" />
<script lang="ts">
	// A focused hero's route on the board (replay, hero focus): a line through every space they stood on so far,
	// a ✕ where they defeated a hero, a ☠ where they fell. Board units (BoardCanvas `over` snippet), never hit-tested.
	export let at: (hex: string) => { x: number; y: number };
	export let size = 30;
	export let path: { step: number; hex: string }[] = [];
	export let strikes: string[] = [];
	export let falls: string[] = [];
	export let color = '#f4dfa8';
	$: pts = path.map((p) => at(p.hex)).filter((p) => Number.isFinite(p.x));
	$: d = pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
	const r = () => size * 0.28;
</script>

{#if pts.length > 1}
	<path {d} fill="none" stroke="#050d18" stroke-width={size * 0.26} stroke-linejoin="round" stroke-linecap="round" opacity="0.55" />
	<path {d} fill="none" stroke={color} stroke-width={size * 0.13} stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{size * 0.32} {size * 0.18}" />
	{#each pts as p, i}{#if i && i < pts.length - 1}<circle cx={p.x} cy={p.y} r={size * 0.09} fill={color} />{/if}{/each}
{/if}
{#each strikes as hx}{@const p = at(hx)}
	<g transform="translate({p.x},{p.y})"><circle r={r()} fill="#e2463a" stroke="#050d18" stroke-width={size * 0.05} /><path d="M{-r() * 0.45},{-r() * 0.45}L{r() * 0.45},{r() * 0.45}M{r() * 0.45},{-r() * 0.45}L{-r() * 0.45},{r() * 0.45}" stroke="#fff" stroke-width={size * 0.06} stroke-linecap="round" /></g>
{/each}
{#each falls as hx}{@const p = at(hx)}
	<g transform="translate({p.x},{p.y})"><circle r={r()} fill="#111827" stroke="#e2463a" stroke-width={size * 0.05} /><text y={r() * 0.38} font-size={r() * 1.1} text-anchor="middle" fill="#fff">☠</text></g>
{/each}

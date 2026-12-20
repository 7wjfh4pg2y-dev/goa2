<script lang="ts" context="module">
	let uid = 0
</script>

<script lang="ts">
	// The minion symbol (the user's design, 2026-12-20): the game's own minion TOKEN split down the middle — the left half is
	// the Atlantean melee token (copper face, dark rim, six pips), the right half the Titan melee token (ice face, navy rim).
	// Same drawing as board/MinionDefs.svelte, except the emblems stand upright (head at the top): on the board they are
	// turned −30° to face a neighbouring hex.
	import { MINION_ART } from '$lib/board/minionArt'

	/** px; the mark is square */
	export let size = 14

	const id = `mm${++uid}`
	type T = 'orange' | 'blue'
	const TEAMS: T[] = ['orange', 'blue']
	const LOOK = {
		orange: { rim: '#34180a', ink: '#3a1906', halo: '#ffe2b4', light: '#ffd49a', pip: '#ffc27a', face: ['#ffcb8e', '#e58434', '#a34e14'] },
		blue: { rim: '#0b2140', ink: '#0f2f5c', halo: '#f4fbff', light: '#d2efff', pip: '#c4ecff', face: ['#f3fbff', '#97d3f6', '#3c8ed2'] }
	}
	const FACE = 81, FIT = 64 // as on the board's token (radius 100)
	const art = (t: T) => {
		const a = MINION_ART[t].melee, k = FIT / a.r
		return { d: a.d, tf: `scale(${k.toFixed(4)}) translate(${-a.cx} ${-a.cy})`, sw: (3.2 / k).toFixed(2) }
	}
	const ART = { orange: art('orange'), blue: art('blue') }
	const PIPS = [30, 90, 150, 210, 270, 330] // six (melee), placed so none sits on the split
</script>

<svg class="mm" viewBox="-102 -102 204 204" width={size} height={size} aria-hidden="true">
	<defs>
		{#each TEAMS as t}
			<radialGradient id="{id}{t}" cx="0.42" cy="0.36" r="0.8"><stop offset="0" stop-color={LOOK[t].face[0]} /><stop offset=".5" stop-color={LOOK[t].face[1]} /><stop offset="1" stop-color={LOOK[t].face[2]} /></radialGradient>
		{/each}
		<clipPath id="{id}orangec"><rect x="-102" y="-102" width="102" height="204" /></clipPath>
		<clipPath id="{id}bluec"><rect x="0" y="-102" width="102" height="204" /></clipPath>
	</defs>
	{#each TEAMS as t}
		<g clip-path="url(#{id}{t}c)">
			<circle r="100" fill={LOOK[t].rim} />
			<circle r="99" fill="none" stroke={LOOK[t].light} stroke-opacity=".28" stroke-width="1.6" />
			{#each PIPS as a}
				<rect transform="rotate({a})" x="-10.5" y="-97.5" width="21" height="13.5" rx="6" fill={LOOK[t].pip} stroke={LOOK[t].rim} stroke-width="1.4" />
			{/each}
			<circle r={FACE} fill="url(#{id}{t})" />
			<circle r={FACE - 1.5} fill="none" stroke={LOOK[t].light} stroke-opacity=".55" stroke-width="3" />
			<path d={ART[t].d} transform={ART[t].tf} fill={LOOK[t].ink} fill-rule="evenodd" stroke={LOOK[t].halo} stroke-opacity=".75" stroke-width={ART[t].sw} stroke-linejoin="round" paint-order="stroke" />
		</g>
	{/each}
	<line x1="0" y1="-100" x2="0" y2="100" stroke="#0b1220" stroke-width="4" />
</svg>

<style>
	.mm { display: inline-block; flex: none; vertical-align: middle; }
</style>
